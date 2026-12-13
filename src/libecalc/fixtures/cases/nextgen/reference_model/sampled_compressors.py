from libecalc.presentation.yaml.yaml_types.yaml_compressor import YamlCompressor
from libecalc.testing.energy_builders import YamlCompressorSampledBuilder

from .blocks import Contribution, compose
from .electrical_power_supply import MAIN_BUS
from .equipment import electrical_motor, gas_turbine

SAMPLED_COMPRESSOR_RATE = "sampled_compressor_rate"


def sampled_compressor(
    name: str,
    driver: str,
    file: str,
    rate_variable: str,
    suction_pressure: float | None = None,
    discharge_pressure: float | None = None,
) -> Contribution:
    """A compressor modelled from sampled data in a CSV file, taking its power from the `driver` unit.

    A CSV file with pressure columns needs the suction and discharge pressure, and a file with rate only does not.
    """
    builder = (
        YamlCompressorSampledBuilder()
        .with_input(driver)
        .with_compressor(name)
        .with_file(file)
        .with_rate(f"$var.{rate_variable}")
    )
    if suction_pressure is not None:
        builder = builder.with_suction_pressure(suction_pressure)
    if discharge_pressure is not None:
        builder = builder.with_discharge_pressure(discharge_pressure)
    return Contribution(units=[builder.validate()], compressors=[YamlCompressor(name=name)])


def sampled_compressors(fuel: str, bus: str = MAIN_BUS, rate_variable: str = SAMPLED_COMPRESSOR_RATE) -> Contribution:
    """Two sampled compressors from CSV files, one driven by an electrical motor and one by a gas turbine."""
    return compose(
        [
            electrical_motor("el_compressor_motor", bus),
            sampled_compressor(
                "sampled_el_compressor",
                "el_compressor_motor",
                "sampled_el_compressor.csv",
                rate_variable,
                suction_pressure=20,
                discharge_pressure=120,
            ),
            gas_turbine("mech_compressor_turbine", fuel),
            sampled_compressor(
                "sampled_mech_compressor", "mech_compressor_turbine", "sampled_mech_compressor.csv", rate_variable
            ),
        ]
    )
