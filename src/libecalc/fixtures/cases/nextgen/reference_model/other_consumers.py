from libecalc.testing.energy_builders import (
    YamlDieselConsumerBuilder,
    YamlElectricalConsumerBuilder,
    YamlFuelGasConsumerBuilder,
    YamlTurbineCurveBuilder,
    YamlTurbineDefinitionBuilder,
)

from .blocks import Contribution, compose
from .electrical_power_supply import MAIN_BUS
from .equipment import diesel_engine, mechanical_consumer
from .water_injection import WATER_INJECTION_RATE

FLARE_RATE_VARIABLE = "flare_rate"
FIREWATER_CONDITION_VARIABLE = "gas_export_condition"
RIG_ENGINE_CURVE = "rig_diesel_engine_curve"


def electrical_load(name: str, bus: str, load: float) -> Contribution:
    unit = YamlElectricalConsumerBuilder().with_name(name).with_input(bus).with_load(load).validate()
    return Contribution(units=[unit])


def electrical_load_curve(name: str, bus: str, curve: dict, variable: str) -> Contribution:
    """A load that follows a variable through a curve."""
    unit = (
        YamlElectricalConsumerBuilder()
        .with_name(name)
        .with_input(bus)
        .with_load_curve(curve=curve, variable=f"$var.{variable}")
        .validate()
    )
    return Contribution(units=[unit])


def fuel_rate_curve_consumer(name: str, fuel: str, curve: dict, variable: str) -> Contribution:
    """A consumer where the fuel rate follows a variable through a curve, for example from a file."""
    unit = (
        YamlFuelGasConsumerBuilder()
        .with_name(name)
        .with_input(fuel)
        .with_rate_curve(curve=curve, variable=f"$var.{variable}")
        .validate()
    )
    return Contribution(units=[unit])


def diesel_consumer(name: str, fuel: str, rate: str) -> Contribution:
    """A diesel consumer with a rate expression, for example switched on and off by a condition variable."""
    unit = YamlDieselConsumerBuilder().with_name(name).with_input(fuel).with_rate(rate).validate()
    return Contribution(units=[unit])


def electrical_consumers(bus: str = MAIN_BUS, load_variable: str = WATER_INJECTION_RATE) -> Contribution:
    """A constant load and a load that follows a variable, both on the bus."""
    return compose(
        [
            electrical_load("base_load", bus, 5),
            electrical_load_curve(
                "seawater_lift_pump",
                bus,
                curve={"variable": [0, 15000, 30000], "power": [0.0, 2.2, 4.5]},
                variable=load_variable,
            ),
        ]
    )


def rig_diesel_engine(diesel: str) -> Contribution:
    curve = (
        YamlTurbineDefinitionBuilder()
        .with_curve(YamlTurbineCurveBuilder().with_load([0.5, 1.5, 3.0]).with_efficiency([0.28, 0.34, 0.37]).validate())
        .validate()
    )
    return diesel_engine("rig_diesel_engine", diesel, RIG_ENGINE_CURVE, curves={RIG_ENGINE_CURVE: curve})


def fuel_consumers(
    fuel_gas: str,
    diesel: str,
    flare_variable: str = FLARE_RATE_VARIABLE,
    condition_variable: str = FIREWATER_CONDITION_VARIABLE,
) -> Contribution:
    """A flare with fuel from a rate curve file, a diesel driven drilling rig and a diesel consumer."""
    return compose(
        [
            fuel_rate_curve_consumer("flare", fuel_gas, curve={"file": "flare_rate.csv"}, variable=flare_variable),
            rig_diesel_engine(diesel),
            mechanical_consumer("drilling_equipment", "rig_diesel_engine", 1.5),
            diesel_consumer("firewater_pump", diesel, f"$var.{condition_variable} {{*}} 600"),
        ]
    )
