from typing import Any

from libecalc.presentation.yaml.yaml_types.energy.yaml_energy_network import YamlCombustionEngineModelChange
from libecalc.testing.energy_builders import (
    YamlDieselEngineBuilder,
    YamlDriveTrainBuilder,
    YamlElectricalMotorBuilder,
    YamlGasTurbineBuilder,
    YamlMechanicalConsumerBuilder,
)

from .blocks import Contribution

TURBINE_PERFORMANCE_CURVE = "turbine_performance_curve"


def gas_turbine(
    name: str,
    fuel: str,
    model: str = TURBINE_PERFORMANCE_CURVE,
    changes: list[YamlCombustionEngineModelChange] | None = None,
) -> Contribution:
    changes = changes or []
    unit = YamlGasTurbineBuilder().with_name(name).with_input(fuel).with_model(model).with_changes(changes).validate()
    return Contribution(units=[unit])


def electrical_motor(name: str, power_input: str, capacity: float = 5) -> Contribution:
    unit = (
        YamlElectricalMotorBuilder()
        .with_name(name)
        .with_input(power_input)
        .with_efficiency(0.98)
        .with_capacity(capacity)
        .validate()
    )
    return Contribution(units=[unit])


def diesel_engine(name: str, fuel: str, model: str, curves: dict[str, Any] | None = None) -> Contribution:
    unit = YamlDieselEngineBuilder().with_name(name).with_input(fuel).with_model(model).validate()
    return Contribution(units=[unit], performance_curves=curves or {})


def mechanical_consumer(name: str, driver: str, load: float) -> Contribution:
    unit = YamlMechanicalConsumerBuilder().with_name(name).with_input(driver).with_load(load).validate()
    return Contribution(units=[unit])


def drive_train(driver: str, shaft: str, mechanical_efficiencies: dict[str, float] | None = None):
    builder = YamlDriveTrainBuilder().with_input(driver).with_shaft(shaft)
    for compressor, efficiency in (mechanical_efficiencies or {}).items():
        builder = builder.with_mechanical_efficiency(compressor, efficiency)
    return builder.validate()
