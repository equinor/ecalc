from libecalc.presentation.yaml.yaml_types.components.yaml_asset import YamlNextgenAsset

from .blocks import Contribution
from .electrical_power_supply import electrical_power_supply
from .gas_export import gas_export
from .gas_turbine_curves import gas_turbine_curves
from .model import (
    DIESEL,
    FUEL_GAS,
    _timeline,
    _water_injection,
    assemble_model,
    reference_blocks,
)
from .other_consumers import electrical_consumers, fuel_consumers
from .sampled_compressors import sampled_compressors
from .sources import diesel_source, fuel_gas_source

STEP_COUNT = 6


def _step_blocks(step: int) -> list[Contribution]:
    blocks = [
        fuel_gas_source(FUEL_GAS, lower_heating_value=38.0),
        diesel_source(DIESEL, lower_heating_value=35.7),
        fuel_consumers(FUEL_GAS, DIESEL),
    ]
    if step >= 2:
        blocks += [electrical_power_supply(FUEL_GAS, DIESEL), electrical_consumers()]
    if step >= 3:
        blocks.append(_water_injection(upgrades=False))
    if step >= 4:
        blocks += [gas_turbine_curves(), gas_export(FUEL_GAS)]
    if step >= 5:
        blocks.append(sampled_compressors(FUEL_GAS))
    return blocks


def build_step(step: int) -> YamlNextgenAsset:
    """Step 1 to 5 grow the platform. The last step adds the timeline of upgrades and is the reference model."""
    if step == STEP_COUNT:
        return assemble_model(reference_blocks(), _timeline())
    return assemble_model(_step_blocks(step))
