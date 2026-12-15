"""Tests for MultiShaftSolver edge cases."""

import pytest

from libecalc.common.errors.exceptions import ProgrammingError
from libecalc.process.process_solver.float_constraint import FloatConstraint
from libecalc.process.process_solver.multi_shaft_solver import MultiShaftSolver
from libecalc.process.process_solver.pipeline_section import Pipeline
from libecalc.process.process_solver.pipeline_solver_factory import create_pipeline_solver
from libecalc.process.process_solver.solver import TargetDirection, TargetPressureUnreachableFailure
from libecalc.process.shaft import VariableSpeedShaft


def test_mismatched_targets_raises(single_compressor_pipeline_section_factory, stream_factory):
    pipelines = [
        single_compressor_pipeline_section_factory(
            min_rate=200,
            max_rate=5000,
            head_hi=200_000,
            head_lo=140_000,
            inlet_temperature_kelvin=303.15,
        )
    ]
    solver = MultiShaftSolver(pipeline_sections=pipelines)
    inlet = stream_factory(standard_rate_m3_per_day=1_500_000.0, pressure_bara=30.0, temperature_kelvin=303.15)

    with pytest.raises(ProgrammingError, match="Number of pressure targets"):
        solver.find_solution([FloatConstraint(50.0), FloatConstraint(100.0)], inlet)


def test_empty_pipelines(stream_factory):
    solver = MultiShaftSolver(pipeline_sections=[])
    inlet = stream_factory(standard_rate_m3_per_day=1_500_000.0, pressure_bara=30.0, temperature_kelvin=303.15)

    solution = solver.find_solution([], inlet)

    assert solution.success
    assert solution.configuration == []
    assert solution.failure is None


def test_unreachable_target_reports_failure(single_compressor_pipeline_section_factory, stream_factory):
    """A target far beyond the chart capability should return success=False."""
    pipelines = [
        single_compressor_pipeline_section_factory(
            min_rate=200,
            max_rate=5000,
            head_hi=200_000,
            head_lo=140_000,
            inlet_temperature_kelvin=303.15,
        )
    ]
    solver = MultiShaftSolver(pipeline_sections=pipelines)
    inlet = stream_factory(standard_rate_m3_per_day=1_500_000.0, pressure_bara=30.0, temperature_kelvin=303.15)

    # 9000 bara from 30 bara inlet is far beyond what a single stage can deliver
    solution = solver.find_solution([FloatConstraint(9000.0)], inlet)

    assert not solution.success
    assert solution.failure is not None


def test_second_pipeline_failure_preserves_first_failure(single_compressor_pipeline_section_factory, stream_factory):
    """When multiple pipelines fail, the first failure is preserved."""
    pipelines = [
        single_compressor_pipeline_section_factory(
            min_rate=200,
            max_rate=5000,
            head_hi=200_000,
            head_lo=140_000,
            inlet_temperature_kelvin=303.15,
        ),
        single_compressor_pipeline_section_factory(
            min_rate=200,
            max_rate=5000,
            head_hi=200_000,
            head_lo=140_000,
            inlet_temperature_kelvin=303.15,
        ),
    ]
    solver = MultiShaftSolver(pipeline_sections=pipelines)
    inlet = stream_factory(standard_rate_m3_per_day=1_500_000.0, pressure_bara=30.0, temperature_kelvin=303.15)

    # Both targets unreachable
    solution = solver.find_solution([FloatConstraint(9000.0), FloatConstraint(90000.0)], inlet)

    assert not solution.success
    assert solution.failure is not None
    # Configurations are still collected (best-effort from each pipeline)
    assert len(solution.configuration) > 0


CHART = {"min_rate": 200, "max_rate": 5000, "head_hi": 200_000, "head_lo": 140_000, "inlet_temperature_kelvin": 303.15}


@pytest.fixture
def inlet(stream_factory):
    return stream_factory(standard_rate_m3_per_day=1_500_000.0, pressure_bara=30.0, temperature_kelvin=303.15)


def _outlet_pressures(sections, inlet):
    pressures = []
    stream = inlet
    for section in sections:
        stream = section.get_runner().run(inlet_stream=stream)
        pressures.append(stream.pressure_bara)
    return pressures


def test_two_sections_on_shaft_a_then_one_on_shaft_b(single_compressor_pipeline_section_factory, inlet):
    shaft_a, shaft_b = VariableSpeedShaft(), VariableSpeedShaft()
    sections = [
        single_compressor_pipeline_section_factory(shaft=shaft_a, **CHART),
        single_compressor_pipeline_section_factory(shaft=shaft_a, **CHART),
        single_compressor_pipeline_section_factory(shaft=shaft_b, **CHART),
    ]
    pipeline = Pipeline(sections)
    targets = [FloatConstraint(60.0), FloatConstraint(120.0), FloatConstraint(200.0)]

    solver = create_pipeline_solver(pipeline)
    solution = solver.find_solution(targets, inlet)

    assert isinstance(solver, MultiShaftSolver)
    assert solution.success
    assert solution.get_configuration(shaft_a.get_id()) is not None
    assert solution.get_configuration(shaft_b.get_id()) is not None
    assert _outlet_pressures(sections, inlet) == pytest.approx([60.0, 120.0, 200.0], rel=1e-3)


def test_shaft_split_by_another_shaft_is_rejected(single_compressor_pipeline_section_factory):
    shaft_a, shaft_b = VariableSpeedShaft(), VariableSpeedShaft()
    sections = [
        single_compressor_pipeline_section_factory(shaft=shaft_a, **CHART),
        single_compressor_pipeline_section_factory(shaft=shaft_b, **CHART),
        single_compressor_pipeline_section_factory(shaft=shaft_a, **CHART),
    ]

    with pytest.raises(ProgrammingError, match="next to each other"):
        MultiShaftSolver(sections)


def test_failure_in_middle_group_keeps_earlier_configuration(single_compressor_pipeline_section_factory, inlet):
    shaft_a, shaft_b, shaft_c = VariableSpeedShaft(), VariableSpeedShaft(), VariableSpeedShaft()
    sections = [
        single_compressor_pipeline_section_factory(shaft=shaft, **CHART) for shaft in (shaft_a, shaft_b, shaft_c)
    ]
    targets = [FloatConstraint(60.0), FloatConstraint(9000.0), FloatConstraint(9500.0)]

    solution = MultiShaftSolver(sections).find_solution(targets, inlet)

    assert not solution.success
    assert isinstance(solution.failure, TargetPressureUnreachableFailure)
    assert solution.failure.source_id == sections[1].get_id()
    assert solution.get_configuration(shaft_a.get_id()) is not None
    assert not shaft_c.speed_is_defined


def test_failure_inside_shared_shaft_group_stops_downstream(single_compressor_pipeline_section_factory, inlet):
    shaft_a, shaft_b = VariableSpeedShaft(), VariableSpeedShaft()
    sections = [
        single_compressor_pipeline_section_factory(shaft=shaft_a, **CHART),
        single_compressor_pipeline_section_factory(shaft=shaft_a, **CHART),
        single_compressor_pipeline_section_factory(shaft=shaft_b, **CHART),
    ]
    targets = [FloatConstraint(60.0), FloatConstraint(9000.0), FloatConstraint(9500.0)]

    solution = MultiShaftSolver(sections).find_solution(targets, inlet)

    assert not solution.success
    assert isinstance(solution.failure, TargetPressureUnreachableFailure)
    assert solution.failure.source_id == sections[1].get_id()
    assert not shaft_b.speed_is_defined


def test_failure_after_shared_shaft_group_keeps_its_configuration(single_compressor_pipeline_section_factory, inlet):
    shaft_a, shaft_b = VariableSpeedShaft(), VariableSpeedShaft()
    sections = [
        single_compressor_pipeline_section_factory(shaft=shaft, **CHART) for shaft in (shaft_a, shaft_a, shaft_b)
    ]
    targets = [FloatConstraint(60.0), FloatConstraint(120.0), FloatConstraint(9000.0)]

    solution = MultiShaftSolver(sections).find_solution(targets, inlet)

    assert not solution.success
    assert isinstance(solution.failure, TargetPressureUnreachableFailure)
    assert solution.failure.source_id == sections[2].get_id()
    assert solution.get_configuration(shaft_a.get_id()) is not None


def test_pressure_control_failure_in_shared_shaft_group_identifies_the_section(
    single_compressor_pipeline_section_factory, inlet
):
    """The second section needs a speed where the first cannot get down to its target, even at full recirculation."""
    shaft_a, shaft_b = VariableSpeedShaft(), VariableSpeedShaft()
    sections = [
        single_compressor_pipeline_section_factory(shaft=shaft, **CHART) for shaft in (shaft_a, shaft_a, shaft_b)
    ]
    targets = [FloatConstraint(55.0), FloatConstraint(200.0), FloatConstraint(250.0)]

    solution = MultiShaftSolver(sections).find_solution(targets, inlet)

    assert isinstance(solution.failure, TargetPressureUnreachableFailure)
    assert solution.failure.direction == TargetDirection.MIN_ABOVE_TARGET
    assert solution.failure.source_id == sections[0].get_id()


def test_failed_solve_does_not_keep_speed_from_an_earlier_solve(single_compressor_pipeline_section_factory, inlet):
    shaft_a, shaft_b = VariableSpeedShaft(), VariableSpeedShaft()
    sections = [single_compressor_pipeline_section_factory(shaft=shaft, **CHART) for shaft in (shaft_a, shaft_b)]
    solver = MultiShaftSolver(sections)
    assert solver.find_solution([FloatConstraint(60.0), FloatConstraint(120.0)], inlet).success
    assert shaft_b.speed_is_defined

    solution = solver.find_solution([FloatConstraint(9000.0), FloatConstraint(9500.0)], inlet)

    assert not solution.success
    assert not shaft_b.speed_is_defined
    with pytest.raises(ValueError, match="Speed not set"):
        sections[1].get_runner().run(inlet_stream=inlet)


def test_pipeline_without_sections_is_rejected():
    with pytest.raises(ProgrammingError, match="without sections"):
        create_pipeline_solver(Pipeline([]))
