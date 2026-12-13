from libecalc.testing.energy_builders import YamlDieselSourceBuilder, YamlFuelGasSourceBuilder

from .blocks import Contribution


def fuel_gas_source(name: str, lower_heating_value: float | None = None) -> Contribution:
    builder = YamlFuelGasSourceBuilder().with_name(name)
    if lower_heating_value is not None:
        builder = builder.with_lower_heating_value(lower_heating_value)
    return Contribution(sources=[builder.validate()])


def diesel_source(name: str, lower_heating_value: float) -> Contribution:
    source = YamlDieselSourceBuilder().with_name(name).with_lower_heating_value(lower_heating_value).validate()
    return Contribution(sources=[source])
