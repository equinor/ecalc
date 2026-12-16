from libecalc.common.utils.rates import RateType
from libecalc.presentation.yaml.yaml_types.models.yaml_compressor_chart import (
    YamlChartHeadUnits,
    YamlChartUnits,
    YamlEfficiencyUnits,
    YamlRateUnits,
)
from libecalc.presentation.yaml.yaml_types.models.yaml_fluid import YamlEosModel, YamlPredefinedFluidType
from libecalc.presentation.yaml.yaml_types.process.yaml_process_pipeline import YamlPipelineChange
from libecalc.presentation.yaml.yaml_types.streams.yaml_inlet_stream import YamlInletStreamRate, YamlStreamRateUnit
from libecalc.presentation.yaml.yaml_types.yaml_compressor import YamlCompressor
from libecalc.presentation.yaml.yaml_types.yaml_shaft import YamlShaft
from libecalc.testing.energy_builders import YamlFileBuilder
from libecalc.testing.process_builders import (
    YamlCompressorChartBuilder,
    YamlCompressorModelChartBuilder,
    YamlInletStreamBuilder,
    YamlInletStreamRateBuilder,
    YamlLiquidRemoverBuilder,
    YamlMixerBuilder,
    YamlPredefinedFluidDefinitionBuilder,
    YamlPressureDropperBuilder,
    YamlProcessPipelineBuilder,
    YamlSplitterBuilder,
    YamlTemperatureSetterBuilder,
)

from .blocks import Contribution
from .equipment import drive_train

SIDESTREAM_RATE = 5000
SIDESTREAM_PRESSURE = 60.0


def compressor_chart_model(chart_file: str):
    chart = (
        YamlCompressorChartBuilder()
        .with_curves(YamlFileBuilder().with_file(chart_file).validate())
        .with_units(
            YamlChartUnits(
                rate=YamlRateUnits.AM3_PER_HOUR,
                head=YamlChartHeadUnits.METER,
                efficiency=YamlEfficiencyUnits.FRACTION,
            )
        )
        .validate()
    )
    return YamlCompressorModelChartBuilder().with_chart(chart).with_control_margin(0.0).validate()


def compressor_name(train: str, number: int) -> str:
    return f"{train}_compressor{number}"


def _sidestream_rate() -> YamlInletStreamRate:
    return (
        YamlInletStreamRateBuilder()
        .with_value(SIDESTREAM_RATE)
        .with_unit(YamlStreamRateUnit.SM3_PER_DAY)
        .with_type(RateType.STREAM_DAY)
        .validate()
    )


def _splitter():
    return YamlSplitterBuilder().with_offtake_rate(_sidestream_rate()).validate()


def _mixer():
    sidestream = (
        YamlInletStreamBuilder()
        .with_name("SidestreamDefault")
        .with_fluid(
            YamlPredefinedFluidDefinitionBuilder()
            .with_eos_model(YamlEosModel.SRK)
            .with_gas_type(YamlPredefinedFluidType.MEDIUM)
            .validate()
        )
        .with_temperature(303.15)
        .with_pressure(SIDESTREAM_PRESSURE)
        .with_rate(_sidestream_rate())
        .validate()
    )
    return YamlMixerBuilder().with_sidestream(sidestream).validate()


def compressor_train(
    name: str,
    driver: str,
    shaft: str,
    compressor_models: list[str],
    aliases: list[str | None] | None = None,
    mechanical_efficiencies: list[float | None] | None = None,
    sidestream: bool = False,
    changes: list[YamlPipelineChange] | None = None,
) -> Contribution:
    """Compressors in a process pipeline on one shaft, taking their power from the `driver` unit through a drive
    train. With a sidestream, a splitter and a mixer follow the first compressor. One mechanical efficiency per
    compressor, `None` for the default."""
    changes = changes or []
    compressors = [compressor_name(name, number) for number in range(1, len(compressor_models) + 1)]
    efficiencies = {
        compressor: efficiency
        for compressor, efficiency in zip(
            compressors, mechanical_efficiencies or [None] * len(compressors), strict=True
        )
        if efficiency is not None
    }
    pipeline = YamlProcessPipelineBuilder().with_name(name)
    for number, (compressor, model) in enumerate(zip(compressors, compressor_models, strict=True), start=1):
        pipeline = (
            pipeline.with_item(YamlPressureDropperBuilder().with_pressure_drop(0).validate())
            .with_item(YamlTemperatureSetterBuilder().with_temperature(30).validate())
            .with_item(YamlLiquidRemoverBuilder().validate())
            .with_compressor_item(compressor=compressor, model=model)
        )
        if sidestream and number == 1:
            pipeline = pipeline.with_item(_splitter()).with_item(_mixer())
    if changes:
        pipeline = pipeline.with_changes(changes)
    return Contribution(
        units=[drive_train(driver, shaft, efficiencies)],
        shafts=[YamlShaft(name=shaft, compressors=compressors)],
        compressors=[
            YamlCompressor(name=compressor, alias=alias)
            for compressor, alias in zip(compressors, aliases or [None] * len(compressors), strict=True)
        ],
        process_pipelines=[pipeline.validate()],
    )
