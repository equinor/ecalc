from dataclasses import dataclass

from libecalc.common.utils.rates import RateType
from libecalc.presentation.yaml.yaml_types.components.yaml_expression_type import YamlExpressionType
from libecalc.presentation.yaml.yaml_types.energy.yaml_energy_network import YamlCombustionEngineModelChange
from libecalc.presentation.yaml.yaml_types.process.yaml_process_pipeline import (
    PipelineEventAction,
    PipelineEventChangeType,
    YamlPipelineChange,
)
from libecalc.presentation.yaml.yaml_types.process.yaml_process_simulation import (
    YamlProcessConstraint,
    YamlProcessScenario,
)
from libecalc.presentation.yaml.yaml_types.process.yaml_stream_distribution import (
    YamlCommonStreamDistribution,
    YamlCommonStreamSetting,
)
from libecalc.presentation.yaml.yaml_types.streams.yaml_inlet_stream import YamlInletStream, YamlStreamRateUnit
from libecalc.process.process_solver.anti_surge.anti_surge_strategy import AntiSurgeType
from libecalc.testing.process_builders import (
    YamlCommonStreamDistributionBuilder,
    YamlInletStreamBuilder,
    YamlInletStreamRateBuilder,
    YamlPredefinedFluidDefinitionBuilder,
    YamlProcessScenarioBuilder,
    YamlProcessSimulationBuilder,
)

from .blocks import Contribution, compose
from .compressor_trains import SIDESTREAM_PRESSURE, compressor_chart_model, compressor_name, compressor_train
from .electrical_power_supply import MAIN_BUS
from .equipment import electrical_motor, gas_turbine

GAS_EXPORT_RATE = "gas_export_rate"

FLUID_NAME = "export_gas_fluid"
STAGE1_MODEL = "export_stage1_model"
STAGE2_MODEL = "export_stage2_model"
UPGRADED_STAGE1_MODEL = "export_stage1_model_upgraded"
UPGRADED_STAGE2_MODEL = "export_stage2_model_upgraded"
STAGE1_CHART_FILE = "compressor_chart_stage1.csv"
STAGE2_CHART_FILE = "compressor_chart_stage2.csv"
UPGRADED_STAGE1_CHART_FILE = "compressor_chart_stage1_upgraded.csv"
UPGRADED_STAGE2_CHART_FILE = "compressor_chart_stage2_upgraded.csv"

TRAINS = ["export_train_1", "export_train_2", "export_train_3", "export_train_4"]
STAGE_MODELS = [STAGE1_MODEL, STAGE2_MODEL]
UPGRADED_STAGE_MODELS = [UPGRADED_STAGE1_MODEL, UPGRADED_STAGE2_MODEL]
EXPORT_PRESSURE = 200.0


@dataclass(frozen=True)
class ExportPhases:
    all_trains: str
    last_train_shut_down: str


def export_definitions(with_upgraded_models: bool = False) -> Contribution:
    """The fluid of the export gas and the compressor models for each compressor stage."""
    models = {
        STAGE1_MODEL: compressor_chart_model(STAGE1_CHART_FILE),
        STAGE2_MODEL: compressor_chart_model(STAGE2_CHART_FILE),
    }
    if with_upgraded_models:
        models |= {
            UPGRADED_STAGE1_MODEL: compressor_chart_model(UPGRADED_STAGE1_CHART_FILE),
            UPGRADED_STAGE2_MODEL: compressor_chart_model(UPGRADED_STAGE2_CHART_FILE),
        }
    return Contribution(
        fluids={FLUID_NAME: YamlPredefinedFluidDefinitionBuilder().with_test_data().validate()},
        compressor_models=models,
    )


def even_rate_fractions(trains: list[str]) -> list[dict[str, YamlExpressionType]]:
    """One setting for each number of running trains: the first trains share the rate evenly, the rest get none."""
    settings: list[dict[str, YamlExpressionType]] = []
    for running in range(1, len(trains) + 1):
        share = round(1 / running, 2)
        fractions = [share] * (running - 1) + [round(1 - share * (running - 1), 2)]
        settings.append(dict(zip(trains, fractions + [0.0] * (len(trains) - running), strict=True)))
    return settings


def _stream_distribution(inlet_stream: YamlInletStream, trains: list[str]) -> YamlCommonStreamDistribution:
    return (
        YamlCommonStreamDistributionBuilder()
        .with_inlet_stream(inlet_stream)
        .with_settings([YamlCommonStreamSetting(rate_fractions=fractions) for fractions in even_rate_fractions(trains)])
        .validate()
    )


def _scenarios(inlet_stream: YamlInletStream, trains: list[str], phases: ExportPhases) -> list[YamlProcessScenario]:
    last_train = trains[-1]
    all_trains = (
        YamlProcessScenarioBuilder()
        .with_name("all_trains")
        .with_active_when([phases.all_trains])
        .with_stream_distribution(_stream_distribution(inlet_stream, trains))
        .validate()
    )
    last_train_shut_down = (
        YamlProcessScenarioBuilder()
        .with_name(f"{last_train}_shut_down")
        .with_active_when([phases.last_train_shut_down])
        .with_inactive([last_train])
        .with_stream_distribution(_stream_distribution(inlet_stream, trains[:-1]))
        .validate()
    )
    return [all_trains, last_train_shut_down]


def export_simulation(
    trains: list[str],
    rate_variable: str,
    sidestream_compressor: str | None = None,
    export_pressure: float = EXPORT_PRESSURE,
    phases: ExportPhases | None = None,
) -> Contribution:
    """A common gas inlet stream shared between the trains. The sidestream compressor sets the sidestream pressure."""
    inlet_stream = (
        YamlInletStreamBuilder()
        .with_name("main_inlet")
        .with_fluid(FLUID_NAME)
        .with_temperature(288.15)
        .with_pressure(20.0)
        .with_rate(
            YamlInletStreamRateBuilder()
            .with_value(f"$var.{rate_variable}")
            .with_unit(YamlStreamRateUnit.SM3_PER_DAY)
            .with_type(RateType.STREAM_DAY)
            .with_condition(1)
            .validate()
        )
        .validate()
    )
    builder = YamlProcessSimulationBuilder().with_name("main_export_simulation")
    for train in trains:
        constraints = []
        if sidestream_compressor is not None and train == trains[0]:
            constraints.append(
                YamlProcessConstraint(
                    process_unit=sidestream_compressor,
                    outlet_pressure=SIDESTREAM_PRESSURE,
                    pressure_control="INDIVIDUAL_ASV_RATE",
                    anti_surge=AntiSurgeType.INDIVIDUAL_ASV,
                )
            )
        constraints.append(
            YamlProcessConstraint(
                outlet_pressure=export_pressure,
                pressure_control="DOWNSTREAM_CHOKE",
                anti_surge=AntiSurgeType.INDIVIDUAL_ASV,
            )
        )
        builder = builder.with_target(train).with_constraint(train, constraints)
    if phases is None:
        builder = builder.with_stream_distribution(_stream_distribution(inlet_stream, trains))
    else:
        builder = builder.with_scenarios(_scenarios(inlet_stream, trains, phases))
    return Contribution(process_simulations=[builder.validate()])


def _rebundle_changes(train: str, event: str) -> list[YamlPipelineChange]:
    return [
        YamlPipelineChange(
            type=PipelineEventAction.CHANGE,
            change_type=PipelineEventChangeType.REBUNDLE,
            change_target=compressor_name(train, number),
            change_to=model,
            ref=event,
        )
        for number, model in enumerate(UPGRADED_STAGE_MODELS, start=1)
    ]


def gas_export(
    fuel: str,
    bus: str = MAIN_BUS,
    rate_variable: str = GAS_EXPORT_RATE,
    turbine_changes: list[YamlCombustionEngineModelChange] | None = None,
    compressor_rebundle_event: str | None = None,
    phases: ExportPhases | None = None,
) -> Contribution:
    """Four export trains in a process simulation: two driven by gas turbines and two by electrical motors.

    Train 1 takes a sidestream after its first compressor. The turbine changes and the compressor rebundle
    refer to timeline events, and the phases to timeline phases, that the rest of the model must define.
    """
    first_train_changes = (
        _rebundle_changes(TRAINS[0], compressor_rebundle_event) if compressor_rebundle_event is not None else None
    )
    return compose(
        [
            export_definitions(with_upgraded_models=compressor_rebundle_event is not None),
            gas_turbine("export_turbine_1", fuel, changes=turbine_changes),
            compressor_train(
                TRAINS[0],
                driver="export_turbine_1",
                shaft="export_shaft_1",
                compressor_models=STAGE_MODELS,
                aliases=["Export train 1, stage 1", "Export train 1, stage 2"],
                mechanical_efficiencies=[0.97, 0.95],
                sidestream=True,
                changes=first_train_changes,
            ),
            gas_turbine("export_turbine_2", fuel),
            compressor_train(
                TRAINS[1],
                driver="export_turbine_2",
                shaft="export_shaft_2",
                compressor_models=STAGE_MODELS,
                aliases=["Export train 2, stage 1", "Export train 2, stage 2"],
                mechanical_efficiencies=[0.96, None],
            ),
            electrical_motor("export_motor_1", bus),
            compressor_train(
                TRAINS[2],
                driver="export_motor_1",
                shaft="export_shaft_3",
                compressor_models=STAGE_MODELS,
                aliases=["Export train 3, stage 1", "Export train 3, stage 2"],
            ),
            electrical_motor("export_motor_2", bus),
            compressor_train(
                TRAINS[3],
                driver="export_motor_2",
                shaft="export_shaft_4",
                compressor_models=STAGE_MODELS,
                aliases=["Export train 4, stage 1", "Export train 4, stage 2"],
                mechanical_efficiencies=[0.95, 0.93],
            ),
            export_simulation(
                TRAINS, rate_variable, sidestream_compressor=compressor_name(TRAINS[0], 1), phases=phases
            ),
        ]
    )
