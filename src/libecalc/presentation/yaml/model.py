import operator
import uuid
from collections.abc import Callable, Iterable, Iterator, Sequence
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime
from functools import cached_property, reduce
from typing import Any, Self

from libecalc.common.component_type import ComponentType
from libecalc.common.errors.ecalc_validation_error import EcalcValidationException
from libecalc.common.time_utils import Period, Periods
from libecalc.common.units import Unit
from libecalc.common.utils.rates import TimeSeriesBoolean, TimeSeriesFloat, TimeSeriesInt, TimeSeriesStreamDayRate
from libecalc.common.variables import ExpressionEvaluator, VariablesMap
from libecalc.domain.energy import ComponentEnergyContext, Emitter, EnergyModel
from libecalc.domain.energy.energy_component import EnergyContainerID
from libecalc.domain.infrastructure.energy_components.asset.asset import Asset
from libecalc.domain.infrastructure.energy_components.legacy_consumer.consumer_function import ConsumerFunctionResult
from libecalc.domain.infrastructure.energy_components.results import ComponentResult, CompressorResult, PumpResult
from libecalc.domain.installation import (
    ElectricityProducer,
    FuelConsumer,
    Installation,
    PowerConsumer,
)
from libecalc.domain.process.compressor.core.base import CompressorWithTurbineModel
from libecalc.domain.process.compressor.core.sampled import CompressorModelSampled
from libecalc.domain.process.compressor.core.train.base import CompressorTrainModel
from libecalc.domain.process.core.results import CompressorTrainResult, PumpModelResult
from libecalc.domain.process.evaluation_input import (
    CompressorEvaluationInput,
    CompressorSampledEvaluationInput,
    PumpEvaluationInput,
)
from libecalc.domain.process.pump.pump import PumpModel
from libecalc.domain.regularity import Regularity
from libecalc.domain.resource import Resource
from libecalc.ecalc_model.equipment.compressor_equipment import CompressorEquipment
from libecalc.ecalc_model.equipment.equipment_id import EquipmentId
from libecalc.ecalc_model.equipment.pump_equipment import PumpEquipment
from libecalc.ecalc_model.equipment.pump_shaft_equipment import PumpShaftEquipment
from libecalc.ecalc_model.equipment.shaft_equipment import ShaftEquipment
from libecalc.ecalc_model.process.process_pipeline import ProcessPipeline
from libecalc.ecalc_model.process.pump.pump_pipeline import PumpPipeline
from libecalc.ecalc_model.process.pump.pump_simulation import PumpSimulation
from libecalc.ecalc_model.process_simulation import ProcessSimulation
from libecalc.ecalc_model.timeline_event import TimelineEvent, TimelineEventService
from libecalc.ecalc_model.timeline_phase import TimelinePhase, TimelinePhaseService
from libecalc.energy.energy_network_topology import EnergyNetworkTopology
from libecalc.energy.errors import EnergyDomainError, InvalidEfficiencyError
from libecalc.expression.extract_expressions import extract_expression_references
from libecalc.presentation.yaml.definition_expander import DefinitionReferenceError, expand_definitions
from libecalc.presentation.yaml.domain.category_service import CategoryService
from libecalc.presentation.yaml.domain.container_info import ContainerInfo
from libecalc.presentation.yaml.domain.default_process_service import DefaultProcessService
from libecalc.presentation.yaml.domain.energy import (
    TimeSeriesCompressorSampled,
    TimeSeriesConsumer,
    TimeSeriesEnergyUnitFactory,
)
from libecalc.presentation.yaml.domain.energy.compressor import TimeSeriesProcessCompressor
from libecalc.presentation.yaml.domain.energy.pump import TimeSeriesProcessPump
from libecalc.presentation.yaml.domain.energy_container_energy_model_builder import EnergyContainerEnergyModel
from libecalc.presentation.yaml.domain.reference_service import InvalidReferenceException, ReferenceService
from libecalc.presentation.yaml.domain.strict_expression_evaluator import StrictExpressionEvaluator
from libecalc.presentation.yaml.domain.time_series_collections import TimeSeriesCollections
from libecalc.presentation.yaml.domain.time_series_resource import TimeSeriesResource
from libecalc.presentation.yaml.mappers.component_mapper import EcalcModelMapper
from libecalc.presentation.yaml.mappers.energy_network_mapper import EnergyNetworkMapper
from libecalc.presentation.yaml.mappers.model import ResourceValidationException
from libecalc.presentation.yaml.mappers.process_simulation_mapper import ProcessSimulationMapper
from libecalc.presentation.yaml.mappers.pump_simulation_mapper import PumpSimulationMapper
from libecalc.presentation.yaml.mappers.timeline_event_mapper import TimelineEventMapper
from libecalc.presentation.yaml.mappers.timeline_phase_mapper import TimelinePhaseMapper
from libecalc.presentation.yaml.mappers.variables_mapper import map_yaml_to_variables
from libecalc.presentation.yaml.mappers.variables_mapper.get_global_time_vector import (
    InvalidEndDate,
    get_global_time_vector,
)
from libecalc.presentation.yaml.mappers.variables_mapper.variables_mapper import InvalidVariablesException
from libecalc.presentation.yaml.mappers.yaml_mapping_context import MappingContext
from libecalc.presentation.yaml.mappers.yaml_path import YamlPath
from libecalc.presentation.yaml.model_validation_exception import ModelValidationException
from libecalc.presentation.yaml.resource_service import ResourceService
from libecalc.presentation.yaml.validation_errors import (
    Location,
    ModelValidationError,
)
from libecalc.presentation.yaml.yaml_models.yaml_model import YamlValidator
from libecalc.presentation.yaml.yaml_reference_service import YamlReferenceService
from libecalc.presentation.yaml.yaml_types import YamlBase
from libecalc.presentation.yaml.yaml_types.energy.yaml_energy_network import (
    OUTPUT_ENERGY,
    YamlEnergyNetwork,
    YamlNamedComponent,
    get_input_names,
    get_unit_label,
)
from libecalc.presentation.yaml.yaml_types.process.yaml_process_simulation import YamlProcessSimulation
from libecalc.presentation.yaml.yaml_types.pump.yaml_pump_simulation import YamlPumpSimulation
from libecalc.presentation.yaml.yaml_types.yaml_compressor import CompressorReference
from libecalc.presentation.yaml.yaml_types.yaml_pump import PumpReference
from libecalc.presentation.yaml.yaml_types.yaml_shaft import ShaftReference
from libecalc.presentation.yaml.yaml_types.yaml_timeline import TimelinePhaseReference
from libecalc.presentation.yaml.yaml_validation_context import (
    ModelContext,
    ModelName,
    YamlModelValidationContext,
    YamlModelValidationContextNames,
)

DEFAULT_START_TIME = datetime(1900, 1, 1)


@dataclass(frozen=True)
class _SimulationContext:
    reference_service: ReferenceService
    timeline_event_service: TimelineEventService
    timeline_phase_service: TimelinePhaseService
    facility_resources: dict[str, Resource]
    time_series_resources: dict[str, TimeSeriesResource]


class Context(ComponentEnergyContext):
    def __init__(
        self,
        energy_model: EnergyModel,
        consumer_results: dict[EnergyContainerID, ComponentResult],
        component_id: EnergyContainerID,
    ):
        self._energy_model = energy_model
        self._consumer_results = consumer_results
        self._component_id = component_id

    def _get_consumers_of_current(self) -> list[ComponentResult]:
        return [
            self._consumer_results[consumer_id] for consumer_id in self._energy_model.get_consumers(self._component_id)
        ]

    def get_power_requirement(self) -> TimeSeriesFloat | None:
        consumer_results = self._get_consumers_of_current()
        consumer_power_usage = [consumer.power for consumer in consumer_results if consumer.power is not None]

        if len(consumer_power_usage) < 1:
            return None

        if len(consumer_power_usage) == 1:
            return consumer_power_usage[0]

        return reduce(operator.add, consumer_power_usage)

    def get_fuel_usage(self) -> TimeSeriesStreamDayRate | None:
        energy_usage = self._consumer_results[self._component_id].energy_usage
        if energy_usage.unit == Unit.MEGA_WATT:
            # energy usage is power usage, not fuel usage.
            return None
        return energy_usage


class YamlModel:
    """
    Class representing both the yaml and the resources.

    We haven't defined a difference in naming between the YamlModel representing only the yaml file and this class,
    which also have information about the referenced resources.

    Maybe we could use 'configuration' for the single yaml file, that naming is already used a lot for the instantiation
    of that YamlModel class.

    configuration: the model configuration
    resources: the model 'input', kind of
    model: configuration + resources (input)
    """

    def __init__(
        self,
        configuration: YamlValidator,
        resource_service: ResourceService,
        nextgen: bool,
    ) -> None:
        self._configuration = configuration
        self._nextgen = nextgen
        self._compressors = {
            compressor.name: CompressorEquipment(name=compressor.name, alias=compressor.alias)
            for compressor in self._configuration.compressors
        }
        self._pumps = {pump.name: PumpEquipment(name=pump.name, alias=pump.alias) for pump in self._configuration.pumps}
        self._shafts = {
            shaft.name: ShaftEquipment(
                name=shaft.name,
                compressor_equipment_ids=[
                    self._compressors[name].get_id() for name in shaft.compressors if name in self._compressors
                ],
            )
            for shaft in self._configuration.shafts
            if not shaft.pumps
        }
        self._pump_shafts = self._create_pump_shafts()
        self._resource_service = resource_service

        self._is_validated = False
        self._input: Asset | None = None

        self._consumer_results: dict[EnergyContainerID, ComponentResult] = {}

        self._time_series_collections: TimeSeriesCollections | None = None
        self._variables: VariablesMap | None = None
        self._mapping_context = MappingContext(target_period=self.period)

        self._id = uuid.uuid4()  # ID used for "asset" energy container, which is the same as model?

    def _create_pump_shafts(self) -> dict[ShaftReference, PumpShaftEquipment]:
        """
        The shafts in SHAFTS with one known pump and no compressors. Any other shaft with a pump is left out: the model
        is not validated yet, and the validation reports the shaft with its location in the YAML.
        """
        pump_shafts: dict[ShaftReference, PumpShaftEquipment] = {}
        for shaft in self._configuration.shafts:
            if len(shaft.pumps) != 1 or shaft.compressors or shaft.pumps[0] not in self._pumps:
                continue
            pump_shafts[shaft.name] = PumpShaftEquipment(
                name=shaft.name, pump_equipment_id=self._pumps[shaft.pumps[0]].get_id()
            )
        return pump_shafts

    def get_compressors(self) -> list[CompressorEquipment]:
        """The physical compressors in COMPRESSORS. Process and energy units reference them by equipment id."""
        return list(self._compressors.values())

    def get_shafts(self) -> list[ShaftEquipment]:
        """The shafts in SHAFTS, with the ids of the compressors on them. Needs no process or energy mapping."""
        return list(self._shafts.values())

    def get_pump_shafts(self) -> list[PumpShaftEquipment]:
        return list(self._pump_shafts.values())

    def _get_compressor_equipment_ids(self) -> dict[CompressorReference, EquipmentId]:
        return {name: compressor.get_id() for name, compressor in self._compressors.items()}

    def _get_pump_equipment_ids(self) -> dict[PumpReference, EquipmentId]:
        return {name: pump.get_id() for name, pump in self._pumps.items()}

    def _get_definitions(self) -> dict[str, Any]:
        definitions = self._configuration.definitions
        def_dict = {}
        for field_name in type(definitions).model_fields:
            def_dict.update(getattr(definitions, field_name))

        return def_dict

    def get_process_simulations(self) -> tuple[list[ProcessPipeline], list[ProcessSimulation]]:
        return self._map_simulations(self._configuration.process_simulations, self._map_process_simulation)

    def get_pumps(self) -> list[PumpEquipment]:
        return list(self._pumps.values())

    def get_pump_simulations(self) -> tuple[list[PumpPipeline], list[PumpSimulation]]:
        return self._map_simulations(self._configuration.pump_simulations, self._map_pump_simulation)

    def _map_simulations[TYamlSimulation, TPipeline, TSimulation](
        self,
        yaml_simulations: Iterable[TYamlSimulation],
        map_simulation: Callable[[TYamlSimulation, _SimulationContext], tuple[list[TPipeline], TSimulation]],
    ) -> tuple[list[TPipeline], list[TSimulation]]:
        self.validate_for_run()
        facility_resources, _ = self._resource_service.get_facility_resources()
        time_series_resources, _ = self._resource_service.get_time_series_resources()
        context = _SimulationContext(
            reference_service=self._get_reference_service(),
            timeline_event_service=self._get_timeline_event_service(),
            timeline_phase_service=TimelinePhaseService(timeline_phases=self.get_timeline_phases()),
            facility_resources=facility_resources,
            time_series_resources=time_series_resources,
        )

        mapped_pipelines: list[TPipeline] = []
        mapped_simulations: list[TSimulation] = []
        errors: list[ModelValidationError] = []
        for yaml_simulation in yaml_simulations:
            try:
                pipelines, simulation = map_simulation(yaml_simulation, context)
            except ModelValidationException as e:
                errors.extend(e.errors())
                continue
            mapped_pipelines.extend(pipelines)
            mapped_simulations.append(simulation)

        if errors:
            raise ModelValidationException(errors=errors)

        return mapped_pipelines, mapped_simulations

    def _map_process_simulation(
        self, yaml_process_simulation: YamlProcessSimulation, context: _SimulationContext
    ) -> tuple[list[ProcessPipeline], ProcessSimulation]:
        yaml_keys = ("PROCESS_SIMULATIONS", yaml_process_simulation.name)
        yaml_process_simulation, reference_objects, expression_evaluator = self._resolve_simulation(
            yaml_process_simulation,
            yaml_keys,
            context,
            timeline_phase_references=[
                phase_reference
                for scenario in yaml_process_simulation.scenarios or []
                for phase_reference in scenario.active_when
            ],
        )
        mapper = ProcessSimulationMapper(
            expression_evaluator=expression_evaluator,
            resources=context.facility_resources,
            references=reference_objects,
            timeline_event_service=context.timeline_event_service,
            timeline_phase_service=context.timeline_phase_service,
            shafts=self._shafts,
            compressor_equipment_ids=self._get_compressor_equipment_ids(),
        )
        with self._simulation_errors(yaml_keys):
            return mapper.map_process_simulation(yaml_process_simulation=yaml_process_simulation)

    def _map_pump_simulation(
        self, yaml_pump_simulation: YamlPumpSimulation, context: _SimulationContext
    ) -> tuple[list[PumpPipeline], PumpSimulation]:
        yaml_keys = ("PUMP_SIMULATIONS", yaml_pump_simulation.name)
        yaml_pump_simulation, reference_objects, expression_evaluator = self._resolve_simulation(
            yaml_pump_simulation,
            yaml_keys,
            context,
            timeline_phase_references=[
                phase_reference
                for scenario in yaml_pump_simulation.scenarios or []
                for phase_reference in scenario.active_when
            ],
        )
        mapper = PumpSimulationMapper(
            expression_evaluator=expression_evaluator,
            references=reference_objects,
            resources=context.facility_resources,
            pump_equipment_ids=self._get_pump_equipment_ids(),
            timeline_event_service=context.timeline_event_service,
            timeline_phase_service=context.timeline_phase_service,
        )
        with self._simulation_errors(yaml_keys):
            return mapper.map_pump_simulation(yaml_pump_simulation)

    def _simulation_error(self, yaml_keys: tuple[str, ...], e: Exception) -> ModelValidationException:
        return ModelValidationException(
            errors=[
                ModelValidationError(
                    location=Location(keys=yaml_keys),
                    message=str(e),
                    file_context=self._configuration.get_file_context(yaml_keys),
                )
            ]
        )

    @contextmanager
    def _simulation_errors(self, yaml_keys: tuple[str, ...]) -> Iterator[None]:
        try:
            yield
        except EcalcValidationException as e:
            raise self._simulation_error(yaml_keys, e) from e
        except ResourceValidationException as e:
            raise ModelValidationException(
                errors=[
                    ModelValidationError(
                        location=e.location,
                        message=e.message,
                        file_context=e.file_context,
                        docs_reference=e.docs_reference,
                    )
                ]
            ) from e

    def _resolve_simulation[TYamlSimulation: YamlBase](
        self,
        yaml_simulation: TYamlSimulation,
        yaml_keys: tuple[str, ...],
        context: _SimulationContext,
        timeline_phase_references: Iterable[TimelinePhaseReference] = (),
    ) -> tuple[TYamlSimulation, dict[str, Any], ExpressionEvaluator]:
        reference_service = context.reference_service
        try:
            yaml_simulation = expand_definitions(yaml_simulation, definitions=self._get_definitions())
        except DefinitionReferenceError as e:
            raise self._simulation_error(yaml_keys, e) from e

        reference_objects = {}
        expression_references = extract_expression_references(yaml_simulation)
        for simulation_reference in reference_service.get_references(yaml_simulation):
            try:
                reference_object = reference_service.get_reference(simulation_reference)
            except InvalidReferenceException as e:
                raise self._simulation_error(yaml_keys, e) from e
            try:
                reference_object = expand_definitions(reference_object, definitions=self._get_definitions())
            except DefinitionReferenceError as e:
                reference_keys = reference_service.get_yaml_path(simulation_reference).keys
                raise ModelValidationException(
                    errors=[
                        ModelValidationError(
                            location=Location(keys=reference_keys),
                            message=str(e),
                            file_context=self._configuration.get_file_context(reference_keys),
                        )
                    ]
                ) from e
            reference_objects[simulation_reference] = reference_object
            expression_references.update(extract_expression_references(reference_object))

        timeline_phases = self._configuration.timeline_phases
        for phase_reference in timeline_phase_references:
            if phase_reference in timeline_phases:
                expression_references.update(extract_expression_references(timeline_phases[phase_reference]))

        time_series_file_name_map = {ts.file: ts.name for ts in self._configuration.time_series}
        time_series_name_map = {
            time_series_file_name_map[ts.file]: context.time_series_resources[ts.file]
            for ts in self._configuration.time_series
        }

        end = self._configuration.end
        assert end is not None
        expression_evaluator = StrictExpressionEvaluator.from_expression_references(
            expression_references=expression_references,
            variables=self._configuration.variables,
            time_series_resources=time_series_name_map,
            start=self._configuration.start,
            end=end,
            additional_dates=context.timeline_event_service.get_event_dates(),
        )
        return yaml_simulation, reference_objects, expression_evaluator

    def get_energy_network(
        self,
    ) -> tuple[
        EnergyNetworkTopology | None,
        Sequence[TimeSeriesEnergyUnitFactory],
        Sequence[
            TimeSeriesConsumer | TimeSeriesProcessCompressor | TimeSeriesProcessPump | TimeSeriesCompressorSampled
        ],
        list[Period],
    ]:
        self.validate_for_run()
        yaml_energy_network = self._configuration.energy_network
        if yaml_energy_network is None:
            return None, (), (), []

        self._check_connected(yaml_energy_network)

        time_series_resources, _ = self._resource_service.get_time_series_resources()
        time_series_file_name_map = {ts.file: ts.name for ts in self._configuration.time_series}
        time_series_name_map = {
            time_series_file_name_map[ts.file]: time_series_resources[ts.file] for ts in self._configuration.time_series
        }
        end = self._configuration.end
        assert end is not None
        expression_evaluator = StrictExpressionEvaluator.from_expression_references(
            expression_references=extract_expression_references(yaml_energy_network),
            variables=self._configuration.variables,
            time_series_resources=time_series_name_map,
            start=self._configuration.start,
            end=end,
            additional_dates=self._get_timeline_event_service().get_event_dates(),
        )
        facility_resources, _ = self._resource_service.get_facility_resources()
        try:
            topology, energy_unit_factories, consumers = EnergyNetworkMapper(
                shafts={**self._shafts, **self._pump_shafts},
                compressor_equipment_ids=self._get_compressor_equipment_ids(),
                pump_equipment_ids=self._get_pump_equipment_ids(),
                definitions=self._get_definitions(),
                timeline_event_service=self._get_timeline_event_service(),
            ).map_energy_network(yaml_energy_network, expression_evaluator, resources=facility_resources)
            return topology, energy_unit_factories, consumers, expression_evaluator.get_periods().periods
        except ResourceValidationException as e:
            raise ModelValidationException(
                errors=[
                    ModelValidationError(
                        location=e.location,
                        message=e.message,
                        file_context=e.file_context,
                        docs_reference=e.docs_reference,
                    )
                ]
            ) from e
        except (EcalcValidationException, EnergyDomainError) as e:
            yaml_keys: tuple[str | int, ...] = ("ENERGY_NETWORK",)
            if isinstance(e, InvalidEfficiencyError):
                yaml_keys = self._efficiency_keys(yaml_energy_network, e.unit_name)
            raise ModelValidationException(
                errors=[
                    ModelValidationError(
                        location=Location(keys=yaml_keys),
                        message=e.message,
                        file_context=self._configuration.get_file_context(yaml_keys),
                    )
                ]
            ) from e

    @staticmethod
    def _efficiency_keys(yaml_energy_network: YamlEnergyNetwork, unit_name: str) -> tuple[str | int, ...]:
        for index, unit in enumerate(yaml_energy_network.units):
            if isinstance(unit, YamlNamedComponent) and unit.name == unit_name:
                return "ENERGY_NETWORK", "UNITS", index, "EFFICIENCY"
        return ("ENERGY_NETWORK",)

    def _check_connected(self, yaml_energy_network: YamlEnergyNetwork) -> None:
        used_input_names = {name for unit in yaml_energy_network.units for name in get_input_names(unit)}
        errors = []
        for index, source in enumerate(yaml_energy_network.sources):
            if source.name in used_input_names:
                continue
            yaml_keys = ("ENERGY_NETWORK", "SOURCES", index)
            errors.append(
                ModelValidationError(
                    location=Location(keys=yaml_keys),
                    message=f"Source '{source.name}' is not connected to any unit. Use it as INPUT or remove it.",
                    file_context=self._configuration.get_file_context(yaml_keys),
                )
            )
        for index, unit in enumerate(yaml_energy_network.units):
            if (
                not isinstance(unit, YamlNamedComponent)
                or unit.type not in OUTPUT_ENERGY
                or unit.name in used_input_names
            ):
                continue
            yaml_keys = ("ENERGY_NETWORK", "UNITS", index)
            errors.append(
                ModelValidationError(
                    location=Location(keys=yaml_keys),
                    message=f"Unit {get_unit_label(unit)} ({unit.type}) is not used as INPUT by any unit. "
                    "Connect it or remove it.",
                    file_context=self._configuration.get_file_context(yaml_keys),
                )
            )
        if errors:
            raise ModelValidationException(errors=errors)

    def validate_nextgen(self) -> Self:
        errors: list[ModelValidationError] = []
        for map_nextgen in (self.get_process_simulations, self.get_pump_simulations, self.get_energy_network):
            try:
                map_nextgen()
            except ModelValidationException as e:
                errors.extend(error for error in e.errors() if error not in errors)

        if errors:
            raise ModelValidationException(errors=errors)

        return self

    def get_timeline_events(self) -> list[TimelineEvent]:
        return TimelineEventMapper().map_events(self._configuration.timeline_events)

    def _get_timeline_event_service(self) -> TimelineEventService:
        return TimelineEventService(timeline_events=self.get_timeline_events())

    def get_timeline_phases(self) -> list[TimelinePhase]:
        return TimelinePhaseMapper().map_phases(self._configuration.timeline_phases)

    def get_periods(self) -> list[Period]:
        """
        Get the global timevector for this model
        """
        self.validate_for_run()
        return self._global_periods

    def get_emitter(self, container_id: uuid.UUID) -> Emitter | None:
        for installation in self.get_installations():
            for emitter in installation.get_emitters():
                if emitter.get_id() == container_id:
                    return emitter

        return None

    def get_electricity_producer(self, sub_container_id: EnergyContainerID) -> ElectricityProducer | None:
        for installation in self.get_installations():
            for electricity_producer in installation.get_electricity_producers():
                if electricity_producer.get_id() == sub_container_id:
                    return electricity_producer
        return None

    def get_fuel_consumer(self, container_id: EnergyContainerID) -> FuelConsumer | None:
        for installation in self.get_installations():
            for fuel_consumer in installation.get_fuel_consumers():
                if fuel_consumer.get_id() == container_id:
                    return fuel_consumer
        return None

    def get_power_consumer(self, container_id: EnergyContainerID) -> PowerConsumer | None:
        for installation in self.get_installations():
            for power_consumer in installation.get_power_consumers():
                if power_consumer.get_id() == container_id:
                    return power_consumer
        return None

    def get_regularity(self, container_id: EnergyContainerID) -> Regularity:
        return self._mapping_context.get_regularity(container_id)

    def get_container_result(self, sub_container_id):
        # Temporary, until we find a better way to represent these results
        return self._consumer_results[sub_container_id]

    def get_operational_settings_used(self, container_id) -> TimeSeriesInt:
        return self._consumer_results[container_id].operational_settings_used

    def get_name(self) -> str:
        return self._configuration.name

    @cached_property
    def _energy_model(self) -> EnergyModel:
        self.validate_for_run()
        return self._mapping_context.get_energy_container_energy_model_builder().build()

    def get_energy_model(self) -> EnergyModel:
        return self._energy_model

    def get_container_info(self, container_id: EnergyContainerID) -> ContainerInfo:
        energy_component = self.get_energy_model().get_energy_container(container_id)
        return ContainerInfo(
            id=energy_component.get_id(),
            name=energy_component.get_name(),
            component_type=energy_component.get_component_process_type(),
        )

    def get_expression_evaluator(self) -> ExpressionEvaluator:
        return self.variables

    def _get_reference_service(self) -> ReferenceService:
        return YamlReferenceService(configuration=self._configuration)

    @property
    def period(self) -> Period:
        return Period(
            start=self.start or DEFAULT_START_TIME,
            end=self.end or datetime.max,
        )

    @property
    def start(self) -> datetime | None:
        return self._configuration.start

    @property
    def end(self) -> datetime | None:
        return self._configuration.end

    def _get_time_series_collections(
        self, time_series_resources: dict[str, TimeSeriesResource]
    ) -> TimeSeriesCollections:
        if self._time_series_collections is not None:
            return self._time_series_collections

        time_series_collections = TimeSeriesCollections.create(
            time_series=self._configuration.time_series,
            resources=time_series_resources,
        )
        self._time_series_collections = time_series_collections
        return self._time_series_collections

    def _get_periods(self, time_series_time_vector: Iterable[datetime]) -> Periods:
        assert self._configuration.end is not None
        try:
            time_vector = get_global_time_vector(
                time_series_time_vector=time_series_time_vector,
                start=self._configuration.start,
                end=self._configuration.end,
                additional_dates=set(self._configuration.dates),
            )
            periods = Periods.create_periods(time_vector, include_before=False, include_after=False)
            self._global_periods = periods.periods
            return periods
        except InvalidEndDate as e:
            location_keys = ("END",)
            raise ModelValidationException(
                errors=[
                    ModelValidationError(
                        message=str(e),
                        location=Location(keys=location_keys),
                        file_context=self._configuration.get_file_context(location_keys),
                    )
                ]
            ) from e
        except EcalcValidationException as e:
            raise ModelValidationException(
                errors=[
                    ModelValidationError(
                        message=str(e),
                        location=Location(keys=""),
                        file_context=self._configuration.get_file_context(()),
                    )
                ]
            ) from e

    @property
    def variables(self) -> VariablesMap:
        assert self._is_validated
        assert self._variables is not None
        return self._variables

    def _get_token_references(self, time_series_references: list[str]) -> list[str]:
        token_references = time_series_references
        for reference in self._configuration.variables:
            token_references.append(f"$var.{reference}")

        return token_references

    def _get_model_types(self) -> dict["ModelName", "ModelContext"]:
        models = [*self._configuration.models, *self._configuration.facility_inputs]
        model_types: dict[ModelName, ModelContext] = {}
        for model in models:
            if hasattr(model, "name"):
                model_types[model.name] = model
        return model_types

    def _get_validation_context(
        self, resource_names: set[str], token_references: list[str]
    ) -> YamlModelValidationContext:
        return {
            YamlModelValidationContextNames.model_name: self._configuration.name,  # type: ignore[misc]
            YamlModelValidationContextNames.resource_file_names: resource_names,
            YamlModelValidationContextNames.expression_tokens: token_references,
            YamlModelValidationContextNames.model_types: self._get_model_types(),
            YamlModelValidationContextNames.nextgen: self._nextgen,
        }

    def validate_for_run(self) -> Self:
        if self._is_validated:
            return self

        time_series_resources, time_series_resource_errors = self._resource_service.get_time_series_resources()
        facility_resources, facility_resource_errors = self._resource_service.get_facility_resources()

        resource_errors = [*time_series_resource_errors, *facility_resource_errors]

        # Parse valid time series, combining yaml and resources
        time_series_collections = self._get_time_series_collections(time_series_resources=time_series_resources)

        configuration_validation_errors = []
        try:
            # Validate model, this will check the overall validity, i.e. fail if some time series or facility input is invalid
            resource_names = (
                time_series_resources.keys()
                | facility_resources.keys()
                | {
                    error.resource_name for error in resource_errors
                }  # Include resource names in errors to avoid "resource not found" in configuration.validate below
            )
            validation_context = self._get_validation_context(
                resource_names=resource_names,
                token_references=self._get_token_references(
                    time_series_references=time_series_collections.get_time_series_references()
                ),
            )
            self._configuration.validate(validation_context)
        except ModelValidationException as e:
            configuration_validation_errors = e.errors()

        if len(resource_errors) > 0 or len(configuration_validation_errors) > 0:
            resource_model_validation_errors = [
                ModelValidationError(
                    message=error.message,
                    file_context=error.file_context,
                    data=None,
                    location=Location([error.resource_name]),
                )
                for error in resource_errors
            ]
            raise ModelValidationException(errors=[*resource_model_validation_errors, *configuration_validation_errors])

        try:
            variables_map = map_yaml_to_variables(
                configuration=self._configuration,
                time_series_provider=time_series_collections,
                periods=self._get_periods(time_series_collections.get_time_vector()),
            )
            self._variables = variables_map

            reference_service = self._get_reference_service()

            # Is validated, first step, must be set before calling get_graph
            self._is_validated = True
            # Validate and create the graph used for evaluating the energy model
            model_mapper = EcalcModelMapper(
                resources=facility_resources,
                references=reference_service,
                target_period=self.period,
                expression_evaluator=variables_map,
                mapping_context=self._mapping_context,
                configuration=self._configuration,
            )

            self._input = model_mapper.from_yaml_to_domain(model_id=self._id, model_name=self._configuration.name)

            return self
        except InvalidVariablesException as e:
            variables_path = YamlPath(keys=("VARIABLES",))
            raise ModelValidationException(
                errors=[
                    ModelValidationError(
                        location=Location(keys=variables_path.keys),
                        message=str(e),
                        data=None,
                        file_context=self._configuration.get_file_context(variables_path.keys),
                    )
                ],
            ) from e

    def _get_context(self, component_id: EnergyContainerID) -> ComponentEnergyContext:
        return Context(
            energy_model=self.get_energy_model(),
            consumer_results=self._consumer_results,
            component_id=component_id,
        )

    def evaluate_energy_usage(self):
        energy_components = self.get_energy_model().get_energy_components()

        # Evaluate process systems (compressor trains and pumps).
        process_system_results = self._evaluate_process_systems()

        # Evaluate all sampled compressors.
        compressors_sampled_results = self._evaluate_compressors_sampled()

        all_model_results = {**process_system_results, **compressors_sampled_results}

        # Get consumer energy results from model evaluations
        consumer_results_from_models = self.get_consumer_energy_results_from_domain_models(
            model_results=all_model_results
        )

        for energy_component_id in energy_components:
            energy_component = self.get_energy_model().get_energy_container(energy_component_id)
            if hasattr(energy_component, "evaluate_energy_usage"):
                context = self._get_context(energy_component.get_id())

                if consumer_results_from_models.get(energy_component.get_id()) is not None:
                    # For compressors and pumps, get the consumer result from the model evaluation
                    consumer_result = consumer_results_from_models.get(energy_component.get_id())
                    energy_component._consumer_result = consumer_result
                else:
                    # For other energy components (e.g. direct consumer function, tabular consumer function, consumer systems) evaluate energy usage using consumer functions
                    consumer_result = energy_component.evaluate_energy_usage(context=context)

                self._consumer_results[energy_component.get_id()] = consumer_result

    def get_validity(self, component_id: EnergyContainerID) -> TimeSeriesBoolean:
        energy_model = self.get_energy_model()
        component = energy_model.get_energy_container(component_id)
        if isinstance(component, Installation | Asset):
            # Aggregate for asset and installation
            validity = []

            # get_all_children instead of get_consumers/get_children since Genset both has its own is_valid while also having 'children'
            # TODO: There's a difference between a container and a provider, but we capture both in our EnergyModel. children vs consumer, installation vs genset. Installation is a container, genset is a provider
            assert isinstance(energy_model, EnergyContainerEnergyModel)
            children = energy_model.get_all_children(component_id)
            assert len(children) > 0
            for child_id in children:
                validity.append(self.get_validity(child_id))

            return reduce(lambda acc, current: acc * current, validity)

        if component_id in self._consumer_results:
            return self._consumer_results[component_id].is_valid
        else:
            # VentingEmitter does not have validity/consumer_result
            periods = self._variables.periods
            return TimeSeriesBoolean(periods=periods, values=[True] * len(periods), unit=Unit.NONE)

    def get_installations(self) -> list[Installation]:
        assert self._input is not None
        return self._input.installations

    def get_category_service(self) -> CategoryService:
        return self._mapping_context

    def get_process_service(self) -> DefaultProcessService:
        return self._mapping_context._process_service

    def _evaluate_compressor_process_systems(self) -> dict[uuid.UUID, CompressorTrainResult]:
        process_service = self.get_process_service()
        compressor_process_systems = process_service.compressor_process_systems

        evaluated_systems = {}
        for id, process_system in compressor_process_systems.items():
            evaluation_input = process_service.get_evaluation_input(model_id=id)
            assert isinstance(evaluation_input, CompressorEvaluationInput)
            assert isinstance(process_system, CompressorTrainModel | CompressorWithTurbineModel)
            evaluation_input.apply_to_model(process_system)
            model_result = process_system.evaluate()
            evaluated_systems[id] = model_result
        return evaluated_systems

    def _evaluate_pump_process_systems(self) -> dict[uuid.UUID, PumpModelResult]:
        process_service = self.get_process_service()
        pump_process_systems = process_service.pump_process_systems

        evaluated_systems = {}
        for id, process_system in pump_process_systems.items():
            evaluation_input = process_service.get_evaluation_input(model_id=id)
            assert isinstance(evaluation_input, PumpEvaluationInput)
            assert isinstance(process_system, PumpModel)
            evaluation_input.apply_to_model(process_system)
            model_result = process_system.evaluate()
            evaluated_systems[id] = model_result
        return evaluated_systems

    def _evaluate_compressors_sampled(self) -> dict[uuid.UUID, CompressorTrainResult]:
        process_service = self.get_process_service()
        compressors_sampled = process_service.compressors_sampled

        evaluated_compressors_sampled = {}
        for id, compressor_sampled in compressors_sampled.items():
            evaluation_input = process_service.get_evaluation_input(model_id=id)
            assert isinstance(evaluation_input, CompressorSampledEvaluationInput)
            assert isinstance(compressor_sampled, CompressorModelSampled | CompressorWithTurbineModel)
            evaluation_input.apply_to_model(compressor_sampled)
            model_result = compressor_sampled.evaluate()
            evaluated_compressors_sampled[id] = model_result
        return evaluated_compressors_sampled

    def _evaluate_process_systems(self) -> dict[uuid.UUID, CompressorTrainResult | PumpModelResult]:
        """
        Evaluates domain process systems and returns a mapping: model_id -> evaluated_result.
        """
        compressor_system_results = self._evaluate_compressor_process_systems()
        pump_system_results = self._evaluate_pump_process_systems()
        process_system_results = {**compressor_system_results, **pump_system_results}

        return process_system_results

    def get_consumer_energy_results_from_domain_models(
        self, model_results: dict[uuid.UUID, Any]
    ) -> dict[uuid.UUID, CompressorResult | PumpResult]:
        """
        Builds consumer energy results for each consumer based on evaluated models.

        For each consumer and period, retrieves the corresponding model result,
        constructs a ConsumerFunctionResult, and aggregates these into a CompressorResult
        per consumer. Returns a mapping from consumer UUID to CompressorResult.

        Args:
            model_results: Mapping from compressor model UUID to evaluated model.

        Returns:
            Dictionary mapping consumer UUID to consumer result, containing energy results
            for all periods.
        """
        process_service = self.get_process_service()
        allowed_model_result_types = (CompressorTrainResult, PumpModelResult)
        assert all(isinstance(model_result, allowed_model_result_types) for model_result in model_results.values()), (
            "All models must be of allowed types"
        )

        # Construct ConsumerFunctionResult objects for each consumer
        consumer_function_results: dict[uuid.UUID, list[ConsumerFunctionResult]] = {}
        for (consumer_id, _period), model_id in process_service.consumer_to_model_map.items():
            model_result = model_results.get(model_id)
            if model_result is not None:
                evaluation_input = process_service.get_evaluation_input(model_id=model_id)
                power_loss_factor = evaluation_input.power_loss_factor if evaluation_input else None
                consumer_function_results.setdefault(consumer_id, []).append(
                    ConsumerFunctionResult(
                        periods=evaluation_input.periods,
                        energy_function_result=model_result,
                        power_loss_factor=power_loss_factor,
                    )
                )

        # Build result for each consumer
        consumer_results: dict[uuid.UUID, CompressorResult | PumpResult] = {}
        for consumer_id, consumer_function_result in consumer_function_results.items():
            container_info = self.get_container_info(consumer_id)

            if container_info.component_type == ComponentType.PUMP:
                assert all(isinstance(result, ConsumerFunctionResult) for result in consumer_function_result)
                consumer_result = PumpResult(
                    id=container_info.name,
                    periods=self.get_expression_evaluator().get_periods(),
                    results=consumer_function_result,
                )
            else:
                assert all(isinstance(result, ConsumerFunctionResult) for result in consumer_function_result)
                consumer_result = CompressorResult(
                    id=container_info.name,
                    periods=self.get_expression_evaluator().get_periods(),
                    results=consumer_function_result,
                )

            consumer_results[consumer_id] = consumer_result
        return consumer_results
