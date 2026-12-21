from typing import Self

from libecalc.common.utils.rates import RateType
from libecalc.ecalc_model.timeline_event import TimelineEventType
from libecalc.ecalc_model.timeline_phase import TimelinePhaseType
from libecalc.presentation.yaml.yaml_types.components.yaml_asset import YamlDefinitions, YamlPerformanceCurveDefinition
from libecalc.presentation.yaml.yaml_types.components.yaml_expression_type import YamlExpressionType
from libecalc.presentation.yaml.yaml_types.models.yaml_compressor_chart import (
    YamlChartHeadUnits,
    YamlChartUnits,
    YamlCurve,
    YamlEfficiencyUnits,
    YamlRateUnits,
)
from libecalc.presentation.yaml.yaml_types.models.yaml_compressor_stages import YamlControlMarginUnits
from libecalc.presentation.yaml.yaml_types.models.yaml_fluid import (
    YamlEosModel,
    YamlFluidModelType,
    YamlPredefinedFluidType,
)
from libecalc.presentation.yaml.yaml_types.process.yaml_fluid_definitions import (
    YamlCompositionFluidDefinition,
    YamlFluidComposition,
    YamlFluidDefinition,
    YamlPredefinedFluidDefinition,
)
from libecalc.presentation.yaml.yaml_types.process.yaml_process_pipeline import (
    YamlCompressorProcessUnitInstance,
    YamlProcessPipeline,
    YamlProcessUnit,
)
from libecalc.presentation.yaml.yaml_types.process.yaml_process_references import DefinitionReference, InstanceReference
from libecalc.presentation.yaml.yaml_types.process.yaml_process_simulation import (
    YamlProcessConstraint,
    YamlProcessScenario,
    YamlProcessSimulation,
)
from libecalc.presentation.yaml.yaml_types.process.yaml_process_units import (
    YamlCompressorChart,
    YamlCompressorModelChart,
    YamlControlMargin,
    YamlLiquidRemoverDefinition,
    YamlMixerDefinition,
    YamlPressureDropperDefinition,
    YamlSplitterDefinition,
    YamlTemperatureSetterDefinition,
)
from libecalc.presentation.yaml.yaml_types.process.yaml_stream_distribution import (
    YamlCommonStreamDistribution,
    YamlCommonStreamSetting,
    YamlIndividualStreamDistribution,
    YamlOverflow,
)
from libecalc.presentation.yaml.yaml_types.pump.yaml_pump_model import YamlPumpModel
from libecalc.presentation.yaml.yaml_types.streams.yaml_inlet_stream import (
    YamlInletStream,
    YamlInletStreamRate,
    YamlStreamRateUnit,
)
from libecalc.presentation.yaml.yaml_types.yaml_compressor import CompressorReference, YamlCompressor
from libecalc.presentation.yaml.yaml_types.yaml_data_or_file import YamlFile
from libecalc.presentation.yaml.yaml_types.yaml_shaft import YamlShaft
from libecalc.presentation.yaml.yaml_types.yaml_timeline import (
    TimelineEventReference,
    TimelinePhaseReference,
    YamlTimeline,
    YamlTimelineEvent,
    YamlTimelinePhase,
)
from libecalc.process.process_solver.anti_surge.anti_surge_strategy import AntiSurgeType
from libecalc.process.process_solver.pressure_control.pressure_control_strategy import PressureControlType
from libecalc.testing.yaml_builder import Builder

# ---------------------------------------------------------------------------
# Chart builders
# ---------------------------------------------------------------------------


class YamlCurveBuilder(Builder[YamlCurve]):
    def __init__(self):
        self.speed = None
        self.rate = None
        self.head = None
        self.efficiency = None

    def with_speed(self, speed: float) -> Self:
        self.speed = speed
        return self

    def with_rate(self, rate: list[float]) -> Self:
        self.rate = rate
        return self

    def with_head(self, head: list[float]) -> Self:
        self.head = head
        return self

    def with_efficiency(self, efficiency: list[float]) -> Self:
        self.efficiency = efficiency
        return self

    def with_test_data(self) -> Self:
        self.speed = 10000.0
        self.rate = [500.0, 3000.0, 5000.0, 8000.0]
        self.head = [30000.0, 25000.0, 20000.0, 15000.0]
        self.efficiency = [0.68, 0.72, 0.74, 0.70]
        return self


class YamlCompressorChartBuilder(Builder[YamlCompressorChart]):
    def __init__(self):
        self.curves = None
        self.units = None

    def with_curves(self, curves: list[YamlCurve] | YamlFile) -> Self:
        self.curves = curves
        return self

    def with_units(self, units: YamlChartUnits) -> Self:
        self.units = units
        return self

    def with_test_data(self) -> Self:
        self.curves = [YamlCurveBuilder().with_test_data().validate()]
        self.units = YamlChartUnits(
            rate=YamlRateUnits.AM3_PER_HOUR,
            head=YamlChartHeadUnits.METER,
            efficiency=YamlEfficiencyUnits.FRACTION,
        )
        return self


class YamlCompressorModelChartBuilder(Builder[YamlCompressorModelChart]):
    def __init__(self):
        self.type = "COMPRESSOR_CHART"
        self.chart = None
        self.control_margin = None

    def with_chart(self, chart: YamlCompressorChart) -> Self:
        self.chart = chart
        return self

    def with_control_margin(self, value: float, unit: YamlControlMarginUnits = YamlControlMarginUnits.FRACTION) -> Self:
        self.control_margin = YamlControlMargin(unit=unit, value=value)
        return self

    def with_test_data(self) -> Self:
        self.chart = YamlCompressorChartBuilder().with_test_data().validate()
        self.control_margin = YamlControlMargin(unit=YamlControlMarginUnits.FRACTION, value=0.0)
        return self


# ---------------------------------------------------------------------------
# Process unit builders
# ---------------------------------------------------------------------------


class YamlPressureDropperBuilder(Builder[YamlPressureDropperDefinition]):
    def __init__(self):
        self.type = "PRESSURE_DROPPER"
        self.pressure_drop = None

    def with_pressure_drop(self, pressure_drop: YamlExpressionType) -> Self:
        self.pressure_drop = pressure_drop
        return self

    def with_test_data(self) -> Self:
        self.pressure_drop = 1.0
        return self


class YamlTemperatureSetterBuilder(Builder[YamlTemperatureSetterDefinition]):
    def __init__(self):
        self.type = "TEMPERATURE_SETTER"
        self.temperature = None

    def with_temperature(self, temperature: YamlExpressionType) -> Self:
        self.temperature = temperature
        return self

    def with_test_data(self) -> Self:
        self.temperature = 30.0
        return self


class YamlLiquidRemoverBuilder(Builder[YamlLiquidRemoverDefinition]):
    def __init__(self):
        self.type = "LIQUID_REMOVER"

    def with_test_data(self) -> Self:
        # LIQUID_REMOVER has no configurable fields beyond `type`,
        # so `with_test_data` is a no-op. Kept for API consistency
        # with the other process unit builders.
        return self


class YamlMixerBuilder(Builder[YamlMixerDefinition]):
    def __init__(self):
        self.type = "MIXER"
        self.sidestream = None

    def with_sidestream(self, sidestream: str | YamlInletStream) -> Self:
        self.sidestream = sidestream
        return self

    def with_test_data(self) -> Self:
        self.sidestream = (
            YamlInletStreamBuilder()
            .with_test_data()
            .with_name("SidestreamDefault")
            .with_rate(YamlInletStreamRateBuilder().with_test_data().with_value(200000).validate())
            .validate()
        )
        return self


class YamlSplitterBuilder(Builder[YamlSplitterDefinition]):
    def __init__(self):
        self.type = "SPLITTER"
        self.offtake_rate = None

    def with_offtake_rate(self, offtake_rate: YamlInletStreamRate) -> Self:
        self.offtake_rate = offtake_rate
        return self

    def with_test_data(self) -> Self:
        self.offtake_rate = YamlInletStreamRateBuilder().with_test_data().with_value(50_000).validate()
        return self


# ---------------------------------------------------------------------------
# Pipeline builder
# ---------------------------------------------------------------------------


DEFAULT_SHAFT_NAME = "default_shaft"


def _compressor_names_in(*pipelines: YamlProcessPipeline) -> list[CompressorReference]:
    return list(dict.fromkeys(compressor for pipeline in pipelines for compressor in pipeline.compressors))


def compressors_in(*pipelines: YamlProcessPipeline) -> list[YamlCompressor]:
    """A COMPRESSORS entry for every compressor placed in the given pipelines."""
    return [YamlCompressor(name=name) for name in _compressor_names_in(*pipelines)]


def shaft_for(*pipelines: YamlProcessPipeline, name: str = DEFAULT_SHAFT_NAME) -> YamlShaft:
    """A SHAFTS entry with every compressor placed in the given pipelines on it."""
    return YamlShaft(name=name, compressors=_compressor_names_in(*pipelines))


class YamlProcessPipelineBuilder(Builder[YamlProcessPipeline]):
    def __init__(self):
        self.type = "SERIAL"
        self.name = None
        self.process_units = []
        self.changes = []
        self.anti_surge = "INDIVIDUAL_ASV"

    def with_name(self, name: str) -> Self:
        self.name = name
        return self

    def with_item(self, unit: YamlProcessUnit) -> Self:
        self.process_units.append(unit)
        return self

    def with_compressor_item(
        self,
        compressor: CompressorReference,
        model: YamlCompressorModelChart | DefinitionReference | None = None,
    ) -> Self:
        """Without a model, the compressor gets the test data compressor model in place."""
        if model is None:
            model = YamlCompressorModelChartBuilder().with_test_data().validate()
        # pyright misreads the preceding required `compressor` field's Field(...) call and then
        # thinks `shaft` (optional, default None) has no default either — false positive.
        self.process_units.append(
            YamlCompressorProcessUnitInstance(  # pyright: ignore[reportCallIssue]
                type="COMPRESSOR", compressor=compressor, model=model
            )
        )
        return self

    def with_changes(self, changes: list) -> Self:
        self.changes = changes
        return self

    def with_anti_surge(self, anti_surge: str) -> Self:
        self.anti_surge = anti_surge
        return self

    def with_test_data(self) -> Self:
        self.name = "DefaultPipeline"

        return (
            self.with_item(YamlPressureDropperBuilder().with_test_data().validate())
            .with_item(YamlTemperatureSetterBuilder().with_test_data().validate())
            .with_item(YamlLiquidRemoverBuilder().with_test_data().validate())
            .with_compressor_item(compressor="default_compressor")
        )


# ---------------------------------------------------------------------------
# Fluid definition builders
# ---------------------------------------------------------------------------


class YamlPredefinedFluidDefinitionBuilder(Builder[YamlPredefinedFluidDefinition]):
    def __init__(self):
        self.type = YamlFluidModelType.PREDEFINED
        self.eos_model = None
        self.gas_type = None

    def with_eos_model(self, eos_model: YamlEosModel) -> Self:
        self.eos_model = eos_model
        return self

    def with_gas_type(self, gas_type: YamlPredefinedFluidType) -> Self:
        self.gas_type = gas_type
        return self

    def with_test_data(self) -> Self:
        self.eos_model = YamlEosModel.SRK
        self.gas_type = YamlPredefinedFluidType.MEDIUM
        return self


class YamlCompositionFluidDefinitionBuilder(Builder[YamlCompositionFluidDefinition]):
    def __init__(self):
        self.type = YamlFluidModelType.COMPOSITION
        self.eos_model = None
        self.composition = None

    def with_eos_model(
        self,
        eos_model: YamlEosModel,
    ) -> Self:
        self.eos_model = eos_model
        return self

    def with_composition(
        self,
        composition: YamlFluidComposition,
    ) -> Self:
        self.composition = composition
        return self

    def with_test_data(self) -> Self:
        self.eos_model = YamlEosModel.SRK
        self.composition = YamlFluidComposition(
            methane=90.0,
            ethane=10.0,
        )
        return self


# ---------------------------------------------------------------------------
# Inlet stream builders
# ---------------------------------------------------------------------------


class YamlInletStreamRateBuilder(Builder[YamlInletStreamRate]):
    def __init__(self):
        self.value = None
        self.unit = None
        self.type = None
        self.condition = None

    def with_value(self, value: YamlExpressionType) -> Self:
        self.value = value
        return self

    def with_unit(self, unit: YamlStreamRateUnit) -> Self:
        self.unit = unit
        return self

    def with_type(self, rate_type: RateType) -> Self:
        self.type = rate_type
        return self

    def with_condition(self, condition: YamlExpressionType) -> Self:
        self.condition = condition
        return self

    def with_test_data(self) -> Self:
        self.value = 1000000.0
        self.unit = YamlStreamRateUnit.SM3_PER_DAY
        self.type = RateType.STREAM_DAY
        return self


class YamlInletStreamBuilder(Builder[YamlInletStream]):
    def __init__(self):
        self.name = None
        self.fluid = None
        self.pressure = None
        self.temperature = None
        self.rate = None

    def with_name(self, name: str) -> Self:
        self.name = name
        return self

    def with_fluid(self, fluid_definition: DefinitionReference | YamlFluidDefinition) -> Self:
        self.fluid = fluid_definition
        return self

    def with_pressure(self, pressure: YamlExpressionType) -> Self:
        self.pressure = pressure
        return self

    def with_temperature(self, temperature: YamlExpressionType) -> Self:
        self.temperature = temperature
        return self

    def with_rate(self, rate: YamlInletStreamRate) -> Self:
        self.rate = rate
        return self

    def with_test_data(self) -> Self:
        self.name = "DefaultInletStream"
        self.fluid = YamlPredefinedFluidDefinitionBuilder().with_test_data().validate()
        self.pressure = 20.0
        self.temperature = 30.0
        self.rate = YamlInletStreamRateBuilder().with_test_data().validate()
        return self


# ---------------------------------------------------------------------------
# Stream distribution builders
# ---------------------------------------------------------------------------


class YamlIndividualStreamDistributionBuilder(Builder[YamlIndividualStreamDistribution]):
    def __init__(self):
        self.method = "INDIVIDUAL_STREAMS"
        self.inlet_streams: dict[InstanceReference, str | YamlInletStream] = {}

    def with_inlet_streams(self, inlet_streams: dict[InstanceReference, str | YamlInletStream]) -> Self:
        self.inlet_streams = inlet_streams
        return self

    def with_test_data(self, target: InstanceReference = "DefaultPipeline") -> Self:
        self.inlet_streams = {target: YamlInletStreamBuilder().with_test_data().validate()}
        return self


class YamlCommonStreamDistributionBuilder(Builder[YamlCommonStreamDistribution]):
    def __init__(self):
        self.method = "COMMON_STREAM"
        self.inlet_stream: str | YamlInletStream | None = None
        self.settings: list[YamlCommonStreamSetting] = []

    def with_inlet_stream(self, inlet_stream: str | YamlInletStream) -> Self:
        self.inlet_stream = inlet_stream
        return self

    def with_settings(self, settings: list[YamlCommonStreamSetting]) -> Self:
        self.settings = settings
        return self

    def with_rate_fractions(
        self,
        rate_fractions: dict[InstanceReference, YamlExpressionType],
        overflow: list[YamlOverflow] | None = None,
        inactive: list[InstanceReference] | None = None,
    ) -> Self:
        self.settings = [YamlCommonStreamSetting(rate_fractions=rate_fractions, inactive=inactive, overflow=overflow)]
        return self

    def with_test_data(self, target: InstanceReference = "DefaultPipeline") -> Self:
        self.inlet_stream = YamlInletStreamBuilder().with_test_data().validate()
        self.settings = [YamlCommonStreamSetting(rate_fractions={target: 1.0}, overflow=None)]
        return self


# ---------------------------------------------------------------------------
# Process simulation builders
# ---------------------------------------------------------------------------


class YamlProcessScenarioBuilder(Builder[YamlProcessScenario]):
    def __init__(self):
        self.name: str | None = None
        self.active_when: list[TimelinePhaseReference] = []
        self.inactive: list[InstanceReference] | None = None
        self.stream_distribution: YamlCommonStreamDistribution | None = None

    def with_name(self, name: str) -> Self:
        self.name = name
        return self

    def with_active_when(self, active_when: list[TimelinePhaseReference]) -> Self:
        self.active_when = active_when
        return self

    def with_inactive(self, inactive: list[InstanceReference] | None) -> Self:
        self.inactive = inactive
        return self

    def with_stream_distribution(self, stream_distribution: YamlCommonStreamDistribution) -> Self:
        self.stream_distribution = stream_distribution
        return self

    def with_test_data(self, target: InstanceReference = "DefaultPipeline") -> Self:
        self.name = "production"
        self.active_when = ["production"]
        self.stream_distribution = YamlCommonStreamDistributionBuilder().with_test_data(target).validate()
        return self


class YamlProcessSimulationBuilder(Builder[YamlProcessSimulation]):
    def __init__(self):
        self.name: str | None = None
        self.targets: list[InstanceReference] = []
        self.stream_distribution = None
        self.scenarios: list[YamlProcessScenario] | None = None
        self.constraints: dict[InstanceReference, list[YamlProcessConstraint]] = {}
        self._pipelines: dict[str, YamlProcessPipeline] = {}

    def with_name(self, name: str) -> Self:
        self.name = name
        return self

    def with_stream_distribution(
        self,
        stream_distribution: YamlCommonStreamDistribution | YamlIndividualStreamDistribution,
    ) -> Self:
        self.stream_distribution = stream_distribution
        return self

    def with_scenarios(self, scenarios: list[YamlProcessScenario]) -> Self:
        self.scenarios = scenarios
        return self

    def with_pipeline(
        self,
        pipeline: YamlProcessPipeline,
        pressure_control: PressureControlType = "DOWNSTREAM_CHOKE",
        anti_surge: AntiSurgeType = AntiSurgeType.INDIVIDUAL_ASV,
        outlet_pressure: YamlExpressionType = 100.0,
    ) -> Self:
        self.targets.append(pipeline.name)
        self._pipelines[pipeline.name] = pipeline
        last_unit = pipeline.process_units[-1]
        self.constraints[pipeline.name] = [
            YamlProcessConstraint(
                process_unit=last_unit.get_instance_reference()
                if isinstance(last_unit, YamlCompressorProcessUnitInstance)
                else None,
                outlet_pressure=outlet_pressure,
                pressure_control=pressure_control,
                anti_surge=anti_surge,
            )
        ]
        return self

    def with_target(self, target: InstanceReference) -> Self:
        self.targets.append(target)
        return self

    def with_constraint(
        self,
        pipeline_name: InstanceReference,
        constraints: list[YamlProcessConstraint],
    ) -> Self:
        self.constraints[pipeline_name] = constraints
        return self

    def with_test_data(self) -> Self:
        self.name = "DefaultProcessSimulation"
        pipeline = YamlProcessPipelineBuilder().with_test_data().with_name("DefaultPipeline").validate()
        self.with_pipeline(pipeline)
        self.stream_distribution = YamlIndividualStreamDistributionBuilder().with_test_data().validate()
        return self

    def get_pipeline_references(self) -> dict[str, YamlProcessPipeline]:
        """Return a dict of pipeline name -> pipeline object for use with DirectReferenceService."""
        return dict(self._pipelines)


# ---------------------------------------------------------------------------
# Event builders
# ---------------------------------------------------------------------------


class YamlTimelineEventBuilder(Builder[YamlTimelineEvent]):
    def __init__(self):
        self.title: str | None = None
        self.type: TimelineEventType | None = None
        self.from_when = None
        self.description: str | None = None

    def with_title(self, title: str | None) -> Self:
        self.title = title
        return self

    def with_type(self, type: TimelineEventType) -> Self:
        self.type = type
        return self

    def with_from_when(self, from_when) -> Self:
        self.from_when = from_when
        return self

    def with_description(self, description: str | None) -> Self:
        self.description = description
        return self

    def with_test_data(self) -> Self:
        self.title = "Tie-in of new wells"
        self.type = TimelineEventType.TIE_IN
        self.from_when = "2025-01-01"
        self.description = "New production wells are tied in to the platform."
        return self


class YamlTimelinePhaseBuilder(Builder[YamlTimelinePhase]):
    def __init__(self):
        self.title: str | None = None
        self.type: TimelinePhaseType | None = None
        self.when = None
        self.description: str | None = None

    def with_title(self, title: str | None) -> Self:
        self.title = title
        return self

    def with_type(self, type: TimelinePhaseType) -> Self:
        self.type = type
        return self

    def with_when(self, when) -> Self:
        self.when = when
        return self

    def with_description(self, description: str | None) -> Self:
        self.description = description
        return self

    def with_test_data(self) -> Self:
        self.title = "Production"
        self.type = TimelinePhaseType.PRODUCTION
        self.when = "SIM;GAS_PROD > 0"
        self.description = "Gas is produced."
        return self


class YamlTimelineBuilder(Builder[YamlTimeline]):
    def __init__(self):
        self.events: dict[TimelineEventReference, YamlTimelineEvent] = {}
        self.phases: dict[TimelinePhaseReference, YamlTimelinePhase] = {}

    def with_event(self, reference: TimelineEventReference, event: YamlTimelineEvent) -> Self:
        self.events[reference] = event
        return self

    def with_phase(self, reference: TimelinePhaseReference, phase: YamlTimelinePhase) -> Self:
        self.phases[reference] = phase
        return self

    def with_test_data(self) -> Self:
        self.events = {"new_wells_tie_in": YamlTimelineEventBuilder().with_test_data().validate()}
        self.phases = {"production": YamlTimelinePhaseBuilder().with_test_data().validate()}
        return self


# ---------------------------------------------------------------------------
# Definitions builder
# ---------------------------------------------------------------------------


class YamlDefinitionsBuilder(Builder[YamlDefinitions]):
    def __init__(self):
        self.compressor_models: dict[str, YamlCompressorModelChart] = {}
        self.fluids: dict[str, YamlFluidDefinition] = {}
        self.performance_curves: dict[str, YamlPerformanceCurveDefinition] = {}
        self.pump_models: dict[str, YamlPumpModel] | None = None

    def with_compressor_model(self, name: str, model: YamlCompressorModelChart) -> Self:
        self.compressor_models[name] = model
        return self

    def with_fluid(self, name: str, definition: YamlFluidDefinition) -> Self:
        self.fluids[name] = definition
        return self

    def with_pump_model(self, name: str, model: YamlPumpModel) -> Self:
        self.pump_models = {**(self.pump_models or {}), name: model}
        return self

    def with_performance_curve(self, name: str, definition: YamlPerformanceCurveDefinition) -> Self:
        self.performance_curves[name] = definition
        return self

    def with_fluids(self, fluids: dict[str, YamlFluidDefinition]) -> Self:
        self.fluids = fluids
        return self

    def with_test_data(self) -> Self:
        return self
