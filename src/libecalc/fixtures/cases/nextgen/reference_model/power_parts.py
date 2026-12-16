from typing import Any

from libecalc.presentation.yaml.yaml_types.energy.yaml_energy_network import (
    YamlDispatchStrategy,
    YamlGeneratorModelChange,
    YamlJunctionInput,
)
from libecalc.presentation.yaml.yaml_types.energy.yaml_generator_set_definition import (
    YamlGeneratorSetEngineDefinition,
)
from libecalc.testing.energy_builders import (
    YamlElectricalBusBuilder,
    YamlElectricalCableBuilder,
    YamlElectricalSourceBuilder,
    YamlEnergyGeneratorSetBuilder,
)

from .blocks import Contribution


def electrical_source(name: str, capacity: float | str) -> Contribution:
    """An electrical source, with a number or an expression for its capacity."""
    source = YamlElectricalSourceBuilder().with_name(name).with_capacity(capacity).validate()
    return Contribution(sources=[source])


def electrical_cable(name: str, source: str, capacity: float, efficiency: float) -> Contribution:
    """An optional cable from a source, to model transmission losses with a capacity and an efficiency."""
    unit = (
        YamlElectricalCableBuilder()
        .with_name(name)
        .with_input(source)
        .with_capacity(capacity)
        .with_efficiency(efficiency)
        .validate()
    )
    return Contribution(units=[unit])


def generator_set(
    name: str,
    fuel: str,
    model: str | YamlGeneratorSetEngineDefinition,
    curves: dict[str, Any] | None = None,
    changes: list[YamlGeneratorModelChange] | None = None,
) -> Contribution:
    """A generator set, with the curves it refers to if it brings them along."""
    changes = changes or []
    builder = YamlEnergyGeneratorSetBuilder().with_name(name).with_input(fuel).with_model(model)
    if changes:
        builder = builder.with_changes(changes)
    return Contribution(units=[builder.validate()], performance_curves=curves or {})


def electrical_bus(name: str, inputs: list[str | YamlJunctionInput]) -> Contribution:
    """A bus with priority dispatch. The order of the inputs is the priority, and an input without capacity
    must be last."""
    unit = (
        YamlElectricalBusBuilder()
        .with_name(name)
        .with_input(inputs)
        .with_dispatch_strategy(YamlDispatchStrategy.PRIORITY)
        .validate()
    )
    return Contribution(units=[unit])
