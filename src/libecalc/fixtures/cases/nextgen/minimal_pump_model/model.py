from pathlib import Path

from libecalc.expression import Expression
from libecalc.fixtures.cases.nextgen.reference_model.blocks import Contribution, compose
from libecalc.fixtures.cases.nextgen.reference_model.water_injection import (
    WATER_INJECTION_RATE,
    PumpLine,
    water_injection,
)
from libecalc.presentation.yaml.yaml_types.components.yaml_asset import YamlNextgenAsset
from libecalc.presentation.yaml.yaml_types.pump.yaml_pump_simulation import YamlPumpCommonStreamSetting
from libecalc.presentation.yaml.yaml_types.yaml_variable import YamlSingleVariable
from libecalc.testing.energy_builders import YamlElectricalSourceBuilder, YamlEnergyNetworkBuilder
from libecalc.testing.process_builders import YamlDefinitionsBuilder
from libecalc.testing.yaml_builder import YamlAssetBuilder, YamlTimeSeriesBuilder

RESOURCE_DIRECTORY = Path(__file__).parent / "data"

START = "2020-01-01"
END = "2025-01-01"

ELECTRICAL_SOURCE = "grid"


def _water_injection() -> Contribution:
    grid = Contribution(
        sources=[YamlElectricalSourceBuilder().with_name(ELECTRICAL_SOURCE).with_capacity(12).validate()]
    )
    pumps = water_injection(
        lines=[PumpLine(pump="injection_pump", pipeline="injection_line", outlet_pressure=200)],
        settings=[YamlPumpCommonStreamSetting(rate_fractions={"injection_line": 1.0})],
        power_input=ELECTRICAL_SOURCE,
    )
    return compose([grid, pumps])


def build_minimal_pump_model() -> YamlNextgenAsset:
    pumps = _water_injection()
    definitions = YamlDefinitionsBuilder()
    for name, model in pumps.pump_models.items():
        definitions = definitions.with_pump_model(name, model)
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
        .with_variables({WATER_INJECTION_RATE: YamlSingleVariable(value=Expression.validator("SIM;WATER_INJ"))})
        .with_shafts(pumps.shafts)
        .with_definitions(definitions.validate())
        .with_pumps(pumps.pumps)
        .with_pump_pipelines(pumps.pump_pipelines)
        .with_pump_simulations(pumps.pump_simulations)
        .with_energy_network(YamlEnergyNetworkBuilder().with_sources(pumps.sources).with_units(pumps.units).validate())
        .validate()
    )
