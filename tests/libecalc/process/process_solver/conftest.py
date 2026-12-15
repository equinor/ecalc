from collections.abc import Sequence

import pytest

from libecalc.common.utils.ecalc_uuid import ecalc_id_generator
from libecalc.ecalc_model.process_simulation import PressureControlType
from libecalc.process.chart import ChartCurve
from libecalc.process.chart.chart import ChartData
from libecalc.process.process_pipeline.process_pipeline import ProcessPipelineId, ProcessPipelineSectionId
from libecalc.process.process_pipeline.process_unit import ProcessUnit
from libecalc.process.process_solver.anti_surge.anti_surge_strategy import AntiSurgeStrategy
from libecalc.process.process_solver.anti_surge.common_asv import CommonASVAntiSurgeStrategy
from libecalc.process.process_solver.anti_surge.individual_asv import IndividualASVAntiSurgeStrategy
from libecalc.process.process_solver.configuration import ConfigurationHandlerId
from libecalc.process.process_solver.multi_pressure_solver import MultiPressureSolver
from libecalc.process.process_solver.pipeline_section import Pipeline, PipelineSection
from libecalc.process.process_solver.pipeline_section_solver import PipelineSectionSolver
from libecalc.process.process_solver.pressure_control.common_asv import CommonASVPressureControlStrategy
from libecalc.process.process_solver.pressure_control.downstream_choke import (
    DownstreamChokePressureControlStrategy,
)
from libecalc.process.process_solver.pressure_control.individual_asv import (
    IndividualASVPressureControlStrategy,
    IndividualASVRateControlStrategy,
)
from libecalc.process.process_solver.pressure_control.pressure_control_strategy import PressureControlStrategy
from libecalc.process.process_solver.pressure_control.upstream_choke import UpstreamChokePressureControlStrategy
from libecalc.process.process_solver.process_runner import ProcessRunner
from libecalc.process.process_solver.recirculation_loop import RecirculationLoop
from libecalc.process.process_units.compressor import Compressor
from libecalc.process.shaft import Shaft, VariableSpeedShaft
from libecalc.testing.chart_data_factory import ChartDataFactory
from libecalc.testing.no_asv import NoASVAntiSurgeStrategy
from tests.libecalc.process.helpers import ProcessSolverBuilder, ProcessSolverSystem, StageConfig


@pytest.fixture
def build_solver_system(fluid_service):
    def create(
        *,
        chart_data: ChartData | None = None,
        stages: Sequence[StageConfig] | None = None,
        pressure_control_type: PressureControlType,
        inlet_temperature_kelvin: float = 303.15,
        remove_liquid_after_cooling: bool = True,
    ) -> ProcessSolverSystem:
        if stages is None:
            if chart_data is None:
                raise ValueError("Either chart_data or stages must be provided")
            stages = [
                StageConfig(
                    chart_data=chart_data,
                    inlet_temperature_kelvin=inlet_temperature_kelvin,
                    remove_liquid_after_cooling=remove_liquid_after_cooling,
                )
            ]

        return ProcessSolverBuilder(
            stages=stages,
            pressure_control_type=pressure_control_type,
            fluid_service=fluid_service,
        ).build()

    return create


@pytest.fixture
def with_common_asv(recirculation_loop_factory, direct_mixer_factory, direct_splitter_factory):
    """Factory fixture: wrap all units in a single RecirculationLoop.

    Returns the loop, its ID, and the first compressor found in units.
    """

    def create(units: list[ProcessUnit]) -> tuple[RecirculationLoop, Sequence[ProcessUnit]]:
        mixer = direct_mixer_factory()
        splitter = direct_splitter_factory()
        loop = recirculation_loop_factory(mixer=mixer, splitter=splitter)
        return loop, [mixer, *units, splitter]

    return create


@pytest.fixture
def with_individual_asv(with_common_asv):
    """Factory fixture: wrap each Compressor in its own RecirculationLoop.

    Non-compressor units (e.g. TemperatureSetter) are kept in-place outside the loop.
    Returns the transformed unit list, the loop (configuration handler) list, and the compressor references.
    """

    def create(
        units: list[ProcessUnit],
    ) -> tuple[list[ProcessUnit], list[RecirculationLoop]]:
        process_units, loops = [], []
        for unit in units:
            if isinstance(unit, Compressor):
                recirculation_loop, loop_process_units = with_common_asv([unit])
                process_units.extend(loop_process_units)
                loops.append(recirculation_loop)
            else:
                process_units.append(unit)
        return process_units, loops

    return create


@pytest.fixture
def pipeline_section_factory(root_finding_strategy):
    def create_segment(
        runner: ProcessRunner,
        anti_surge_strategy: AntiSurgeStrategy,
        pressure_control_strategy: PressureControlStrategy,
        process_pipeline_id: ProcessPipelineId,
        shaft: Shaft,
    ) -> PipelineSection:
        return PipelineSection(
            shaft_configuration_handler_id=shaft.get_id(),
            process_pipeline_id=process_pipeline_id,
            process_pipeline_section_id=ProcessPipelineSectionId(
                ecalc_id_generator()
            ),  # Just generating on the fly, until we know if we need to supply a valid ref or not
            runner=runner,
            anti_surge_strategy=anti_surge_strategy,
            pressure_control_strategy=pressure_control_strategy,
            speed_boundary=shaft.get_speed_boundary(),
            root_finding_strategy=root_finding_strategy,
        )

    return create_segment


@pytest.fixture
def pipeline_section_solver_factory(pipeline_section_factory):
    def create_segment_solver(
        shaft: Shaft,
        runner: ProcessRunner,
        anti_surge_strategy: AntiSurgeStrategy,
        pressure_control_strategy: PressureControlStrategy,
        process_pipeline_id: ProcessPipelineId,
    ) -> PipelineSectionSolver:
        return PipelineSectionSolver(
            pipeline_section_factory(
                shaft=shaft,
                runner=runner,
                anti_surge_strategy=anti_surge_strategy,
                pressure_control_strategy=pressure_control_strategy,
                process_pipeline_id=process_pipeline_id,
            )
        )

    return create_segment_solver


@pytest.fixture
def common_asv_anti_surge_strategy_factory(root_finding_strategy):
    def create(
        runner: ProcessRunner,
        recirculation_loop_id: ConfigurationHandlerId,
        first_compressor: Compressor,
    ) -> CommonASVAntiSurgeStrategy:
        return CommonASVAntiSurgeStrategy(
            simulator=runner,
            recirculation_loop_id=recirculation_loop_id,
            first_compressor=first_compressor,
            root_finding_strategy=root_finding_strategy,
        )

    return create


@pytest.fixture
def individual_asv_anti_surge_strategy_factory():
    def create(
        runner: ProcessRunner,
        recirculation_loop_ids: list[ConfigurationHandlerId],
        compressors: list[Compressor],
    ) -> IndividualASVAntiSurgeStrategy:
        return IndividualASVAntiSurgeStrategy(
            recirculation_loop_ids=recirculation_loop_ids,
            compressors=compressors,
            simulator=runner,
        )

    return create


@pytest.fixture
def common_asv_pressure_control_strategy_factory(root_finding_strategy):
    def create(
        runner: ProcessRunner,
        recirculation_loop_id: ConfigurationHandlerId,
        first_compressor: Compressor,
    ) -> CommonASVPressureControlStrategy:
        return CommonASVPressureControlStrategy(
            simulator=runner,
            recirculation_loop_id=recirculation_loop_id,
            first_compressor=first_compressor,
            root_finding_strategy=root_finding_strategy,
        )

    return create


@pytest.fixture
def individual_asv_rate_control_strategy_factory(root_finding_strategy):
    def create(
        runner: ProcessRunner,
        recirculation_loop_ids: list[ConfigurationHandlerId],
        compressors: list[Compressor],
    ) -> IndividualASVRateControlStrategy:
        return IndividualASVRateControlStrategy(
            simulator=runner,
            recirculation_loop_ids=recirculation_loop_ids,
            compressors=compressors,
            root_finding_strategy=root_finding_strategy,
        )

    return create


@pytest.fixture
def individual_asv_pressure_control_strategy_factory(root_finding_strategy):
    def create(
        runner: ProcessRunner,
        recirculation_loop_ids: list[ConfigurationHandlerId],
        compressors: list[Compressor],
    ) -> IndividualASVPressureControlStrategy:
        return IndividualASVPressureControlStrategy(
            simulator=runner,
            recirculation_loop_ids=recirculation_loop_ids,
            compressors=compressors,
            root_finding_strategy=root_finding_strategy,
        )

    return create


@pytest.fixture
def upstream_choke_pressure_control_strategy_factory(root_finding_strategy):
    def create(
        runner: ProcessRunner,
        choke_configuration_handler_id: ConfigurationHandlerId,
        anti_surge_strategy: AntiSurgeStrategy | None = None,
    ) -> UpstreamChokePressureControlStrategy:
        return UpstreamChokePressureControlStrategy(
            simulator=runner,
            choke_configuration_handler_id=choke_configuration_handler_id,
            root_finding_strategy=root_finding_strategy,
            anti_surge_strategy=anti_surge_strategy or NoASVAntiSurgeStrategy(),
        )

    return create


@pytest.fixture
def downstream_choke_pressure_control_strategy_factory():
    def create(
        runner: ProcessRunner,
        choke_configuration_handler_id: ConfigurationHandlerId,
    ) -> DownstreamChokePressureControlStrategy:
        return DownstreamChokePressureControlStrategy(
            simulator=runner,
            choke_configuration_handler_id=choke_configuration_handler_id,
        )

    return create


@pytest.fixture
def multi_pressure_solver_factory():
    def create_multi_pressure_solver(
        pipeline: Pipeline,
    ) -> MultiPressureSolver:
        return MultiPressureSolver(pipeline=pipeline)

    return create_multi_pressure_solver


@pytest.fixture
def variable_speed_chart_data_factory():
    def create_variable_speed_chart_data(chart_data_factory, *, min_rate, max_rate, head_hi, head_lo, eff):
        return chart_data_factory.from_curves(
            curves=[
                ChartCurve(
                    speed_rpm=75.0,
                    rate_actual_m3_hour=[min_rate, max_rate],
                    polytropic_head_joule_per_kg=[head_hi, head_lo],
                    efficiency_fraction=[eff, eff],
                ),
                ChartCurve(
                    speed_rpm=105.0,
                    rate_actual_m3_hour=[min_rate, max_rate],
                    polytropic_head_joule_per_kg=[head_hi * 1.05, head_lo * 1.05],
                    efficiency_fraction=[eff, eff],
                ),
            ],
            control_margin=0.0,
        )

    return create_variable_speed_chart_data


@pytest.fixture
def affinity_law_scaled_variable_speed_chart_data_factory():
    def create_variable_speed_chart(
        min_rate: float, max_rate: float, head_hi: float, head_lo: float, eff: float = 0.75
    ):
        """Five affinity-law-scaled speed curves (60–100 rpm)."""
        curves = []
        for n in [60.0, 70.0, 80.0, 90.0, 100.0]:
            f = n / 100.0
            curves.append(
                ChartCurve(
                    speed_rpm=n,
                    rate_actual_m3_hour=[min_rate * f, max_rate * f],
                    polytropic_head_joule_per_kg=[head_hi * f**2, head_lo * f**2],
                    efficiency_fraction=[eff, eff],
                )
            )
        return ChartDataFactory.from_curves(curves, control_margin=0.0)

    return create_variable_speed_chart


@pytest.fixture()
def single_compressor_pipeline_section_factory(
    affinity_law_scaled_variable_speed_chart_data_factory,
    pipeline_section_factory,
    compressor_factory,
    recirculation_loop_factory,
    process_runner_factory,
    temperature_setter_factory,
    direct_mixer_factory,
    direct_splitter_factory,
    individual_asv_anti_surge_strategy_factory,
    individual_asv_pressure_control_strategy_factory,
):
    def create_segment(
        *,
        min_rate: float,
        max_rate: float,
        head_hi: float,
        head_lo: float,
        inlet_temperature_kelvin: float,
        shaft: Shaft | None = None,
    ) -> PipelineSection:
        """One process section: TemperatureSetter → Compressor with individual ASV. Own shaft unless one is given."""
        chart_data = affinity_law_scaled_variable_speed_chart_data_factory(min_rate, max_rate, head_hi, head_lo)

        compressor = compressor_factory(
            chart_data=chart_data,
        )

        shaft = shaft or VariableSpeedShaft()
        shaft.connect(compressor)

        mixer = direct_mixer_factory()
        splitter = direct_splitter_factory()
        loop = recirculation_loop_factory(
            mixer=mixer,
            splitter=splitter,
        )

        runner = process_runner_factory(
            configuration_handlers=[shaft, loop],
            units=[
                temperature_setter_factory(required_temperature_kelvin=inlet_temperature_kelvin),
                mixer,
                compressor,
                splitter,
            ],
        )

        anti_surge = individual_asv_anti_surge_strategy_factory(
            recirculation_loop_ids=[loop.get_id()],
            compressors=[compressor],
            runner=runner,
        )
        pressure_control = individual_asv_pressure_control_strategy_factory(
            runner=runner,
            recirculation_loop_ids=[loop.get_id()],
            compressors=[compressor],
        )

        return pipeline_section_factory(
            process_pipeline_id=ProcessPipelineId(ecalc_id_generator()),
            runner=runner,
            anti_surge_strategy=anti_surge,
            pressure_control_strategy=pressure_control,
            shaft=shaft,
        )

    return create_segment
