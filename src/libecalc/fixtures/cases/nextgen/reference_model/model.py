import re
from pathlib import Path

from libecalc.ecalc_model.timeline_event import TimelineEventType
from libecalc.ecalc_model.timeline_phase import TimelinePhaseType
from libecalc.expression import Expression
from libecalc.presentation.yaml.yaml_types.components.yaml_asset import YamlNextgenAsset
from libecalc.presentation.yaml.yaml_types.energy.yaml_energy_network import (
    YamlCombustionEngineModelChange,
    YamlEnergyUnitChangeType,
    YamlGeneratorModelChange,
)
from libecalc.presentation.yaml.yaml_types.pump.yaml_pump_pipeline import (
    PumpPipelineEventAction,
    PumpPipelineEventChangeType,
    YamlPumpPipelineChange,
)
from libecalc.presentation.yaml.yaml_types.time_series.yaml_time_series import YamlTimeSeriesCollection
from libecalc.presentation.yaml.yaml_types.yaml_timeline import YamlTimeline
from libecalc.presentation.yaml.yaml_types.yaml_variable import YamlSingleVariable, YamlVariables
from libecalc.testing.energy_builders import (
    YamlCombustionEngineModelChangeBuilder,
    YamlEnergyNetworkBuilder,
    YamlGeneratorModelChangeBuilder,
)
from libecalc.testing.process_builders import (
    YamlDefinitionsBuilder,
    YamlTimelineBuilder,
    YamlTimelineEventBuilder,
    YamlTimelinePhaseBuilder,
)
from libecalc.testing.yaml_builder import YamlAssetBuilder, YamlTimeSeriesBuilder

from .blocks import _LISTS, Contribution, compose
from .electrical_power_supply import MAIN_BUS, WIND_POWER_VARIABLE, electrical_power_supply
from .gas_export import GAS_EXPORT_RATE, ExportPhases, gas_export
from .gas_turbine_curves import UPGRADED_TURBINE_PERFORMANCE_CURVE, gas_turbine_curves
from .other_consumers import FIREWATER_CONDITION_VARIABLE, FLARE_RATE_VARIABLE, electrical_consumers, fuel_consumers
from .sampled_compressors import SAMPLED_COMPRESSOR_RATE, sampled_compressors
from .sources import diesel_source, fuel_gas_source
from .water_injection import PumpLine, pump_model, water_injection

RESOURCE_DIRECTORY = Path(__file__).parent / "data"

START = "2020-01-01"
END = "2052-01-01"

NEW_WELLS_TIE_IN_EVENT = "new_wells_tie_in"
GENSET_A_UPGRADE_EVENT = "genset_a_upgrade"
EXPORT_TURBINE_UPGRADE_EVENT = "export_turbine_upgrade"
PUMP_REBUNDLE_EVENT = "injection_pump_rebundle"
HIGH_GAS_RATE_PHASE = "high_gas_rate"
LOW_GAS_RATE_PHASE = "low_gas_rate"
HIGH_GAS_RATE_LIMIT = 3000000

FUEL_GAS = "fuel_gas"
DIESEL = "diesel"

UPGRADED_PUMP_MODEL = "upgraded_injection_pump_model"
PUMP_NAMES = ["injection_pump_1", "injection_pump_2"]
PUMP_ALIASES = ["Injection pump 1", None]
PUMP_PIPELINE_NAMES = ["injection_line_1", "injection_line_2"]


def _time_series() -> list[YamlTimeSeriesCollection]:
    return [
        YamlTimeSeriesBuilder().with_name("SIM").with_type("DEFAULT").with_file("base_profile.csv").validate(),
    ]


_VARIABLE = re.compile(r"\$var\.([A-Za-z_]\w*)")


def _variables_in(text: str) -> set[str]:
    return set(_VARIABLE.findall(text))


def _referenced_variables(model: Contribution) -> set[str]:
    return _variables_in(
        " ".join(item.model_dump_json(by_alias=True) for section in _LISTS for item in getattr(model, section))
    )


def _variables(required: set[str] | None = None) -> YamlVariables:
    expressions = {
        "gas_production_rate": "SIM;GAS_PROD",
        "export_availability": "0.95",
        GAS_EXPORT_RATE: "$var.gas_production_rate {*} $var.export_availability",
        FLARE_RATE_VARIABLE: "$var.gas_production_rate {-} $var.gas_export_rate",
        "water_injection_rate": "SIM;WATER_INJ",
        WIND_POWER_VARIABLE: "SIM;WIND_POWER",
        FIREWATER_CONDITION_VARIABLE: "SIM;GAS_PROD > 0",
        SAMPLED_COMPRESSOR_RATE: "1200000",
    }
    needed = set(expressions if required is None else required)
    pending = list(needed)
    while pending:
        for name in _variables_in(expressions[pending.pop()]):
            if name not in needed:
                needed.add(name)
                pending.append(name)
    return {
        name: YamlSingleVariable(value=Expression.validator(expression))
        for name, expression in expressions.items()
        if name in needed
    }


def _timeline():
    return (
        YamlTimelineBuilder()
        .with_event(
            NEW_WELLS_TIE_IN_EVENT,
            YamlTimelineEventBuilder()
            .with_title("Tie-in of new wells")
            .with_type(TimelineEventType.TIE_IN)
            .with_from_when("2025-01-01")
            .with_description(
                "New production wells are tied in to the platform. The compressors of export_train_1 get new "
                "compressor models."
            )
            .validate(),
        )
        .with_event(
            PUMP_REBUNDLE_EVENT,
            YamlTimelineEventBuilder()
            .with_title("Pump rebundle")
            .with_type(TimelineEventType.CALIBRATION)
            .with_from_when("2026-01-01")
            .with_description("Pump injection_pump_1 gets a new pump model with a better efficiency.")
            .validate(),
        )
        .with_event(
            EXPORT_TURBINE_UPGRADE_EVENT,
            YamlTimelineEventBuilder()
            .with_title("Turbine upgrade")
            .with_type(TimelineEventType.ENERGY_EFFICIENCY_MEASURE)
            .with_from_when("2028-01-01")
            .with_description("Gas turbine export_turbine_1 gets a new turbine model with a better efficiency curve.")
            .validate(),
        )
        .with_event(
            GENSET_A_UPGRADE_EVENT,
            YamlTimelineEventBuilder()
            .with_title("Generator upgrade")
            .with_type(TimelineEventType.ENERGY_EFFICIENCY_MEASURE)
            .with_from_when("2030-01-01")
            .with_description("Generator set genset_a gets a new generator model.")
            .validate(),
        )
        .with_phase(
            HIGH_GAS_RATE_PHASE,
            YamlTimelinePhaseBuilder()
            .with_title("High gas rate")
            .with_type(TimelinePhaseType.PRODUCTION)
            .with_when(f"SIM;GAS_PROD >= {HIGH_GAS_RATE_LIMIT}")
            .with_description("Gas production is high enough to need all export trains.")
            .validate(),
        )
        .with_phase(
            LOW_GAS_RATE_PHASE,
            YamlTimelinePhaseBuilder()
            .with_title("Low gas rate")
            .with_type(TimelinePhaseType.PRODUCTION)
            .with_when(f"SIM;GAS_PROD < {HIGH_GAS_RATE_LIMIT}")
            .with_description("Gas production is low, and export_train_4 is shut down.")
            .validate(),
        )
        .validate()
    )


def _pump_pipeline_changes() -> list[YamlPumpPipelineChange]:
    return [
        YamlPumpPipelineChange(
            type=PumpPipelineEventAction.CHANGE,
            change_type=PumpPipelineEventChangeType.REBUNDLE,
            change_target=PUMP_NAMES[0],
            change_to=UPGRADED_PUMP_MODEL,
            ref=PUMP_REBUNDLE_EVENT,
        )
    ]


def _genset_a_changes() -> list[YamlGeneratorModelChange]:
    return [YamlGeneratorModelChangeBuilder().with_test_data().with_ref(GENSET_A_UPGRADE_EVENT).validate()]


def _export_turbine_changes() -> list[YamlCombustionEngineModelChange]:
    return [
        YamlCombustionEngineModelChangeBuilder()
        .with_change_to(UPGRADED_TURBINE_PERFORMANCE_CURVE)
        .with_change_type(YamlEnergyUnitChangeType.REBUNDLE)
        .with_ref(EXPORT_TURBINE_UPGRADE_EVENT)
        .validate()
    ]


def _water_injection(upgrades: bool = True) -> Contribution:
    return water_injection(
        lines=[
            PumpLine(
                pump=PUMP_NAMES[0],
                pipeline=PUMP_PIPELINE_NAMES[0],
                outlet_pressure=200,
                alias=PUMP_ALIASES[0],
                changes=_pump_pipeline_changes() if upgrades else [],
            ),
            PumpLine(
                pump=PUMP_NAMES[1],
                pipeline=PUMP_PIPELINE_NAMES[1],
                outlet_pressure=190,
                alias=PUMP_ALIASES[1],
                pressure_drop=4,
            ),
        ],
        rate_fractions=[
            {PUMP_PIPELINE_NAMES[0]: 1.0, PUMP_PIPELINE_NAMES[1]: 0.0},
            {PUMP_PIPELINE_NAMES[0]: 0.5, PUMP_PIPELINE_NAMES[1]: 0.5},
        ],
        power_input=MAIN_BUS,
        extra_pump_models={UPGRADED_PUMP_MODEL: pump_model(efficiency_gain=4.0)} if upgrades else None,
    )


def _gas_export() -> Contribution:
    return gas_export(
        fuel=FUEL_GAS,
        turbine_changes=_export_turbine_changes(),
        compressor_rebundle_event=NEW_WELLS_TIE_IN_EVENT,
        phases=ExportPhases(all_trains=HIGH_GAS_RATE_PHASE, last_train_shut_down=LOW_GAS_RATE_PHASE),
    )


def _electrical_power_supply() -> Contribution:
    return electrical_power_supply(fuel_gas=FUEL_GAS, diesel=DIESEL, genset_a_changes=_genset_a_changes())


def _definitions(model: Contribution):
    builder = YamlDefinitionsBuilder()
    for name, fluid in model.fluids.items():
        builder = builder.with_fluid(name, fluid)
    for name, compressor_model in model.compressor_models.items():
        builder = builder.with_compressor_model(name, compressor_model)
    for name, curve in model.performance_curves.items():
        builder = builder.with_performance_curve(name, curve)
    for name, pump_model_definition in model.pump_models.items():
        builder = builder.with_pump_model(name, pump_model_definition)
    return builder.validate()


def reference_blocks() -> list[Contribution]:
    return [
        fuel_gas_source(FUEL_GAS, lower_heating_value=38.0),
        diesel_source(DIESEL, lower_heating_value=35.7),
        _gas_export(),
        gas_turbine_curves(upgraded=True),
        _electrical_power_supply(),
        electrical_consumers(),
        _water_injection(),
        sampled_compressors(FUEL_GAS),
        fuel_consumers(FUEL_GAS, DIESEL),
    ]


def assemble_model(blocks: list[Contribution], timeline: YamlTimeline | None = None) -> YamlNextgenAsset:
    model = compose(blocks)
    variables = _variables(_referenced_variables(model))

    energy_network = YamlEnergyNetworkBuilder().with_sources(model.sources).with_units(model.units).validate()
    builder = (
        YamlAssetBuilder().with_start(START).with_end(END).with_time_series(_time_series()).with_variables(variables)
    )
    if timeline is not None:
        builder = builder.with_timeline(timeline)
    return (
        builder.with_shafts(model.shafts)
        .with_compressors(model.compressors)
        .with_definitions(_definitions(model))
        .with_process_pipelines(model.process_pipelines)
        .with_process_simulations(model.process_simulations)
        .with_pumps(model.pumps)
        .with_pump_pipelines(model.pump_pipelines)
        .with_pump_simulations(model.pump_simulations)
        .with_energy_network(energy_network)
        .validate()
    )


def build_reference_model() -> YamlNextgenAsset:
    return assemble_model(reference_blocks(), _timeline())
