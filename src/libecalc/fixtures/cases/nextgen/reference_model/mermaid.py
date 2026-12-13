import re

from libecalc.presentation.yaml.yaml_types.components.yaml_asset import YamlNextgenAsset
from libecalc.presentation.yaml.yaml_types.energy.yaml_energy_network import (
    YamlComponent,
    YamlCompressorSampled,
    YamlDriveTrain,
    YamlEnergySource,
    get_input_names,
)
from libecalc.presentation.yaml.yaml_types.process.yaml_process_pipeline import (
    YamlCompressorProcessUnitInstance,
    YamlProcessPipeline,
)
from libecalc.presentation.yaml.yaml_types.pump.yaml_pump_pipeline import YamlPumpPipeline
from libecalc.presentation.yaml.yaml_types.yaml_shaft import YamlShaft

_UNSAFE_IDENTIFIER_CHARACTERS = re.compile(r"\W")
_SHAFT_PREFIX = "shaft_"
_DRIVE_TRAIN_PREFIX = "drive_train_"
_COMPRESSOR_PREFIX = "compressor_"
_PIPELINE_PREFIX = "pipeline_"
_PUMP_PREFIX = "pump_unit_"
_PUMP_PIPELINE_PREFIX = "pump_pipeline_"
_PROCESS_CLASS = "process"
_PROCESS_CLASS_DEFINITION = f"classDef {_PROCESS_CLASS} fill:#fde8c8,stroke:#d98a00,color:#000"
_EXTERNAL_CLASS = "external"
_EXTERNAL_CLASS_DEFINITION = f"classDef {_EXTERNAL_CLASS} fill:#fff,stroke:#888,stroke-dasharray:4 3,color:#555"


def _node_identifier(name: str, prefix: str = "") -> str:
    return prefix + _UNSAFE_IDENTIFIER_CHARACTERS.sub("_", name)


def _label(*lines: str) -> str:
    return "<br/>".join(line.replace('"', "'") for line in lines)


def _unit_identifier(unit: YamlComponent) -> str:
    match unit:
        case YamlDriveTrain():
            return _node_identifier(unit.shaft, _DRIVE_TRAIN_PREFIX)
        case YamlCompressorSampled():
            return _node_identifier(unit.compressor)
        case _:
            return _node_identifier(unit.name)


def _unit_label(unit: YamlComponent) -> str:
    match unit:
        case YamlDriveTrain():
            return _label(unit.type)
        case YamlCompressorSampled():
            return _label(unit.compressor, unit.type)
        case _:
            return _label(unit.name, unit.type)


def energy_network_to_mermaid(model: YamlNextgenAsset) -> str:
    network = model.energy_network
    if network is None:
        return ""

    return network_to_mermaid(
        sources=network.sources,
        units=network.units,
        shafts=model.shafts,
        process_pipelines=model.process_pipelines,
        pump_pipelines=model.pump_pipelines,
    )


def network_to_mermaid(
    sources: list[YamlEnergySource],
    units: list[YamlComponent],
    shafts: list[YamlShaft] | None = None,
    process_pipelines: list[YamlProcessPipeline] | None = None,
    pump_pipelines: list[YamlPumpPipeline] | None = None,
) -> str:
    shafts = shafts or []
    process_pipelines = process_pipelines or []
    pump_pipelines = pump_pipelines or []
    lines = ["graph TD"]

    for source in sources:
        lines.append(f'    {_node_identifier(source.name)}(["{_label(source.name, source.type)}"])')

    for unit in units:
        lines.append(f'    {_unit_identifier(unit)}["{_unit_label(unit)}"]')

    drive_trains = [unit for unit in units if isinstance(unit, YamlDriveTrain)]
    shaft_names = list(dict.fromkeys(drive_train.shaft for drive_train in drive_trains))
    shaft_compressors = {shaft.name: shaft.compressors or [] for shaft in shafts}
    shaft_pumps = {shaft.name: shaft.pumps for shaft in shafts}
    for shaft_name in shaft_names:
        lines.append(f'    {_node_identifier(shaft_name, _SHAFT_PREFIX)}[/"{_label(shaft_name, "SHAFT")}"/]')

    pipeline_compressors = {
        pipeline.name: [
            unit.compressor for unit in pipeline.process_units if isinstance(unit, YamlCompressorProcessUnitInstance)
        ]
        for pipeline in process_pipelines
    }
    process_compressors = list(
        dict.fromkeys(
            [
                *(compressor for shaft_name in shaft_names for compressor in shaft_compressors.get(shaft_name, [])),
                *(compressor for compressors in pipeline_compressors.values() for compressor in compressors),
            ]
        )
    )
    process_nodes = []
    for compressor in process_compressors:
        identifier = _node_identifier(compressor, _COMPRESSOR_PREFIX)
        process_nodes.append(identifier)
        lines.append(f'    {identifier}[["{_label(compressor, "COMPRESSOR")}"]]')
    for pipeline_name in pipeline_compressors:
        identifier = _node_identifier(pipeline_name, _PIPELINE_PREFIX)
        process_nodes.append(identifier)
        lines.append(f'    {identifier}[["{_label(pipeline_name, "PROCESS_PIPELINE")}"]]')

    pipeline_pumps = {pump_pipeline.name: pump_pipeline.pumps for pump_pipeline in pump_pipelines}
    process_pumps = list(
        dict.fromkeys(
            [
                *(pump for shaft_name in shaft_names for pump in shaft_pumps.get(shaft_name, [])),
                *(pump for pumps in pipeline_pumps.values() for pump in pumps),
            ]
        )
    )
    for pump in process_pumps:
        identifier = _node_identifier(pump, _PUMP_PREFIX)
        process_nodes.append(identifier)
        lines.append(f'    {identifier}[["{_label(pump, "PUMP")}"]]')
    for pump_pipeline_name in pipeline_pumps:
        identifier = _node_identifier(pump_pipeline_name, _PUMP_PIPELINE_PREFIX)
        process_nodes.append(identifier)
        lines.append(f'    {identifier}[["{_label(pump_pipeline_name, "PUMP_PIPELINE")}"]]')

    defined = {_node_identifier(source.name) for source in sources} | {_unit_identifier(unit) for unit in units}
    external = list(
        dict.fromkeys(
            input_name
            for unit in units
            for input_name in get_input_names(unit)
            if _node_identifier(input_name) not in defined
        )
    )
    for name in external:
        lines.append(f'    {_node_identifier(name)}["{_label(name)}"]')

    for unit in units:
        for input_name in get_input_names(unit):
            lines.append(f"    {_node_identifier(input_name)} --> {_unit_identifier(unit)}")

    for drive_train in drive_trains:
        lines.append(f"    {_unit_identifier(drive_train)} --> {_node_identifier(drive_train.shaft, _SHAFT_PREFIX)}")

    for shaft_name in shaft_names:
        for compressor in shaft_compressors.get(shaft_name, []):
            lines.append(
                f"    {_node_identifier(shaft_name, _SHAFT_PREFIX)} --> {_node_identifier(compressor, _COMPRESSOR_PREFIX)}"
            )

    for pipeline_name, compressors in pipeline_compressors.items():
        for compressor in compressors:
            lines.append(
                f"    {_node_identifier(compressor, _COMPRESSOR_PREFIX)} --> {_node_identifier(pipeline_name, _PIPELINE_PREFIX)}"
            )

    for shaft_name in shaft_names:
        for pump in shaft_pumps.get(shaft_name, []):
            lines.append(
                f"    {_node_identifier(shaft_name, _SHAFT_PREFIX)} --> {_node_identifier(pump, _PUMP_PREFIX)}"
            )

    for pump_pipeline_name, pumps in pipeline_pumps.items():
        for pump in pumps:
            lines.append(
                f"    {_node_identifier(pump, _PUMP_PREFIX)} --> "
                f"{_node_identifier(pump_pipeline_name, _PUMP_PIPELINE_PREFIX)}"
            )

    if external:
        lines.append(f"    {_EXTERNAL_CLASS_DEFINITION}")
        lines.append(f"    class {','.join(_node_identifier(name) for name in external)} {_EXTERNAL_CLASS}")

    if process_nodes:
        lines.append(f"    {_PROCESS_CLASS_DEFINITION}")
        lines.append(f"    class {','.join(process_nodes)} {_PROCESS_CLASS}")

    return "\n".join(lines)
