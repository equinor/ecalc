from libecalc.common.errors.exceptions import ProgrammingError
from libecalc.process.process_solver.multi_pressure_solver import MultiPressureSolver
from libecalc.process.process_solver.multi_shaft_solver import MultiShaftSolver
from libecalc.process.process_solver.pipeline_section import Pipeline
from libecalc.process.process_solver.pipeline_section_solver import PipelineSectionSolver
from libecalc.process.process_solver.pipeline_solver import PipelineSolver


def create_pipeline_solver(pipeline: Pipeline) -> PipelineSolver:
    pipeline_sections = pipeline.get_process_pipeline_sections()
    if not pipeline_sections:
        raise ProgrammingError("Cannot create a solver for a pipeline without sections.")
    if len(pipeline_sections) == 1:
        return PipelineSectionSolver(pipeline_section=pipeline_sections[0])
    if len({section.get_shaft_configuration_handler_id() for section in pipeline_sections}) == 1:
        return MultiPressureSolver(pipeline=pipeline)
    return MultiShaftSolver(pipeline_sections)
