import re
from datetime import datetime
from uuid import uuid4

import pytest

from libecalc.common.errors.ecalc_validation_error import EcalcValidationException
from libecalc.common.time_utils import Period
from libecalc.ecalc_model.equipment.equipment_id import EquipmentId
from libecalc.ecalc_model.equipment.shaft_equipment import ShaftEquipment
from libecalc.ecalc_model.process.configuration_handlers import TimeSeriesShaftConfigurationHandler
from libecalc.ecalc_model.process.process_units import (
    TimeSeriesChokeProcessUnit,
    TimeSeriesCompressorProcessUnit,
    TimeSeriesDirectMixerProcessUnit,
    TimeSeriesDirectSplitterProcessUnit,
    TimeSeriesInletProcessUnit,
    TimeSeriesLiquidRemoverProcessUnit,
    TimeSeriesOutletProcessUnit,
    TimeSeriesPressureDropperProcessUnit,
    TimeSeriesTemperatureSetterProcessUnit,
)
from libecalc.ecalc_model.process_simulation import Constraint
from libecalc.ecalc_model.timeline_event import TimelineEvent, TimelineEventService, TimelineEventType
from libecalc.ecalc_model.timeline_phase import TimelinePhaseService
from libecalc.presentation.yaml.mappers.timeline_phase_mapper import TimelinePhaseMapper
from libecalc.presentation.yaml.yaml_types.process.yaml_process_pipeline import (
    PipelineEventAction,
    PipelineEventChangeType,
    YamlPipelineChange,
)
from libecalc.presentation.yaml.yaml_types.process.yaml_process_simulation import YamlProcessConstraint
from libecalc.process.process_solver.anti_surge.anti_surge_strategy import AntiSurgeType
from libecalc.process.process_solver.pressure_control.pressure_control_strategy import PressureControlType
from libecalc.testing.process_builders import (
    YamlCommonStreamDistributionBuilder,
    YamlCompressorChartBuilder,
    YamlCompressorModelChartBuilder,
    YamlCurveBuilder,
    YamlLiquidRemoverBuilder,
    YamlMixerBuilder,
    YamlPressureDropperBuilder,
    YamlProcessPipelineBuilder,
    YamlProcessScenarioBuilder,
    YamlProcessSimulationBuilder,
    YamlSplitterBuilder,
    YamlTemperatureSetterBuilder,
    YamlTimelinePhaseBuilder,
)

PERIOD = Period(start=datetime(2020, 1, 1), end=datetime(2030, 1, 1))


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def _simple_pipeline(name: str = "train_1"):
    return (
        YamlProcessPipelineBuilder()
        .with_name(name)
        .with_item(YamlPressureDropperBuilder().with_test_data().validate())
        .with_item(YamlTemperatureSetterBuilder().with_test_data().validate())
        .with_item(YamlLiquidRemoverBuilder().with_test_data().validate())
        .with_compressor_item(compressor=f"{name} compressor")
        .validate()
    )


def _build_simulation_with_pipeline(
    pipeline,
    name: str = "test_sim",
    pressure_control: PressureControlType = "DOWNSTREAM_CHOKE",
    outlet_pressure: float = 100.0,
):
    """Build a YamlProcessSimulation with one pipeline and default stream distribution.
    Returns (simulation, pipeline_references) tuple."""
    builder = (
        YamlProcessSimulationBuilder()
        .with_name(name)
        .with_pipeline(
            pipeline,
            pressure_control=pressure_control,
            outlet_pressure=outlet_pressure,
        )
        .with_stream_distribution(YamlCommonStreamDistributionBuilder().with_test_data(pipeline.name).validate())
    )
    return builder.validate(), builder.get_pipeline_references()


# ---------------------------------------------------------------------------
# Tests: basic structure
# ---------------------------------------------------------------------------


def test_mapper_returns_one_pipeline_per_target(process_simulation_mapper_factory):
    """One ProcessPipeline is produced per YAML target."""
    builder = (
        YamlProcessSimulationBuilder()
        .with_name("multi")
        .with_pipeline(_simple_pipeline("train_a"))
        .with_pipeline(_simple_pipeline("train_b"))
        .with_stream_distribution(
            YamlCommonStreamDistributionBuilder()
            .with_test_data()
            .with_rate_fractions({"train_a": 0.5, "train_b": 0.5})
            .validate()
        )
    )
    yaml_simulation = builder.validate()

    pipelines, _ = process_simulation_mapper_factory(builder.get_pipeline_references()).map_process_simulation(
        yaml_process_simulation=yaml_simulation,
    )

    assert len(pipelines) == 2
    assert {p.get_name() for p in pipelines} == {"train_a", "train_b"}


def test_mapper_leaves_inactive_targets_out_of_the_rate_fractions(process_simulation_mapper_factory):
    builder = (
        YamlProcessSimulationBuilder()
        .with_name("multi")
        .with_pipeline(_simple_pipeline("train_a"))
        .with_pipeline(_simple_pipeline("train_b"))
        .with_stream_distribution(
            YamlCommonStreamDistributionBuilder()
            .with_test_data()
            .with_rate_fractions({"train_a": 1.0}, inactive=["train_b"])
            .validate()
        )
    )

    pipelines, simulation = process_simulation_mapper_factory(builder.get_pipeline_references()).map_process_simulation(
        yaml_process_simulation=builder.validate()
    )

    train_a_id = next(pipeline.get_id() for pipeline in pipelines if pipeline.get_name() == "train_a")
    [scenario] = simulation.scenarios
    assert set(scenario.stream_distribution.settings[0].rate_fractions) == {train_a_id}


# ---------------------------------------------------------------------------
# Tests: scenarios
# ---------------------------------------------------------------------------

SCENARIO_PERIODS = [Period(start=datetime(year, 1, 1), end=datetime(year + 1, 1, 1)) for year in range(2020, 2024)]


def _scenario(name: str, active_when: list[str], rate_fractions: dict | None, inactive: list[str] | None = None):
    builder = YamlProcessScenarioBuilder().with_name(name).with_active_when(active_when).with_inactive(inactive)
    if rate_fractions is not None:
        builder.with_stream_distribution(
            YamlCommonStreamDistributionBuilder().with_test_data().with_rate_fractions(rate_fractions).validate()
        )
    return builder.validate()


def _map_scenarios(process_simulation_mapper_factory, expression_evaluator_factory, scenarios, phase_when: dict):
    builder = (
        YamlProcessSimulationBuilder()
        .with_name("multi")
        .with_pipeline(_simple_pipeline("train_a"))
        .with_pipeline(_simple_pipeline("train_b"))
        .with_scenarios(scenarios)
    )
    timeline_phases = TimelinePhaseMapper().map_phases(
        {
            reference: YamlTimelinePhaseBuilder().with_test_data().with_when(when).validate()
            for reference, when in phase_when.items()
        }
    )
    mapper = process_simulation_mapper_factory(
        builder.get_pipeline_references(),
        timeline_phase_service=TimelinePhaseService(timeline_phases),
        expression_evaluator=expression_evaluator_factory.from_periods(
            periods=SCENARIO_PERIODS, variables={"SIM;PHASE": [0, 1, 1, 2]}
        ),
    )
    return mapper.map_process_simulation(yaml_process_simulation=builder.validate())


def test_mapper_maps_each_scenario_to_the_periods_where_any_of_its_phases_is_active(
    process_simulation_mapper_factory, expression_evaluator_factory
):
    _, simulation = _map_scenarios(
        process_simulation_mapper_factory,
        expression_evaluator_factory,
        scenarios=[
            _scenario("normal", ["start", "end"], {"train_a": 0.5, "train_b": 0.5}),
            _scenario("train_b_maintenance", ["maintenance"], {"train_a": 1.0}, inactive=["train_b"]),
        ],
        phase_when={"start": "SIM;PHASE == 0", "maintenance": "SIM;PHASE == 1", "end": "SIM;PHASE == 2"},
    )

    normal, maintenance = simulation.scenarios
    assert normal.periods == [SCENARIO_PERIODS[0], SCENARIO_PERIODS[3]]
    assert maintenance.periods == SCENARIO_PERIODS[1:3]


def test_mapper_maps_a_scenario_with_all_targets_inactive_without_stream_distribution(
    process_simulation_mapper_factory, expression_evaluator_factory
):
    _, simulation = _map_scenarios(
        process_simulation_mapper_factory,
        expression_evaluator_factory,
        scenarios=[
            _scenario("normal", ["normal"], {"train_a": 0.5, "train_b": 0.5}),
            _scenario("shutdown", ["shutdown"], None, inactive=["train_a", "train_b"]),
        ],
        phase_when={"normal": "SIM;PHASE < 2", "shutdown": "SIM;PHASE == 2"},
    )

    normal, shutdown = simulation.scenarios
    assert shutdown.stream_distribution is None
    assert simulation.get_inlet_streams() == normal.get_inlet_streams()


@pytest.mark.parametrize(
    "maintenance_when, expected_error",
    [
        (
            "SIM;PHASE >= 1",
            "Scenarios normal and maintenance are active at the same time from 2021-01-01 to 2022-01-01, "
            "check ACTIVE_WHEN.",
        ),
        ("SIM;PHASE == 3", "No scenario is active from 2023-01-01 to 2024-01-01, check ACTIVE_WHEN."),
    ],
    ids=["overlap", "gap"],
)
def test_mapper_requires_exactly_one_active_scenario_per_period(
    process_simulation_mapper_factory, expression_evaluator_factory, maintenance_when, expected_error
):
    with pytest.raises(EcalcValidationException, match=re.escape(expected_error)):
        _map_scenarios(
            process_simulation_mapper_factory,
            expression_evaluator_factory,
            scenarios=[
                _scenario("normal", ["normal"], {"train_a": 0.5, "train_b": 0.5}),
                _scenario("maintenance", ["maintenance"], {"train_a": 1.0}, inactive=["train_b"]),
            ],
            phase_when={"normal": "SIM;PHASE < 2", "maintenance": maintenance_when},
        )


# ---------------------------------------------------------------------------
# Tests: pipeline composition (mapper adds infrastructure units)
# ---------------------------------------------------------------------------


def test_mapper_wraps_compressor_segment_with_mixer_and_splitter(process_simulation_mapper_factory):
    """Each compressor is wrapped with DirectMixer + DirectSplitter to enable ASV recirculation.
    This is not visible in YAML but added by the mapper. The mixer sits directly in front of the
    compressor so upstream units (e.g. LiquidRemover) do not act on the recirculated gas."""
    yaml_simulation, refs = _build_simulation_with_pipeline(_simple_pipeline())

    pipelines, _ = process_simulation_mapper_factory(refs).map_process_simulation(
        yaml_process_simulation=yaml_simulation,
    )

    units = pipelines[0].get_process_units()
    assert isinstance(units[0], TimeSeriesInletProcessUnit)
    assert isinstance(units[-1], TimeSeriesOutletProcessUnit)
    compressor_index = next(i for i, u in enumerate(units) if isinstance(u, TimeSeriesCompressorProcessUnit))
    assert isinstance(units[compressor_index - 1], TimeSeriesDirectMixerProcessUnit)
    assert isinstance(units[compressor_index + 1], TimeSeriesDirectSplitterProcessUnit)


def test_mapper_preserves_yaml_unit_order_inside_segment(process_simulation_mapper_factory):
    """User-defined units appear in the order specified in YAML."""
    yaml_simulation, refs = _build_simulation_with_pipeline(_simple_pipeline())

    pipelines, _ = process_simulation_mapper_factory(refs).map_process_simulation(
        yaml_process_simulation=yaml_simulation,
    )

    units = pipelines[0].get_process_units()

    def position_of(unit_type):
        return next(i for i, u in enumerate(units) if isinstance(u, unit_type))

    # YAML order: PressureDropper → TemperatureSetter → LiquidRemover → Compressor
    assert position_of(TimeSeriesPressureDropperProcessUnit) < position_of(TimeSeriesTemperatureSetterProcessUnit)
    assert position_of(TimeSeriesTemperatureSetterProcessUnit) < position_of(TimeSeriesLiquidRemoverProcessUnit)
    assert position_of(TimeSeriesLiquidRemoverProcessUnit) < position_of(TimeSeriesCompressorProcessUnit)


def test_mapper_adds_choke_for_downstream_choke_pressure_control(process_simulation_mapper_factory):
    """DOWNSTREAM_CHOKE pressure control adds a Choke at the end of the pipeline."""
    yaml_simulation, refs = _build_simulation_with_pipeline(_simple_pipeline(), pressure_control="DOWNSTREAM_CHOKE")

    pipelines, _ = process_simulation_mapper_factory(refs).map_process_simulation(
        yaml_process_simulation=yaml_simulation,
    )

    units = pipelines[0].get_process_units()
    assert isinstance(units[0], TimeSeriesInletProcessUnit)
    assert isinstance(units[-2], TimeSeriesChokeProcessUnit)
    assert isinstance(units[-1], TimeSeriesOutletProcessUnit)


def test_mapper_adds_choke_for_upstream_choke_pressure_control(process_simulation_mapper_factory):
    """UPSTREAM_CHOKE pressure control adds a Choke at the very start of the pipeline."""
    yaml_simulation, refs = _build_simulation_with_pipeline(_simple_pipeline(), pressure_control="UPSTREAM_CHOKE")

    pipelines, _ = process_simulation_mapper_factory(refs).map_process_simulation(
        yaml_process_simulation=yaml_simulation,
    )

    units = pipelines[0].get_process_units()
    assert isinstance(units[0], TimeSeriesInletProcessUnit)
    assert isinstance(units[1], TimeSeriesChokeProcessUnit)
    assert isinstance(units[-1], TimeSeriesOutletProcessUnit)


def test_mixer_and_splitter_are_placed_between_asv_loops(process_simulation_mapper_factory):
    """Mixer and Splitter must sit between ASV recirculation loops, not inside one."""
    yaml_pipeline = (
        YamlProcessPipelineBuilder()
        .with_name("train_with_mixer_and_splitter")
        .with_item(YamlTemperatureSetterBuilder().with_test_data().validate())
        .with_compressor_item(compressor="compressor_1")
        .with_item(YamlSplitterBuilder().with_test_data().validate())
        .with_item(YamlMixerBuilder().with_test_data().validate())
        .with_item(YamlTemperatureSetterBuilder().with_test_data().validate())
        .with_compressor_item(compressor="compressor_2")
        .validate()
    )
    yaml_simulation, refs = _build_simulation_with_pipeline(yaml_pipeline, pressure_control="INDIVIDUAL_ASV_RATE")

    pipelines, _ = process_simulation_mapper_factory(refs).map_process_simulation(
        yaml_process_simulation=yaml_simulation,
    )

    units = pipelines[0].get_process_units()
    unit_types = [type(u).__name__ for u in units]

    assert unit_types == [
        "TimeSeriesInletProcessUnit",
        "TimeSeriesTemperatureSetterProcessUnit",
        "TimeSeriesDirectMixerProcessUnit",
        "TimeSeriesCompressorProcessUnit",
        "TimeSeriesDirectSplitterProcessUnit",  # ASV loop 1
        "TimeSeriesSplitterProcessUnit",  # between loops
        "TimeSeriesMixerProcessUnit",  # between loops
        "TimeSeriesTemperatureSetterProcessUnit",
        "TimeSeriesDirectMixerProcessUnit",
        "TimeSeriesCompressorProcessUnit",
        "TimeSeriesDirectSplitterProcessUnit",  # ASV loop 2
        "TimeSeriesOutletProcessUnit",
    ]


# ---------------------------------------------------------------------------
# Tests: strategy mapping
# ---------------------------------------------------------------------------


def test_incompatible_strategies_raises_validation_exception(process_simulation_mapper_factory):
    """Test that incompatible ANTI_SURGE and PRESSURE_CONTROL strategies raise exception."""
    yaml_simulation, pipeline_references = _build_simulation_with_pipeline(_simple_pipeline())

    # Use incompatible combinations
    pipeline_name = yaml_simulation.targets[0]

    constraint = yaml_simulation.constraints[pipeline_name][0]
    constraint.anti_surge = "INDIVIDUAL_ASV"
    constraint.pressure_control = "COMMON_ASV"

    # Check that validation fails
    mapper = process_simulation_mapper_factory(pipeline_references)
    with pytest.raises(EcalcValidationException) as exc_info:
        mapper.map_process_simulation(yaml_simulation)

    assert "PRESSURE_CONTROL 'COMMON_ASV' requires ANTI_SURGE 'COMMON_ASV', got 'INDIVIDUAL_ASV'" in str(exc_info.value)


def test_incompatible_common_asv_with_individual_asv_rate(process_simulation_mapper_factory):
    """Test that COMMON_ASV anti-surge + INDIVIDUAL_ASV_RATE pressure control raises exception."""
    yaml_simulation, pipeline_references = _build_simulation_with_pipeline(_simple_pipeline())

    pipeline_name = yaml_simulation.targets[0]

    constraint = yaml_simulation.constraints[pipeline_name][0]
    constraint.anti_surge = "COMMON_ASV"
    constraint.pressure_control = "INDIVIDUAL_ASV_RATE"

    mapper = process_simulation_mapper_factory(pipeline_references)
    with pytest.raises(EcalcValidationException):
        mapper.map_process_simulation(yaml_simulation)


def test_incompatible_common_asv_with_individual_asv_pressure(process_simulation_mapper_factory):
    """Test that COMMON_ASV anti-surge + INDIVIDUAL_ASV_PRESSURE pressure control raises exception."""
    yaml_simulation, pipeline_references = _build_simulation_with_pipeline(_simple_pipeline())

    pipeline_name = yaml_simulation.targets[0]

    constraint = yaml_simulation.constraints[pipeline_name][0]
    constraint.anti_surge = "COMMON_ASV"
    constraint.pressure_control = "INDIVIDUAL_ASV_PRESSURE"

    mapper = process_simulation_mapper_factory(pipeline_references)
    with pytest.raises(EcalcValidationException):
        mapper.map_process_simulation(yaml_simulation)


def test_compatible_strategies_succeeds(process_simulation_mapper_factory):
    """Test that compatible strategies pass validation."""
    yaml_simulation, pipeline_references = _build_simulation_with_pipeline(_simple_pipeline())

    # Use compatible combinations
    pipeline_name = yaml_simulation.targets[0]

    constraint = yaml_simulation.constraints[pipeline_name][0]
    constraint.anti_surge = "INDIVIDUAL_ASV"
    constraint.pressure_control = "INDIVIDUAL_ASV_PRESSURE"

    # Run without exception
    mapper = process_simulation_mapper_factory(pipeline_references)
    mapper.map_process_simulation(yaml_simulation)


# ---------------------------------------------------------------------------
# Tests: trailing units
# ---------------------------------------------------------------------------


def test_mapper_places_trailing_units_after_last_asv_loop(process_simulation_mapper_factory):
    """Units after the last compressor are placed outside any ASV recirculation loop."""
    yaml_pipeline = (
        YamlProcessPipelineBuilder()
        .with_name("train_with_aftercooler")
        .with_item(YamlTemperatureSetterBuilder().with_test_data().validate())
        .with_compressor_item(compressor="compressor_1")
        .with_item(YamlTemperatureSetterBuilder().with_test_data().validate())
        .with_compressor_item(compressor="compressor_2")
        .with_item(YamlTemperatureSetterBuilder().with_test_data().validate())
        .validate()
    )
    yaml_simulation, refs = _build_simulation_with_pipeline(yaml_pipeline, pressure_control="INDIVIDUAL_ASV_RATE")

    pipelines, _ = process_simulation_mapper_factory(refs).map_process_simulation(
        yaml_process_simulation=yaml_simulation,
    )

    units = pipelines[0].get_process_units()

    # Two ASV loops = two DirectSplitters. Trailing TemperatureSetter should be after both.
    splitter_indices = [i for i, u in enumerate(units) if isinstance(u, TimeSeriesDirectSplitterProcessUnit)]
    assert len(splitter_indices) == 2

    trailing_temp_index = len(units) - 2
    assert isinstance(units[trailing_temp_index], TimeSeriesTemperatureSetterProcessUnit)
    assert trailing_temp_index > max(splitter_indices)


# ---------------------------------------------------------------------------
# Tests: process sections
# ---------------------------------------------------------------------------


def test_mapper_builds_single_process_problem_section(process_simulation_mapper_factory):
    """A single constraint pipeline produces one ProcessProblemSection."""
    yaml_simulation, refs = _build_simulation_with_pipeline(_simple_pipeline())
    _, simulation = process_simulation_mapper_factory(refs).map_process_simulation(
        yaml_process_simulation=yaml_simulation,
    )
    assert len(simulation.process_problems) == 1
    problem = simulation.process_problems[0]

    assert len(problem.get_configuration_handlers()) == 3
    assert isinstance(problem.get_configuration_handlers()[0], TimeSeriesShaftConfigurationHandler)

    assert len(problem.get_process_problem_sections()) == 1

    section = problem.get_process_problem_sections()[0]

    assert isinstance(section.get_constraint(), Constraint)

    # Section-specific solver handlers (ASV-loop, chokes etc.) live on the section.
    # assert any(isinstance(h, RecirculationLoop) for h in section.configuration_handlers)


def test_mapper_builds_multiple_process_problem_sections(process_simulation_mapper_factory):
    """Each mapped process section becomes a ProcessProblemSection"""
    yaml_pipeline = (
        YamlProcessPipelineBuilder()
        .with_name("train_with_intermediate_constraint")
        .with_item(YamlTemperatureSetterBuilder().with_test_data().validate())
        .with_compressor_item(compressor="compressor_1")
        .with_item(YamlMixerBuilder().with_test_data().validate())
        .with_item(YamlTemperatureSetterBuilder().with_test_data().validate())
        .with_compressor_item(compressor="compressor_2")
        .validate()
    )

    yaml_simulation, refs = _build_simulation_with_pipeline(pipeline=yaml_pipeline, pressure_control="DOWNSTREAM_CHOKE")

    constraint = YamlProcessConstraint(
        process_unit="compressor_1",
        outlet_pressure=30,
        pressure_control="INDIVIDUAL_ASV_RATE",
        anti_surge=AntiSurgeType.INDIVIDUAL_ASV,
    )
    yaml_simulation.constraints[yaml_pipeline.name].insert(0, constraint)

    pipelines, simulation = process_simulation_mapper_factory(refs).map_process_simulation(
        yaml_process_simulation=yaml_simulation,
    )

    problem = simulation.process_problems[0]

    # Train-wide handlers (currently only Shaft) remain on ProcessProblem.
    assert len(problem.get_configuration_handlers()) == 4
    assert isinstance(problem.get_configuration_handlers()[0], TimeSeriesShaftConfigurationHandler)

    # Each solver section owns its own constraint and section-specific handlers.
    assert len(problem.get_process_problem_sections()) == 2

    assert problem.get_process_problem_sections()[0].get_pressure_control().type == "INDIVIDUAL_ASV_RATE"
    assert problem.get_process_problem_sections()[1].get_pressure_control().type == "DOWNSTREAM_CHOKE"

    # assert any(isinstance(h, RecirculationLoop) for h in problem.get_process_problem_sections()[0].configuration_handlers)
    # assert any(
    #    isinstance(h, ChokeConfigurationHandler) for h in problem.get_process_problem_sections()[1].configuration_handlers
    # )

    # Intermediate sections are constrained at their last unit, the last section at the unit before the outlet.
    first_section_units, last_section_units = (
        section.get_process_units() for section in pipelines[0].get_process_pipeline_sections()
    )
    assert isinstance(first_section_units[-1], TimeSeriesDirectSplitterProcessUnit)
    assert isinstance(last_section_units[-1], TimeSeriesOutletProcessUnit)
    assert (
        problem.get_process_problem_sections()[0].get_constraint().target_process_unit_id
        == first_section_units[-1].get_id()
    )
    assert (
        problem.get_process_problem_sections()[1].get_constraint().target_process_unit_id
        == last_section_units[-2].get_id()
    )


def _map_pipeline_on_two_shafts(process_simulation_mapper_factory, constrained_compressors: list[str]):
    """Compressors a and b on shaft_ab, then c on shaft_c. The last constraint is at the pipeline outlet."""
    compressors = ["compressor_a", "compressor_b", "compressor_c"]
    pipeline_builder = YamlProcessPipelineBuilder().with_name("line")
    for compressor in compressors:
        pipeline_builder = pipeline_builder.with_compressor_item(compressor=compressor)
    yaml_simulation, refs = _build_simulation_with_pipeline(pipeline=pipeline_builder.validate())
    yaml_simulation.constraints["line"] = [
        YamlProcessConstraint(
            process_unit=process_unit,
            outlet_pressure=outlet_pressure,
            pressure_control="INDIVIDUAL_ASV_RATE",
            anti_surge=AntiSurgeType.INDIVIDUAL_ASV,
        )
        for process_unit, outlet_pressure in zip([*constrained_compressors, None], [30, 100, 200])
    ]
    ids = {compressor: EquipmentId(uuid4()) for compressor in compressors}
    shafts = {
        "shaft_ab": ShaftEquipment("shaft_ab", [ids["compressor_a"], ids["compressor_b"]]),
        "shaft_c": ShaftEquipment("shaft_c", [ids["compressor_c"]]),
    }
    return process_simulation_mapper_factory(refs, compressor_equipment_ids=ids, shafts=shafts).map_process_simulation(
        yaml_process_simulation=yaml_simulation
    )


def test_mapper_maps_pipeline_with_compressors_on_two_shafts(process_simulation_mapper_factory):
    _, simulation = _map_pipeline_on_two_shafts(process_simulation_mapper_factory, ["compressor_a", "compressor_b"])

    problem = simulation.process_problems[0]
    shafts = [h for h in problem.get_configuration_handlers() if isinstance(h, TimeSeriesShaftConfigurationHandler)]
    assert len(shafts) == 2
    assert len(problem.get_process_problem_sections()) == 3


def test_mapper_rejects_shaft_boundary_without_a_constraint(process_simulation_mapper_factory):
    with pytest.raises(EcalcValidationException, match="different shafts cannot share a section"):
        _map_pipeline_on_two_shafts(process_simulation_mapper_factory, ["compressor_a"])


# ---------------------------------------------------------------------------
# Tests: pipeline events
# ---------------------------------------------------------------------------


def test_rebundle_changes_the_model_and_keeps_the_compressor_process_unit_and_equipment_ids(
    process_simulation_mapper_factory,
):
    """A REBUNDLE swaps the compressor's model for the one in CHANGE_TO. It is the same physical compressor, so the new
    model gets the process unit id and equipment id of the compressor it replaces."""
    model_after = (
        YamlCompressorModelChartBuilder()
        .with_test_data()
        .with_chart(
            YamlCompressorChartBuilder()
            .with_test_data()
            .with_curves([YamlCurveBuilder().with_test_data().with_speed(12000.0).validate()])
            .validate()
        )
        .validate()
    )
    pipeline = (
        YamlProcessPipelineBuilder()
        .with_name("train_1")
        .with_compressor_item(compressor="comp")
        .with_changes(
            [
                YamlPipelineChange(
                    type=PipelineEventAction.CHANGE,
                    change_target="comp",
                    change_to=model_after,
                    change_type=PipelineEventChangeType.REBUNDLE,
                    ref="rebundle",
                )
            ]
        )
        .validate()
    )
    yaml_simulation, refs = _build_simulation_with_pipeline(pipeline)
    timeline_event_service = TimelineEventService(
        timeline_events=[
            TimelineEvent(
                reference="rebundle",
                title="Rebundle",
                type=TimelineEventType.OTHER,
                from_when=PERIOD.start,
                description=None,
            )
        ]
    )

    pipelines, _ = process_simulation_mapper_factory(
        refs, timeline_event_service=timeline_event_service
    ).map_process_simulation(yaml_process_simulation=yaml_simulation)

    [compressor] = [
        unit for unit in pipelines[0].get_process_units() if isinstance(unit, TimeSeriesCompressorProcessUnit)
    ]
    [event] = pipelines[0].get_events()
    assert isinstance(event.change_to, TimeSeriesCompressorProcessUnit)
    assert event.change_to.get_id() == compressor.get_id()
    assert event.change_to.compressor_equipment_id == compressor.compressor_equipment_id
    assert event.change_to.compressor_chart.maximum_speed == 12000.0
