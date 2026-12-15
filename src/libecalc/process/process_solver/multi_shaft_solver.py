"""Sequential solver with caller-supplied pressure targets per pipeline section."""

from __future__ import annotations

import logging
from collections.abc import Sequence
from itertools import groupby

from libecalc.common.errors.exceptions import ProgrammingError
from libecalc.process.fluid_stream.fluid_stream import FluidStream
from libecalc.process.process_pipeline.process_error import ProcessError
from libecalc.process.process_solver.configuration import Configuration, OperatingConfiguration
from libecalc.process.process_solver.float_constraint import FloatConstraint
from libecalc.process.process_solver.multi_pressure_solver import MultiPressureSolver
from libecalc.process.process_solver.pipeline_section import Pipeline, PipelineSection
from libecalc.process.process_solver.pipeline_section_solver import PipelineSectionSolver
from libecalc.process.process_solver.pipeline_solver import PipelineSolver
from libecalc.process.process_solver.search_strategies import DidNotConvergeError
from libecalc.process.process_solver.solver import (
    ConvergenceFailure,
    Solution,
    process_error_to_failure,
)

logger = logging.getLogger(__name__)


def group_sections_by_shaft(pipeline_sections: Sequence[PipelineSection]) -> list[list[PipelineSection]]:
    groups = [
        list(group) for _, group in groupby(pipeline_sections, key=lambda s: s.get_shaft_configuration_handler_id())
    ]
    if len(groups) != len({group[0].get_shaft_configuration_handler_id() for group in groups}):
        raise ProgrammingError("Pipeline sections on the same shaft must be next to each other.")
    return groups


class MultiShaftSolver(PipelineSolver):
    """Sequences pipeline sections grouped by shaft, each section driven toward a caller-supplied pressure target.

    A group of one section is solved on its own. A group of several sections shares the shaft speed and is solved by
    MultiPressureSolver. The outlet of a group feeds the inlet of the next, and the first group that fails stops
    the solve.
    """

    def __init__(self, pipeline_sections: Sequence[PipelineSection]) -> None:
        self._pipeline_sections = list(pipeline_sections)
        self._groups = group_sections_by_shaft(self._pipeline_sections)
        self._group_solvers: list[PipelineSolver] = [
            PipelineSectionSolver(group[0]) if len(group) == 1 else MultiPressureSolver(Pipeline(group))
            for group in self._groups
        ]

    def find_solution(
        self,
        pressure_targets: Sequence[FloatConstraint],
        inlet_stream: FluidStream,
    ) -> Solution[Sequence[Configuration]]:
        """Run each group of pipeline sections in flow order against its supplied pressure targets."""
        if len(pressure_targets) != len(self._pipeline_sections):
            raise ProgrammingError(
                f"Number of pressure targets ({len(pressure_targets)}) must match "
                f"number of pipeline sections ({len(self._pipeline_sections)})."
            )
        self._reset()
        return self._find_solution(pressure_targets, inlet_stream)

    def _reset(self) -> None:
        """Clear the previous solve, so sections after a failing group don't keep its speed, recirculation or choke."""
        for section in self._pipeline_sections:
            section.get_runner().reset_configuration_handler(section.get_shaft_configuration_handler_id())
            section.get_anti_surge_strategy().reset()
            section.get_pressure_control_strategy().reset()

    def _find_solution(
        self,
        pressure_targets: Sequence[FloatConstraint],
        inlet_stream: FluidStream,
    ) -> Solution[Sequence[Configuration[OperatingConfiguration]]]:
        solution: Solution[Sequence[Configuration[OperatingConfiguration]]] = Solution(configuration=[])
        current_inlet = inlet_stream
        first_target = 0

        for i, (group, group_solver) in enumerate(zip(self._groups, self._group_solvers, strict=True)):
            targets = pressure_targets[first_target : first_target + len(group)]
            first_target += len(group)

            try:
                group_solution = group_solver.find_solution(targets, current_inlet)
                # MultiPressureSolver has already applied its own configuration, PipelineSectionSolver has not
                if len(group) == 1 and group_solution.success:
                    group[0].get_runner().apply_configurations(group_solution.configuration)

                solution = solution.combine(group_solution)
                if not solution.success:
                    logger.debug("Shaft group %d failed to reach its pressure targets.", i)
                    return solution

                for section in group:
                    current_inlet = section.get_runner().run(inlet_stream=current_inlet)
            except DidNotConvergeError as e:
                return Solution(configuration=solution.configuration, failure=ConvergenceFailure.from_error(e))
            except ProcessError as e:
                return Solution(configuration=solution.configuration, failure=process_error_to_failure(e))

        return solution
