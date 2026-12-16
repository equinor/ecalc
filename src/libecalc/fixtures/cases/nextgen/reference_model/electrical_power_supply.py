from libecalc.presentation.yaml.yaml_types.energy.yaml_energy_network import (
    YamlGeneratorModelChange,
    YamlJunctionInput,
)
from libecalc.testing.energy_builders import (
    YamlGeneratorDefinitionBuilder,
    YamlGeneratorSetEngineDefinitionBuilder,
    YamlTurbineCurveBuilder,
    YamlTurbineDefinitionBuilder,
)

from .blocks import Contribution, compose
from .power_parts import electrical_bus, electrical_cable, electrical_source, generator_set

MAIN_BUS = "main_bus"
GENERATOR_PERFORMANCE_CURVE = "generator_performance_curve"
GAS_TURBINE_ENGINE_CURVE = "genset_b_engine_curve"
DIESEL_ENGINE_CURVE = "essential_generator_engine_curve"
WIND_POWER_VARIABLE = "wind_power_capacity"


def power_to_fuel_generator_set(fuel: str, changes: list[YamlGeneratorModelChange] | None = None) -> Contribution:
    return generator_set(
        "genset_a",
        fuel,
        GENERATOR_PERFORMANCE_CURVE,
        curves={GENERATOR_PERFORMANCE_CURVE: YamlGeneratorDefinitionBuilder().with_test_data().validate()},
        changes=changes,
    )


def gas_turbine_generator_set(fuel: str) -> Contribution:
    return generator_set(
        "genset_b",
        fuel,
        YamlGeneratorSetEngineDefinitionBuilder()
        .with_engine(GAS_TURBINE_ENGINE_CURVE)
        .with_generator_efficiency(0.97)
        .validate(),
        curves={GAS_TURBINE_ENGINE_CURVE: YamlTurbineDefinitionBuilder().with_test_data().validate()},
    )


def diesel_generator_set(diesel: str) -> Contribution:
    return generator_set(
        "essential_generator",
        diesel,
        YamlGeneratorSetEngineDefinitionBuilder()
        .with_type("DIESEL_ENGINE_DRIVEN")
        .with_engine(DIESEL_ENGINE_CURVE)
        .with_generator_efficiency(0.97)
        .validate(),
        curves={
            DIESEL_ENGINE_CURVE: YamlTurbineDefinitionBuilder()
            .with_curve(
                YamlTurbineCurveBuilder().with_load([1.0, 3.0, 5.0]).with_efficiency([0.30, 0.36, 0.39]).validate()
            )
            .validate()
        },
    )


def main_bus_inputs() -> list[str | YamlJunctionInput]:
    return [
        YamlJunctionInput(name="wind_cable", capacity=8),
        YamlJunctionInput(name="shore_cable", capacity=10),
        YamlJunctionInput(name="genset_a", capacity=15, minimum_load=5),
        YamlJunctionInput(name="genset_b", capacity=10),
        "essential_generator",
    ]


def electrical_power_supply(
    fuel_gas: str,
    diesel: str,
    bus: str = MAIN_BUS,
    wind_capacity_variable: str = WIND_POWER_VARIABLE,
    genset_a_changes: list[YamlGeneratorModelChange] | None = None,
) -> Contribution:
    """Wind, shore power and three generator sets, one for each way of defining a generator set, on one bus."""
    return compose(
        [
            electrical_source("offshore_wind", f"$var.{wind_capacity_variable}"),
            electrical_cable("wind_cable", "offshore_wind", 8, 0.97),
            electrical_source("shore_power", 12),
            electrical_cable("shore_cable", "shore_power", 10, 0.98),
            power_to_fuel_generator_set(fuel_gas, genset_a_changes),
            gas_turbine_generator_set(fuel_gas),
            diesel_generator_set(diesel),
            electrical_bus(bus, main_bus_inputs()),
        ]
    )
