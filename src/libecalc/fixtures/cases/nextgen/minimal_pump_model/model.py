from pathlib import Path

from libecalc.common.utils.rates import RateType
from libecalc.expression import Expression
from libecalc.presentation.yaml.yaml_types.components.yaml_asset import YamlNextgenAsset
from libecalc.presentation.yaml.yaml_types.models.yaml_compressor_chart import (
    YamlEfficiencyUnits,
    YamlHeadUnits,
    YamlRateUnits,
    YamlUnits,
)
from libecalc.presentation.yaml.yaml_types.pump.yaml_liquid_stream import YamlLiquidStreamRateUnit
from libecalc.presentation.yaml.yaml_types.pump.yaml_pump_simulation import YamlPumpPressureControl
from libecalc.presentation.yaml.yaml_types.yaml_shaft import YamlShaft
from libecalc.presentation.yaml.yaml_types.yaml_variable import YamlSingleVariable
from libecalc.testing.energy_builders import (
    YamlDriveTrainBuilder,
    YamlElectricalMotorBuilder,
    YamlElectricalSourceBuilder,
    YamlEnergyNetworkBuilder,
)
from libecalc.testing.process_builders import YamlDefinitionsBuilder
from libecalc.testing.pump_builders import (
    YamlLiquidInletStreamBuilder,
    YamlLiquidStreamRateBuilder,
    YamlPumpBuilder,
    YamlPumpChartBuilder,
    YamlPumpCommonStreamDistributionBuilder,
    YamlPumpConstraintBuilder,
    YamlPumpCurveBuilder,
    YamlPumpModelBuilder,
    YamlPumpPipelineBuilder,
    YamlPumpSimulationBuilder,
)
from libecalc.testing.yaml_builder import YamlAssetBuilder, YamlTimeSeriesBuilder

RESOURCE_DIRECTORY = Path(__file__).parent / "data"

START = "2020-01-01"
END = "2025-01-01"

PUMP_MODEL = "injection_pump_model"
PUMP = "injection_pump"
PUMP_PIPELINE = "injection_line"
SHAFT = "injection_pump_shaft"
MOTOR = "injection_pump_motor"
ELECTRICAL_SOURCE = "grid"


def _pump_model():
    curve = (
        YamlPumpCurveBuilder()
        .with_rate([250.0, 500.0, 700.0, 850.0, 980.0])
        .with_head([2370.0, 2300.0, 2200.0, 2080.0, 1950.0])
        .with_efficiency([50.0, 68.0, 76.0, 78.0, 75.0])
        .validate()
    )
    chart = (
        YamlPumpChartBuilder()
        .with_curves([curve])
        .with_units(
            YamlUnits(
                rate=YamlRateUnits.AM3_PER_HOUR,
                head=YamlHeadUnits.M,
                efficiency=YamlEfficiencyUnits.PERCENTAGE,
            )
        )
        .validate()
    )
    return YamlPumpModelBuilder().with_chart(chart).with_minimum_flow_rate(300).validate()


def _pump_simulation():
    inlet_stream = (
        YamlLiquidInletStreamBuilder()
        .with_name("injection_header")
        .with_pressure(10.0)
        .with_density(1022.0)
        .with_rate(
            YamlLiquidStreamRateBuilder()
            .with_value("$var.water_injection_rate")
            .with_unit(YamlLiquidStreamRateUnit.M3_PER_DAY)
            .with_type(RateType.STREAM_DAY)
            .validate()
        )
        .validate()
    )
    stream_distribution = (
        YamlPumpCommonStreamDistributionBuilder()
        .with_inlet_stream(inlet_stream)
        .with_rate_fractions([{PUMP_PIPELINE: 1.0}])
        .validate()
    )
    return (
        YamlPumpSimulationBuilder()
        .with_name("water_injection_simulation")
        .with_target(PUMP_PIPELINE)
        .with_stream_distribution(stream_distribution)
        .with_constraint(
            PUMP_PIPELINE,
            [
                YamlPumpConstraintBuilder()
                .with_outlet_pressure(200)
                .with_pressure_control(YamlPumpPressureControl.DOWNSTREAM_CHOKE)
                .validate()
            ],
        )
        .validate()
    )


def _energy_network():
    return (
        YamlEnergyNetworkBuilder()
        .with_sources([YamlElectricalSourceBuilder().with_name(ELECTRICAL_SOURCE).with_capacity(12).validate()])
        .with_units(
            [
                YamlElectricalMotorBuilder()
                .with_name(MOTOR)
                .with_input(ELECTRICAL_SOURCE)
                .with_efficiency(0.98)
                .with_capacity(8)
                .validate(),
                YamlDriveTrainBuilder().with_input(MOTOR).with_shaft(SHAFT).validate(),
            ]
        )
        .validate()
    )


def build_minimal_pump_model() -> YamlNextgenAsset:
    return (
        YamlAssetBuilder()
        .with_start(START)
        .with_end(END)
        .with_time_series(
            [
                YamlTimeSeriesBuilder()
                .with_name("SIM")
                .with_type("DEFAULT")
                .with_file("water_injection_profile.csv")
                .validate()
            ]
        )
        .with_variables({"water_injection_rate": YamlSingleVariable(value=Expression.validator("SIM;WATER_INJ"))})
        .with_shafts([YamlShaft(name=SHAFT, pumps=[PUMP])])
        .with_definitions(YamlDefinitionsBuilder().with_pump_model(PUMP_MODEL, _pump_model()).validate())
        .with_pumps([YamlPumpBuilder().with_name(PUMP).validate()])
        .with_pump_pipelines(
            [YamlPumpPipelineBuilder().with_name(PUMP_PIPELINE).with_pump_item(PUMP, PUMP_MODEL).validate()]
        )
        .with_pump_simulations([_pump_simulation()])
        .with_energy_network(_energy_network())
        .validate()
    )
