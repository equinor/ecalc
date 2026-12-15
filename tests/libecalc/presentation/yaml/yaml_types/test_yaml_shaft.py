import re

import pytest
from pydantic import ValidationError

from libecalc.presentation.yaml.yaml_types.components.yaml_asset import YamlNextgenAsset
from libecalc.presentation.yaml.yaml_types.energy.yaml_energy_network import YamlEnergyNetwork
from libecalc.presentation.yaml.yaml_types.energy.yaml_turbine_definition import YamlTurbineCurve, YamlTurbineDefinition
from libecalc.presentation.yaml.yaml_types.process.yaml_process_pipeline import (
    YamlProcessPipeline,
)
from libecalc.presentation.yaml.yaml_types.pump.yaml_pump_pipeline import YamlPumpPipeline
from libecalc.presentation.yaml.yaml_types.yaml_compressor import YamlCompressor
from libecalc.presentation.yaml.yaml_types.yaml_pump import YamlPump
from libecalc.presentation.yaml.yaml_types.yaml_shaft import YamlShaft
from libecalc.testing.energy_builders import YamlDriveTrainBuilder, YamlEnergyNetworkBuilder
from libecalc.testing.process_builders import (
    YamlCommonStreamDistributionBuilder,
    YamlDefinitionsBuilder,
    YamlProcessPipelineBuilder,
    YamlProcessSimulationBuilder,
    compressors_in,
)
from libecalc.testing.pump_builders import (
    YamlPumpPipelineBuilder,
)
from libecalc.testing.yaml_builder import YamlAssetBuilder

TURBINE_MODEL = YamlTurbineDefinition(
    type="LOAD_TO_EFFICIENCY", curve=YamlTurbineCurve(load=[10, 20], efficiency=[0.2, 0.3])
)


def _pipeline(name: str, *compressors: str) -> YamlProcessPipeline:
    builder = YamlProcessPipelineBuilder().with_name(name)
    for compressor in compressors:
        builder.with_compressor_item(compressor=compressor)
    return builder.validate()


def _drive_train_network(*shafts: str) -> YamlEnergyNetwork:
    builder = YamlEnergyNetworkBuilder().with_test_data()
    for shaft in shafts:
        builder.with_gas_turbine(f"{shaft}_turbine", "fuel_gas", TURBINE_MODEL)
        builder.with_drive_train(input=f"{shaft}_turbine", shaft=shaft)
    return builder.validate()


def _asset(
    *,
    shafts: list[YamlShaft],
    pipelines: list[YamlProcessPipeline],
    targeted: list[YamlProcessPipeline] | None = None,
    energy_network: YamlEnergyNetwork | None = None,
) -> YamlNextgenAsset:
    simulations = [
        YamlProcessSimulationBuilder()
        .with_name(f"{pipeline.name} simulation")
        .with_pipeline(pipeline)
        .with_stream_distribution(YamlCommonStreamDistributionBuilder().with_test_data(pipeline.name).validate())
        .validate()
        for pipeline in targeted or []
    ]
    builder = (
        YamlAssetBuilder()
        .with_end("2025-01-01")
        .with_shafts(shafts)
        .with_compressors(compressors_in(*pipelines))
        .with_definitions(YamlDefinitionsBuilder().with_test_data().validate())
        .with_process_pipelines(pipelines)
        .with_process_simulations(simulations)
    )
    if energy_network is not None:
        builder.with_energy_network(energy_network)
    return builder.validate()


@pytest.mark.parametrize(
    "shafts, pipelines, message",
    [
        pytest.param(
            [YamlShaft(name="export_shaft", compressors=["lp_compressor"]), YamlShaft(name="export_shaft")],
            [_pipeline("export_pipeline", "lp_compressor")],
            "SHAFTS names must be unique",
            id="duplicate shaft names",
        ),
        pytest.param(
            [YamlShaft(name="export_shaft", compressors=["lp_compressor", "missing_compressor"])],
            [_pipeline("export_pipeline", "lp_compressor")],
            "referenced in shaft 'export_shaft' is not defined",
            id="unknown compressor on shaft",
        ),
        pytest.param(
            [
                YamlShaft(name="shaft_a", compressors=["lp_compressor"]),
                YamlShaft(name="shaft_b", compressors=["lp_compressor"]),
            ],
            [_pipeline("export_pipeline", "lp_compressor")],
            "listed more than once in SHAFTS",
            id="compressor on two shafts",
        ),
        pytest.param(
            [YamlShaft(name="export_shaft", compressors=["lp_compressor"])],
            [_pipeline("export_pipeline", "lp_compressor", "hp_compressor")],
            "'hp_compressor' .* is not on a shaft",
            id="placed compressor on no shaft",
        ),
        pytest.param(
            [YamlShaft(name="common_shaft", compressors=["export_compressor", "injection_compressor"])],
            [
                _pipeline("export_pipeline", "export_compressor"),
                _pipeline("injection_pipeline", "injection_compressor"),
            ],
            "has compressors in multiple process pipelines",
            id="shaft in two pipelines",
        ),
        pytest.param(
            [YamlShaft(name="export_shaft", compressors=["lp_compressor"])],
            [_pipeline("export_pipeline", "lp_compressor", "lp_compressor")],
            "'lp_compressor' is modelled more than once in the process domain",
            id="compressor placed twice",
        ),
    ],
)
def test_rejects_invalid_shaft_membership(shafts, pipelines, message):
    with pytest.raises(ValidationError, match=message):
        _asset(shafts=shafts, pipelines=pipelines)


def test_accepts_pipeline_with_compressors_on_different_shafts():
    # Passes if asset validation does not raise
    _asset(
        shafts=[
            YamlShaft(name="shaft_a", compressors=["lp_compressor"]),
            YamlShaft(name="shaft_b", compressors=["hp_compressor"]),
        ],
        pipelines=[_pipeline("export_pipeline", "lp_compressor", "hp_compressor")],
    )


@pytest.mark.parametrize(
    "shafts, targeted, message",
    [
        pytest.param(
            [YamlShaft(name="export_shaft"), YamlShaft(name="lp_shaft", compressors=["lp_compressor"])],
            True,
            "which has no compressors",
            id="driven shaft without compressors",
        ),
        pytest.param(
            [YamlShaft(name="export_shaft", compressors=["lp_compressor"])],
            False,
            "which no process simulation targets",
            id="compressor in untargeted pipeline",
        ),
    ],
)
def test_rejects_driven_shaft_without_solved_compressors(shafts, targeted, message):
    pipeline = _pipeline("export_pipeline", "lp_compressor")

    with pytest.raises(ValidationError, match=message):
        _asset(
            shafts=shafts,
            pipelines=[pipeline],
            targeted=[pipeline] if targeted else [],
            energy_network=_drive_train_network(*(shaft.name for shaft in shafts)),
        )


def test_rejects_unknown_shaft_reference_from_drive_train():
    with pytest.raises(
        ValidationError,
        match="A drive train references unknown shaft 'missing_shaft'. Available shafts in SHAFTS: export_shaft.",
    ):
        (
            YamlAssetBuilder()
            .with_end("2025-01-01")
            .with_shafts([YamlShaft(name="export_shaft")])
            .with_energy_network(_drive_train_network("missing_shaft"))
            .validate()
        )


def test_rejects_same_shaft_in_multiple_drive_trains(energy_network_builder_factory):
    energy_network = (
        energy_network_builder_factory()
        .with_test_data()
        .with_gas_turbine(name="export_turbine", input="fuel_gas", model=TURBINE_MODEL)
        .with_gas_turbine(name="injection_turbine", input="fuel_gas", model=TURBINE_MODEL)
        .with_drive_train(input="export_turbine", shaft="common_shaft")
        .with_drive_train(input="injection_turbine", shaft="common_shaft")
        .construct()
    )

    with pytest.raises(
        ValidationError,
        match="Shaft 'common_shaft' is referenced by 2 drive trains. A shaft can only be used in one drive train.",
    ):
        (
            YamlAssetBuilder()
            .with_end("2025-01-01")
            .with_shafts([YamlShaft(name="common_shaft")])
            .with_energy_network(energy_network)
            .validate()
        )


def test_one_driver_cannot_drive_several_shafts():
    energy_network = (
        YamlEnergyNetworkBuilder()
        .with_test_data()
        .with_gas_turbine(name="turbine", input="fuel_gas", model=TURBINE_MODEL)
        .with_drive_train(input="turbine", shaft="export_shaft")
        .with_drive_train(input="turbine", shaft="injection_shaft")
        .validate()
    )

    with pytest.raises(ValidationError, match="'turbine' drives several shafts: export_shaft, injection_shaft"):
        (
            YamlAssetBuilder()
            .with_end("2025-01-01")
            .with_shafts([YamlShaft(name="export_shaft"), YamlShaft(name="injection_shaft")])
            .with_energy_network(energy_network)
            .validate()
        )


def test_rejects_mechanical_efficiency_for_compressor_not_on_the_drive_trains_shaft():
    pipeline = _pipeline("export_pipeline", "export_compressor")
    drive_train = (
        YamlDriveTrainBuilder()
        .with_input("turbine")
        .with_shaft("export_shaft")
        .with_mechanical_efficiency("injection_compressor", 0.95)
        .validate()
    )
    energy_network = (
        YamlEnergyNetworkBuilder()
        .with_test_data()
        .with_gas_turbine("turbine", "fuel_gas", TURBINE_MODEL)
        .with_unit(drive_train)
        .validate()
    )

    with pytest.raises(
        ValidationError,
        match="The drive train for shaft 'export_shaft' gives a mechanical efficiency for compressor "
        "'injection_compressor', which is not on that shaft. Compressors on this shaft: export_compressor.",
    ):
        _asset(
            shafts=[YamlShaft(name="export_shaft", compressors=["export_compressor"])],
            pipelines=[pipeline],
            targeted=[pipeline],
            energy_network=energy_network,
        )


def _pump_pipeline(name: str, *pumps: str) -> YamlPumpPipeline:
    builder = YamlPumpPipelineBuilder().with_name(name)
    for pump in pumps:
        builder.with_pump_item(pump)
    return builder.validate()


def _pump_asset(
    *,
    pumps: list[str],
    shafts: list[YamlShaft],
    pump_pipelines: list[YamlPumpPipeline],
    compressors: list[str] | None = None,
    energy_network: YamlEnergyNetwork | None = None,
) -> YamlNextgenAsset:
    builder = (
        YamlAssetBuilder()
        .with_end("2025-01-01")
        .with_pumps([YamlPump(name=pump) for pump in pumps])
        .with_compressors([YamlCompressor(name=compressor) for compressor in compressors or []])
        .with_shafts(shafts)
        .with_pump_pipelines(pump_pipelines)
    )
    if energy_network is not None:
        builder.with_energy_network(energy_network)
    return builder.validate()


@pytest.mark.parametrize(
    "pumps, shafts, pump_pipelines, compressors, message",
    [
        pytest.param(
            ["pump_a"],
            [YamlShaft(name="shaft_a", pumps=["pump_a"]), YamlShaft(name="shaft_b", pumps=["pump_b"])],
            [_pump_pipeline("line_a", "pump_a"), _pump_pipeline("line_b", "pump_b")],
            [],
            "Pump 'pump_b' referenced in pump pipeline 'line_b', shaft 'shaft_b' is not defined.\n"
            "Available pumps in PUMPS: pump_a.",
            id="unknown pump in a pump pipeline and on a shaft",
        ),
        pytest.param(
            ["pump_a"],
            [YamlShaft(name="shaft_a", pumps=["pump_a"]), YamlShaft(name="shaft_b", pumps=["pump_a"])],
            [_pump_pipeline("line_a", "pump_a")],
            [],
            "Pump 'pump_a' is listed more than once in SHAFTS, on shafts: shaft_a, shaft_b.\n"
            "A pump can be listed on one shaft only.",
            id="pump on two shafts",
        ),
        pytest.param(
            ["pump_a"],
            [YamlShaft(name="shaft_a", pumps=["pump_a"])],
            [_pump_pipeline("line_a", "pump_a"), _pump_pipeline("line_b", "pump_a")],
            [],
            "Pump 'pump_a' is placed more than once in PUMP_PIPELINES: pump pipeline 'line_a', pump pipeline "
            "'line_b'.\nA pump can be placed once.",
            id="pump placed in two pump pipelines",
        ),
        pytest.param(
            ["pump_a", "pump_b"],
            [YamlShaft(name="shaft_a", pumps=["pump_a", "pump_b"])],
            [_pump_pipeline("line_a", "pump_a"), _pump_pipeline("line_b", "pump_b")],
            [],
            "Shaft 'shaft_a' has more than one pump: pump_a, pump_b.\nA shaft with a pump holds that pump only.",
            id="two pumps on one shaft",
        ),
        pytest.param(
            ["pump_a"],
            [YamlShaft(name="shaft_a", compressors=["compressor_a"], pumps=["pump_a"])],
            [_pump_pipeline("line_a", "pump_a")],
            ["compressor_a"],
            "Shaft 'shaft_a' has both compressors and pumps.\nA shaft with a pump holds that pump only.",
            id="pump beside a compressor",
        ),
        pytest.param(
            ["pump_a", "pump_b"],
            [YamlShaft(name="shaft_a", pumps=["pump_a"])],
            [_pump_pipeline("line_a", "pump_a", "pump_b")],
            [],
            "Pump 'pump_b' in pump pipeline 'line_a' is not on a shaft.\n"
            "Add each pump placed in a pump pipeline to PUMPS of a shaft in SHAFTS.",
            id="placed pump on no shaft",
        ),
    ],
)
def test_rejects_invalid_pump_shaft_membership(pumps, shafts, pump_pipelines, compressors, message):
    with pytest.raises(ValidationError, match=re.escape(message)):
        _pump_asset(pumps=pumps, shafts=shafts, pump_pipelines=pump_pipelines, compressors=compressors)


@pytest.mark.parametrize(
    "pump_pipelines, message",
    [
        pytest.param(
            [],
            "Pump 'pump_a' on shaft 'shaft_a', driven by a drive train, is not placed in any pump pipeline.",
            id="driven pump in no pump pipeline",
        ),
        pytest.param(
            [_pump_pipeline("line_a", "pump_a")],
            "Pump 'pump_a' on shaft 'shaft_a', driven by a drive train, is placed in pump pipeline 'line_a', which no "
            "pump simulation targets.",
            id="driven pump in untargeted pump pipeline",
        ),
    ],
)
def test_rejects_driven_shaft_without_simulated_pump(pump_pipelines, message):
    with pytest.raises(
        ValidationError,
        match=re.escape(
            f"{message}\nA drive train gets its demand from the simulation of each compressor or pump on its shaft."
        ),
    ):
        _pump_asset(
            pumps=["pump_a"],
            shafts=[YamlShaft(name="shaft_a", pumps=["pump_a"])],
            pump_pipelines=pump_pipelines,
            energy_network=_drive_train_network("shaft_a"),
        )
