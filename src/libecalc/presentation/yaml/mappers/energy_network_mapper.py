from collections.abc import Callable, Mapping, Sequence
from functools import partial
from typing import Any, overload

from libecalc.common.errors.ecalc_validation_error import EcalcValidationException
from libecalc.common.errors.exceptions import EcalcError, InvalidResourceException
from libecalc.common.time_utils import Period
from libecalc.common.utils.ecalc_uuid import ecalc_id_generator
from libecalc.common.variables import ExpressionEvaluator
from libecalc.domain.resource import Resource
from libecalc.ecalc_model.equipment.equipment_id import EquipmentId
from libecalc.ecalc_model.equipment.pump_shaft_equipment import PumpShaftEquipment
from libecalc.ecalc_model.equipment.shaft_equipment import ShaftEquipment
from libecalc.ecalc_model.model_event import EnergyUnitEventChangeType, EnergyUnitModelEvent, active_model
from libecalc.ecalc_model.timeline_event import TimelineEventService
from libecalc.energy.dispatch import DispatchStrategy, PriorityDispatch
from libecalc.energy.energy_network_topology import EnergyNetworkTopology
from libecalc.energy.energy_types import DieselRate, ElectricalPower, Energy, FuelGasRate, MechanicalPower
from libecalc.energy.energy_unit import EnergyUnitId
from libecalc.energy.errors import InvalidEnergyNetworkInputError
from libecalc.energy.models.combustion_engine_fuel_model import (
    CombustionEngineFuelModel,
    DieselEngineFuelModel,
    TurbineFuelModel,
)
from libecalc.energy.models.generator_set_fuel_model import GeneratorSetFuelModel
from libecalc.expression.expression import ExpressionType
from libecalc.presentation.yaml.definition_expander import DefinitionReferenceError, expand_definitions, expect_resolved
from libecalc.presentation.yaml.domain.energy import (
    CurveConsumerDemand,
    ExpressionDemand,
    TimeSeriesCompressorSampled,
    TimeSeriesConsumer,
    TimeSeriesDieselEngineFactory,
    TimeSeriesElectricalCableFactory,
    TimeSeriesElectricalMotorFactory,
    TimeSeriesEnergyUnit,
    TimeSeriesEnergyUnitFactory,
    TimeSeriesGasTurbineFactory,
    TimeSeriesGeneratorSetFactory,
    TimeSeriesJunctionFactory,
    TimeSeriesSourceFactory,
)
from libecalc.presentation.yaml.domain.energy.capacity_graph import CapacityGraph
from libecalc.presentation.yaml.domain.energy.compressor import TimeSeriesProcessCompressor
from libecalc.presentation.yaml.domain.energy.pump import TimeSeriesProcessPump
from libecalc.presentation.yaml.domain.time_series_expression import TimeSeriesExpression
from libecalc.presentation.yaml.mappers.energy.combustion_engine_fuel_model_mapper import (
    map_combustion_engine_fuel_model,
)
from libecalc.presentation.yaml.mappers.energy.curve_consumer_mapper import (
    map_load_curve_model,
    map_rate_curve_model,
)
from libecalc.presentation.yaml.mappers.energy.generator_set_fuel_model_mapper import map_generator_set_fuel_model
from libecalc.presentation.yaml.mappers.model import ResourceValidationException
from libecalc.presentation.yaml.yaml_types.energy.yaml_energy_network import (
    OUTPUT_ENERGY,
    SOURCE_OUTPUT_ENERGY,
    EnergyType,
    LowerHeatingValueLookup,
    YamlCombustionEngineModelChange,
    YamlCompressorSampled,
    YamlDieselConsumer,
    YamlDieselEngine,
    YamlDispatchStrategy,
    YamlDriveTrain,
    YamlElectricalBus,
    YamlElectricalCable,
    YamlElectricalConsumer,
    YamlElectricalMotor,
    YamlElectricalSource,
    YamlEnergyNetwork,
    YamlEnergySource,
    YamlEnergySourceType,
    YamlFuelGasConsumer,
    YamlGasTurbine,
    YamlGeneratorModelChange,
    YamlGeneratorSet,
    YamlJunctionBase,
    YamlLoadCurve,
    YamlMechanicalConsumer,
    YamlNamedComponent,
    YamlRateCurve,
    get_input_names,
    get_named_units,
)
from libecalc.presentation.yaml.yaml_types.energy.yaml_generator_definition import YamlGeneratorDefinition
from libecalc.presentation.yaml.yaml_types.energy.yaml_generator_set_definition import (
    YamlGeneratorSetEngineDefinition,
)
from libecalc.presentation.yaml.yaml_types.energy.yaml_turbine_definition import YamlTurbineDefinition
from libecalc.presentation.yaml.yaml_types.process.yaml_process_references import DefinitionReference
from libecalc.presentation.yaml.yaml_types.yaml_compressor import CompressorReference
from libecalc.presentation.yaml.yaml_types.yaml_pump import PumpReference
from libecalc.presentation.yaml.yaml_types.yaml_shaft import ShaftReference

_ENERGY_CLASSES: dict[EnergyType, type[Energy]] = {
    EnergyType.FUEL_GAS: FuelGasRate,
    EnergyType.ELECTRICAL: ElectricalPower,
    EnergyType.MECHANICAL: MechanicalPower,
    EnergyType.DIESEL: DieselRate,
}


class EnergyNetworkMapper:
    def __init__(
        self,
        shafts: Mapping[ShaftReference, ShaftEquipment | PumpShaftEquipment],
        compressor_equipment_ids: Mapping[CompressorReference, EquipmentId],
        pump_equipment_ids: Mapping[PumpReference, EquipmentId],
        timeline_event_service: TimelineEventService,
        definitions: dict[str, Any] | None = None,
    ):
        self._shafts = shafts
        self._compressor_equipment_ids = compressor_equipment_ids
        self._compressor_names_by_equipment_id = {
            compressor_equipment_id: name for name, compressor_equipment_id in compressor_equipment_ids.items()
        }
        self._pump_names_by_equipment_id = {
            pump_equipment_id: name for name, pump_equipment_id in pump_equipment_ids.items()
        }
        self._definitions = definitions or {}
        self._timeline_event_service = timeline_event_service

    def map_energy_network(
        self,
        yaml_energy_network: YamlEnergyNetwork,
        expression_evaluator: ExpressionEvaluator,
        resources: Mapping[str, Resource] | None = None,
    ) -> tuple[
        EnergyNetworkTopology,
        Sequence[TimeSeriesEnergyUnitFactory],
        Sequence[
            TimeSeriesConsumer | TimeSeriesProcessCompressor | TimeSeriesProcessPump | TimeSeriesCompressorSampled
        ],
    ]:
        """Return topology, node factories (including junctions), and consumers.

        References may point to units declared later.
        """
        resources = resources or {}
        output_types = self._yaml_output_types(yaml_energy_network)
        lhv_lookup = LowerHeatingValueLookup(yaml_energy_network.sources)
        node_ids_by_name: dict[str, EnergyUnitId] = {name: EnergyUnitId(ecalc_id_generator()) for name in output_types}
        periods = expression_evaluator.get_periods().periods
        genset_models = self._resolve_genset_models(yaml_energy_network, resources, lhv_lookup, node_ids_by_name)
        genset_model_capacities = self._genset_model_capacities(genset_models, periods)
        capacity_graph = CapacityGraph(
            yaml_energy_network.sources, yaml_energy_network.units, expression_evaluator, genset_model_capacities
        )

        mapped_nodes: list[tuple[TimeSeriesEnergyUnit, type[Energy] | None, type[Energy] | None]] = []
        connections: list[tuple[EnergyUnitId, EnergyUnitId]] = []

        for source in yaml_energy_network.sources:
            node, input_type, output_type = self._map_source(
                source, node_ids_by_name[source.name], expression_evaluator
            )
            mapped_nodes.append((node, input_type, output_type))

        for unit in yaml_energy_network.units:
            if isinstance(unit, YamlCompressorSampled):
                node = self._map_compressor_sampled(unit, resources, expression_evaluator)
                mapped_nodes.append((node, node.get_input_energy_type(), None))
                connections.append((node_ids_by_name[unit.input], node.get_id()))
            elif isinstance(unit, YamlDriveTrain):
                input_id = node_ids_by_name[unit.input]
                mechanical_efficiencies = {
                    entry.compressor: self._time_series(entry.efficiency, expression_evaluator)
                    for entry in unit.mechanical_efficiencies
                }

                shaft = self._shafts[unit.shaft]
                if isinstance(shaft, PumpShaftEquipment):
                    pump_node = TimeSeriesProcessPump(
                        pump_equipment_id=shaft.pump_equipment_id,
                        name=self._pump_names_by_equipment_id[shaft.pump_equipment_id],
                    )
                    mapped_nodes.append((pump_node, MechanicalPower, None))
                    connections.append((input_id, pump_node.get_id()))
                else:
                    for compressor_equipment_id in shaft.compressor_equipment_ids:
                        compressor_name = self._get_compressor_name(compressor_equipment_id)
                        node = TimeSeriesProcessCompressor(
                            compressor_equipment_id=compressor_equipment_id,
                            name=compressor_name,
                            mechanical_efficiency=mechanical_efficiencies.get(compressor_name),
                        )
                        mapped_nodes.append((node, MechanicalPower, None))
                        connections.append((input_id, node.get_id()))
            else:
                node_id = node_ids_by_name.get(unit.name) or EnergyUnitId(ecalc_id_generator())
                node, input_type, output_type = self._map_unit(
                    unit,
                    node_id,
                    node_ids_by_name,
                    resources,
                    expression_evaluator,
                    output_types,
                    lhv_lookup,
                    capacity_graph,
                    genset_models,
                )
                mapped_nodes.append((node, input_type, output_type))
                connections.extend((node_ids_by_name[input_name], node_id) for input_name in get_input_names(unit))

        self._check_no_duplicate_generated_names(mapped_nodes)

        topology = EnergyNetworkTopology.create(
            node_input_types={node.get_id(): input_type for node, input_type, _ in mapped_nodes},
            node_output_types={node.get_id(): output_type for node, _, output_type in mapped_nodes},
            connections=connections,
        )

        energy_unit_factories = [node for node, _, _ in mapped_nodes if isinstance(node, TimeSeriesEnergyUnitFactory)]
        consumers = [
            node
            for node, _, _ in mapped_nodes
            if isinstance(
                node,
                TimeSeriesConsumer | TimeSeriesProcessCompressor | TimeSeriesProcessPump | TimeSeriesCompressorSampled,
            )
        ]
        return topology, energy_unit_factories, consumers

    def _resolve_genset_models(
        self,
        yaml_energy_network: YamlEnergyNetwork,
        resources: Mapping[str, Resource],
        lhv_lookup: LowerHeatingValueLookup,
        node_ids_by_name: Mapping[str, EnergyUnitId],
    ) -> dict[str, tuple[GeneratorSetFuelModel, list[EnergyUnitModelEvent[GeneratorSetFuelModel]]]]:
        """Each GENERATOR_SET's fuel model and dated model events (from CHANGES), resolved once and shared by
        both the capacity graph (`_genset_model_capacities`) and the actual node mapping (`_map_unit`)."""
        models: dict[str, tuple[GeneratorSetFuelModel, list[EnergyUnitModelEvent[GeneratorSetFuelModel]]]] = {}
        for unit in get_named_units(yaml_energy_network.units):
            if not isinstance(unit, YamlGeneratorSet):
                continue
            resolved_unit = self._resolve_definitions(unit)
            map_model = partial(self._map_generator_model, resolved_unit, resources, lhv_lookup)
            fuel_model = map_model(resolved_unit.model)
            model_events = self._map_model_events(resolved_unit.changes, node_ids_by_name[unit.name], map_model)
            models[unit.name] = (fuel_model, model_events)
        return models

    @staticmethod
    def _genset_model_capacities(
        genset_models: Mapping[str, tuple[GeneratorSetFuelModel, list[EnergyUnitModelEvent[GeneratorSetFuelModel]]]],
        periods: Sequence[Period],
    ) -> dict[str, dict[Period, float]]:
        """Each GENERATOR_SET's model-derived maximum power per period (following any CHANGES over time), used
        as its root capacity in the capacity graph."""
        return {
            name: {period: active_model(fuel_model, model_events, at=period.start).max_power for period in periods}
            for name, (fuel_model, model_events) in genset_models.items()
        }

    def _map_compressor_sampled(
        self,
        unit: YamlCompressorSampled,
        resources: Mapping[str, Resource],
        expression_evaluator: ExpressionEvaluator,
    ) -> TimeSeriesCompressorSampled:
        resource = resources.get(unit.file)
        if resource is None:
            raise EcalcValidationException(f"'{unit.compressor}': FILE '{unit.file}' not found.")
        try:
            return TimeSeriesCompressorSampled(
                compressor_equipment_id=self._compressor_equipment_ids[unit.compressor],
                name=unit.compressor,
                file=unit.file,
                resource=resource,
                rate=self._time_series(unit.rate, expression_evaluator),
                suction_pressure=self._time_series(unit.suction_pressure, expression_evaluator),
                discharge_pressure=self._time_series(unit.discharge_pressure, expression_evaluator),
            )
        except EcalcError as e:
            raise ResourceValidationException(
                message=f"'{unit.compressor}': {e.message}",
                file_mark=e.file_mark if isinstance(e, InvalidResourceException) else None,
                resource_name=unit.file,
                docs_reference=e.docs_reference,
            ) from e

    def _get_compressor_name(self, compressor_equipment_id: EquipmentId) -> str:
        return self._compressor_names_by_equipment_id[compressor_equipment_id]

    @staticmethod
    def _check_no_duplicate_generated_names(
        mapped_nodes: list[tuple[TimeSeriesEnergyUnit, type[Energy] | None, type[Energy] | None]],
    ) -> None:
        seen: set[str] = set()
        duplicates: set[str] = set()
        for node, _, _ in mapped_nodes:
            name = node.get_name()
            if name in seen:
                duplicates.add(name)
            seen.add(name)
        if duplicates:
            raise EcalcValidationException(
                f"Duplicate names: {duplicates}. Note that a DRIVE_TRAIN adds a unit named after each compressor or pump "
                f"on its shaft, which must differ from the names of sources and units."
            )

    @staticmethod
    def _yaml_output_types(yaml_energy_network: YamlEnergyNetwork) -> dict[str, type[Energy]]:
        output_types = {
            source.name: _ENERGY_CLASSES[SOURCE_OUTPUT_ENERGY[source.type]] for source in yaml_energy_network.sources
        }
        output_types.update(
            {
                unit.name: _ENERGY_CLASSES[OUTPUT_ENERGY[unit.type]]
                for unit in get_named_units(yaml_energy_network.units)
                if unit.type in OUTPUT_ENERGY
            }
        )
        return output_types

    @staticmethod
    @overload
    def _time_series(
        expression: ExpressionType,
        expression_evaluator: ExpressionEvaluator,
    ) -> TimeSeriesExpression: ...

    @staticmethod
    @overload
    def _time_series(
        expression: None,
        expression_evaluator: ExpressionEvaluator,
    ) -> None: ...

    @staticmethod
    def _time_series(
        expression: ExpressionType | None,
        expression_evaluator: ExpressionEvaluator,
    ) -> TimeSeriesExpression | None:
        if expression is None:
            return None
        return TimeSeriesExpression(expression=expression, expression_evaluator=expression_evaluator)

    def _power_demand(
        self,
        unit_name: str,
        load: ExpressionType | YamlLoadCurve,
        energy_type: type[Energy],
        resources: Mapping[str, Resource],
        expression_evaluator: ExpressionEvaluator,
    ) -> ExpressionDemand | CurveConsumerDemand:
        """Build a power demand from a LOAD expression or a LOAD curve lookup."""
        if isinstance(load, YamlLoadCurve):
            model = map_load_curve_model(unit_name=unit_name, curve=load.curve, resources=resources)
            return CurveConsumerDemand(
                energy_type=energy_type,
                model=model,
                variable=self._time_series(load.variable, expression_evaluator),
            )
        return ExpressionDemand(
            energy_type=energy_type,
            expression=self._time_series(load, expression_evaluator),
        )

    def _rate_demand(
        self,
        unit_name: str,
        rate: ExpressionType | YamlRateCurve,
        energy_type: type[Energy],
        resources: Mapping[str, Resource],
        expression_evaluator: ExpressionEvaluator,
    ) -> ExpressionDemand | CurveConsumerDemand:
        """Build a consumption demand from a RATE expression or a RATE curve lookup."""
        if isinstance(rate, YamlRateCurve):
            model = map_rate_curve_model(unit_name=unit_name, curve=rate.curve, resources=resources)
            return CurveConsumerDemand(
                energy_type=energy_type,
                model=model,
                variable=self._time_series(rate.variable, expression_evaluator),
            )
        return ExpressionDemand(
            energy_type=energy_type,
            expression=self._time_series(rate, expression_evaluator),
        )

    def _map_source(
        self,
        source: YamlEnergySource,
        energy_unit_id: EnergyUnitId,
        expression_evaluator: ExpressionEvaluator,
    ) -> tuple[TimeSeriesEnergyUnit, type[Energy] | None, type[Energy] | None]:
        capacity = (
            self._time_series(source.capacity, expression_evaluator)
            if isinstance(source, YamlElectricalSource)
            else None
        )
        match source.type:
            case YamlEnergySourceType.FUEL_GAS_SOURCE:
                energy_type = FuelGasRate
            case YamlEnergySourceType.ELECTRICAL_SOURCE:
                energy_type = ElectricalPower
            case YamlEnergySourceType.DIESEL_SOURCE:
                energy_type = DieselRate
        return (
            TimeSeriesSourceFactory(name=source.name, energy_unit_id=energy_unit_id, capacity=capacity),
            None,
            energy_type,
        )

    def _resolve_definitions[Unit: (YamlGeneratorSet, YamlGasTurbine, YamlDieselEngine)](self, unit: Unit) -> Unit:
        try:
            return expand_definitions(unit, definitions=self._definitions)
        except DefinitionReferenceError as e:
            raise EcalcValidationException(str(e)) from e

    def _map_model_events[ModelT](
        self,
        changes: Sequence[YamlGeneratorModelChange | YamlCombustionEngineModelChange],
        energy_unit_id: EnergyUnitId,
        map_model: Callable[[Any], ModelT],
    ) -> list[EnergyUnitModelEvent[ModelT]]:
        """Resolve a unit's CHANGES into dated model events, taking each date from TIMELINE.EVENTS."""
        return [
            EnergyUnitModelEvent(
                change_target=energy_unit_id,
                change_type=EnergyUnitEventChangeType(change.change_type.value),
                change_time=self._timeline_event_service.get_event_by_reference(change.ref).from_when,
                change_to=map_model(change.change_to),
            )
            for change in changes
        ]

    @staticmethod
    def _map_generator_model(
        unit: YamlGeneratorSet,
        resources: Mapping[str, Resource],
        lhv_lookup: LowerHeatingValueLookup,
        definition: DefinitionReference | YamlGeneratorDefinition | YamlGeneratorSetEngineDefinition,
    ) -> GeneratorSetFuelModel:
        definition = expect_resolved(
            definition, (YamlGeneratorDefinition, YamlGeneratorSetEngineDefinition), field="MODEL"
        )
        return map_generator_set_fuel_model(
            unit.name,
            definition,
            resources,
            source_lower_heating_value=lhv_lookup.for_source(unit.input),
            input_name=unit.input,
        )

    @staticmethod
    def _map_combustion_engine_model[ModelT: CombustionEngineFuelModel](
        unit: YamlGasTurbine | YamlDieselEngine,
        resources: Mapping[str, Resource],
        lhv_lookup: LowerHeatingValueLookup,
        model_class: type[ModelT],
        definition: DefinitionReference | YamlTurbineDefinition,
    ) -> ModelT:
        definition = expect_resolved(definition, YamlTurbineDefinition, field="MODEL")
        return map_combustion_engine_fuel_model(
            unit.name,
            definition,
            resources,
            source_lower_heating_value=lhv_lookup.for_source(unit.input),
            input_name=unit.input,
            model_class=model_class,
        )

    def _map_unit(
        self,
        unit: YamlNamedComponent,
        energy_unit_id: EnergyUnitId,
        node_ids_by_name: Mapping[str, EnergyUnitId],
        resources: Mapping[str, Resource],
        expression_evaluator: ExpressionEvaluator,
        output_types: Mapping[str, type[Energy]],
        lhv_lookup: LowerHeatingValueLookup,
        capacity_graph: CapacityGraph,
        genset_models: Mapping[str, tuple[GeneratorSetFuelModel, list[EnergyUnitModelEvent[GeneratorSetFuelModel]]]],
    ) -> tuple[TimeSeriesEnergyUnit, type[Energy] | None, type[Energy] | None]:
        match unit:
            case YamlGeneratorSet():
                fuel_model, model_events = genset_models[unit.name]
                input_energy_type = output_types[unit.input]
                return (
                    TimeSeriesGeneratorSetFactory(
                        name=unit.name,
                        energy_unit_id=energy_unit_id,
                        fuel_model=fuel_model,
                        input_energy_type=input_energy_type,
                        model_events=model_events,
                    ),
                    input_energy_type,
                    ElectricalPower,
                )
            case YamlGasTurbine():
                unit = self._resolve_definitions(unit)
                map_model = partial(self._map_combustion_engine_model, unit, resources, lhv_lookup, TurbineFuelModel)
                return (
                    TimeSeriesGasTurbineFactory(
                        name=unit.name,
                        energy_unit_id=energy_unit_id,
                        fuel_model=map_model(unit.model),
                        model_events=self._map_model_events(unit.changes, energy_unit_id, map_model),
                    ),
                    FuelGasRate,
                    MechanicalPower,
                )
            case YamlDieselEngine():
                unit = self._resolve_definitions(unit)
                map_model = partial(
                    self._map_combustion_engine_model, unit, resources, lhv_lookup, DieselEngineFuelModel
                )
                return (
                    TimeSeriesDieselEngineFactory(
                        name=unit.name,
                        energy_unit_id=energy_unit_id,
                        fuel_model=map_model(unit.model),
                        model_events=self._map_model_events(unit.changes, energy_unit_id, map_model),
                    ),
                    DieselRate,
                    MechanicalPower,
                )
            case YamlElectricalMotor():
                capacity = self._time_series(unit.capacity, expression_evaluator)
                efficiency = self._time_series(unit.efficiency, expression_evaluator)
                return (
                    TimeSeriesElectricalMotorFactory(
                        name=unit.name, energy_unit_id=energy_unit_id, capacity=capacity, efficiency=efficiency
                    ),
                    ElectricalPower,
                    MechanicalPower,
                )
            case YamlElectricalCable():
                capacity = self._time_series(unit.capacity, expression_evaluator)
                # YAML specifies transmission efficiency, but the domain models loss.
                loss_expression = f"1 {{-}} ({unit.efficiency})" if unit.efficiency is not None else None
                loss_fraction = self._time_series(loss_expression, expression_evaluator)
                return (
                    TimeSeriesElectricalCableFactory(
                        name=unit.name, energy_unit_id=energy_unit_id, capacity=capacity, loss_fraction=loss_fraction
                    ),
                    ElectricalPower,
                    ElectricalPower,
                )
            case YamlElectricalBus():
                dispatch_strategy, input_capacities = self._map_junction_inputs(unit, node_ids_by_name, capacity_graph)
                return (
                    TimeSeriesJunctionFactory(
                        name=unit.name,
                        energy_unit_id=energy_unit_id,
                        energy_type=ElectricalPower,
                        dispatch_strategy=dispatch_strategy,
                        input_capacities=input_capacities,
                    ),
                    ElectricalPower,
                    ElectricalPower,
                )
            case YamlElectricalConsumer():
                consumer = TimeSeriesConsumer(
                    name=unit.name,
                    energy_unit_id=energy_unit_id,
                    demand=self._power_demand(unit.name, unit.load, ElectricalPower, resources, expression_evaluator),
                )
                return consumer, consumer.get_input_energy_type(), None
            case YamlMechanicalConsumer():
                consumer = TimeSeriesConsumer(
                    name=unit.name,
                    energy_unit_id=energy_unit_id,
                    demand=self._power_demand(unit.name, unit.load, MechanicalPower, resources, expression_evaluator),
                )
                return consumer, consumer.get_input_energy_type(), None
            case YamlFuelGasConsumer():
                consumer = TimeSeriesConsumer(
                    name=unit.name,
                    energy_unit_id=energy_unit_id,
                    demand=self._rate_demand(unit.name, unit.rate, FuelGasRate, resources, expression_evaluator),
                )
                return consumer, consumer.get_input_energy_type(), None
            case YamlDieselConsumer():
                consumer = TimeSeriesConsumer(
                    name=unit.name,
                    energy_unit_id=energy_unit_id,
                    demand=self._rate_demand(unit.name, unit.rate, DieselRate, resources, expression_evaluator),
                )
                return consumer, consumer.get_input_energy_type(), None

    def _map_junction_inputs(
        self,
        junction: YamlJunctionBase,
        node_ids_by_name: Mapping[str, EnergyUnitId],
        capacity_graph: CapacityGraph,
    ) -> tuple[DispatchStrategy, dict[EnergyUnitId, Mapping[Period, float]]]:
        inputs = junction.get_inputs()
        # The declared order is the priority; the topology stores connections unordered.
        candidate_ids = tuple(node_ids_by_name[junction_input.name] for junction_input in inputs)
        input_capacities: dict[EnergyUnitId, Mapping[Period, float]] = {
            node_ids_by_name[name]: capacity
            for name, capacity in capacity_graph.for_bus_inputs(junction.name).items()
            if capacity is not None
        }
        return self._map_dispatch_strategy(junction, candidate_ids), input_capacities

    @staticmethod
    def _map_dispatch_strategy(
        junction: YamlJunctionBase,
        candidate_ids: tuple[EnergyUnitId, ...],
    ) -> DispatchStrategy:
        match junction.dispatch_strategy:
            case YamlDispatchStrategy.PRIORITY:
                return PriorityDispatch(order=candidate_ids)
            case YamlDispatchStrategy.EQUAL_SPLIT:
                raise InvalidEnergyNetworkInputError(
                    f"'{junction.name}': DISPATCH_STRATEGY {junction.dispatch_strategy} is not supported yet"
                )
