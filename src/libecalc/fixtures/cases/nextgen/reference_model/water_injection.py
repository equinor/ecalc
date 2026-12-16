from dataclasses import dataclass, field
from typing import Any

from libecalc.common.utils.rates import RateType
from libecalc.presentation.yaml.yaml_types.components.yaml_expression_type import YamlExpressionType
from libecalc.presentation.yaml.yaml_types.models.yaml_compressor_chart import (
    YamlChartHeadUnits,
    YamlChartUnits,
    YamlEfficiencyUnits,
    YamlRateUnits,
)
from libecalc.presentation.yaml.yaml_types.process.yaml_process_references import InstanceReference
from libecalc.presentation.yaml.yaml_types.pump.yaml_liquid_stream import YamlLiquidStreamRateUnit
from libecalc.presentation.yaml.yaml_types.pump.yaml_pump_pipeline import YamlPumpPipelineChange
from libecalc.presentation.yaml.yaml_types.pump.yaml_pump_simulation import YamlPumpPressureControl
from libecalc.presentation.yaml.yaml_types.yaml_shaft import YamlShaft
from libecalc.testing.energy_builders import YamlDriveTrainBuilder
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

from .blocks import Contribution, compose
from .equipment import electrical_motor

PUMP_MODEL = "injection_pump_model"
WATER_INJECTION_RATE = "water_injection_rate"


@dataclass(frozen=True)
class PumpLine:
    pump: str
    pipeline: str
    outlet_pressure: float
    alias: str | None = None
    pressure_drop: float | None = None
    changes: list[YamlPumpPipelineChange] = field(default_factory=list)


def pump_model(efficiency_gain: float = 0.0):
    curve = (
        YamlPumpCurveBuilder()
        .with_rate([250.0, 500.0, 700.0, 850.0, 980.0])
        .with_head([2370.0, 2300.0, 2200.0, 2080.0, 1950.0])
        .with_efficiency(
            [
                50.0 + efficiency_gain,
                68.0 + efficiency_gain,
                76.0 + efficiency_gain,
                78.0 + efficiency_gain,
                75.0 + efficiency_gain,
            ]
        )
        .validate()
    )
    chart = (
        YamlPumpChartBuilder()
        .with_curves([curve])
        .with_units(
            YamlChartUnits(
                rate=YamlRateUnits.AM3_PER_HOUR,
                head=YamlChartHeadUnits.METER,
                efficiency=YamlEfficiencyUnits.PERCENTAGE,
            )
        )
        .validate()
    )
    return YamlPumpModelBuilder().with_chart(chart).with_minimum_flow_rate(300).validate()


def pump_models(extra_pump_models: dict[str, Any] | None = None) -> Contribution:
    return Contribution(pump_models={PUMP_MODEL: pump_model(), **(extra_pump_models or {})})


def _pump_pipeline(line: PumpLine):
    builder = YamlPumpPipelineBuilder().with_name(line.pipeline)
    if line.pressure_drop is not None:
        builder = builder.with_pressure_dropper_item(line.pressure_drop)
    builder = builder.with_pump_item(line.pump, PUMP_MODEL)
    if line.changes:
        builder = builder.with_changes(line.changes)
    return builder.validate()


def pump_line(line: PumpLine, power_input: str) -> Contribution:
    """A pump in a pump pipeline, driven by an electrical motor taking power from `power_input`."""
    motor = f"{line.pump}_motor"
    shaft = f"{line.pump}_shaft"
    wiring = Contribution(
        units=[YamlDriveTrainBuilder().with_input(motor).with_shaft(shaft).validate()],
        shafts=[YamlShaft(name=shaft, pumps=[line.pump])],
        pumps=[YamlPumpBuilder().with_name(line.pump).with_alias(line.alias).validate()],
        pump_pipelines=[_pump_pipeline(line)],
    )
    return compose([electrical_motor(motor, power_input, capacity=8), wiring])


def pump_simulation(
    lines: list[PumpLine],
    rate_fractions: list[dict[InstanceReference, YamlExpressionType]],
    rate_variable: str = WATER_INJECTION_RATE,
):
    """A common liquid inlet stream shared between the pump lines, with the outlet pressure of each line."""
    inlet_stream = (
        YamlLiquidInletStreamBuilder()
        .with_name("injection_header")
        .with_pressure(10.0)
        .with_density(1022.0)
        .with_rate(
            YamlLiquidStreamRateBuilder()
            .with_value(f"$var.{rate_variable}")
            .with_unit(YamlLiquidStreamRateUnit.M3_PER_DAY)
            .with_type(RateType.STREAM_DAY)
            .validate()
        )
        .validate()
    )
    stream_distribution = (
        YamlPumpCommonStreamDistributionBuilder()
        .with_inlet_stream(inlet_stream)
        .with_rate_fractions(rate_fractions)
        .validate()
    )
    builder = YamlPumpSimulationBuilder().with_name("water_injection_simulation")
    for line in lines:
        builder = builder.with_target(line.pipeline)
    builder = builder.with_stream_distribution(stream_distribution)
    for line in lines:
        builder = builder.with_constraint(
            line.pipeline,
            [
                YamlPumpConstraintBuilder()
                .with_outlet_pressure(line.outlet_pressure)
                .with_pressure_control(YamlPumpPressureControl.DOWNSTREAM_CHOKE)
                .validate()
            ],
        )
    return Contribution(pump_simulations=[builder.validate()])


def water_injection(
    lines: list[PumpLine],
    rate_fractions: list[dict[InstanceReference, YamlExpressionType]],
    power_input: str,
    extra_pump_models: dict[str, Any] | None = None,
    rate_variable: str = WATER_INJECTION_RATE,
) -> Contribution:
    """Pump lines for water injection that share one inlet stream."""
    return compose(
        [
            *(pump_line(line, power_input) for line in lines),
            pump_models(extra_pump_models),
            pump_simulation(lines, rate_fractions, rate_variable),
        ]
    )
