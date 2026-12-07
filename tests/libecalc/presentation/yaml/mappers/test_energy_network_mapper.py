from datetime import datetime
from uuid import UUID

import pytest

from libecalc.common.time_utils import Period
from libecalc.ecalc_model.timeline_event import (
    TimelineEvent,
    TimelineEventNotFoundException,
    TimelineEventService,
    TimelineEventType,
)
from libecalc.energy.energy_network_simulation import EnergyNetworkSimulation
from libecalc.energy.energy_network_topology import EnergyConnection, EnergyConnectionId
from libecalc.energy.energy_types import DieselRate, ElectricalPower, FuelGasRate, MechanicalPower
from libecalc.energy.energy_unit import EnergyUnitId
from libecalc.presentation.yaml.domain.energy import TimeSeriesConsumer, TimeSeriesSourceFactory
from libecalc.presentation.yaml.yaml_types.energy.yaml_energy_network import YamlEnergyNetwork

TURBINE = {"TYPE": "LOAD_TO_EFFICIENCY", "CURVE": {"LOAD": [10, 20], "EFFICIENCY": [0.2, 0.3]}}
GENERATOR_SET_MODEL = {"TYPE": "POWER_TO_FUEL", "CURVE": {"POWER": [5, 10], "FUEL": [20000, 35000]}}


def test_gas_turbine_capacity_is_the_curve_maximum(energy_network_mapper_factory, expression_evaluator_factory, period):
    yaml_network = YamlEnergyNetwork.model_validate(
        {
            "SOURCES": [{"NAME": "fuel", "TYPE": "FUEL_GAS_SOURCE", "LOWER_HEATING_VALUE": 38}],
            "UNITS": [{"NAME": "turbine", "TYPE": "GAS_TURBINE", "INPUT": "fuel", "MODEL": TURBINE}],
        }
    )
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[period])

    topology, factories, _ = energy_network_mapper_factory().map_energy_network(yaml_network, expression_evaluator)

    (turbine,) = (factory for factory in factories if factory.get_name() == "turbine")
    gas_turbine = turbine.create(
        MechanicalPower(0), incoming_connections=topology.get_incoming_connections(turbine.get_id()), period=period
    )
    assert gas_turbine.get_capacity() == MechanicalPower(20)


def test_gas_turbine_does_not_accept_capacity():
    with pytest.raises(ValueError, match="CAPACITY"):
        YamlEnergyNetwork.model_validate(
            {
                "SOURCES": [{"NAME": "fuel", "TYPE": "FUEL_GAS_SOURCE"}],
                "UNITS": [{"NAME": "t", "TYPE": "GAS_TURBINE", "INPUT": "fuel", "CAPACITY": 5, "MODEL": TURBINE}],
            }
        )


def test_diesel_engine_capacity_is_the_curve_maximum(
    energy_network_mapper_factory, expression_evaluator_factory, period
):
    yaml_network = YamlEnergyNetwork.model_validate(
        {
            "SOURCES": [{"NAME": "diesel", "TYPE": "DIESEL_SOURCE", "LOWER_HEATING_VALUE": 35.8}],
            "UNITS": [{"NAME": "engine", "TYPE": "DIESEL_ENGINE", "INPUT": "diesel", "MODEL": TURBINE}],
        }
    )
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[period])

    topology, factories, _ = energy_network_mapper_factory().map_energy_network(yaml_network, expression_evaluator)

    (engine,) = (factory for factory in factories if factory.get_name() == "engine")
    diesel_engine = engine.create(
        MechanicalPower(0), incoming_connections=topology.get_incoming_connections(engine.get_id()), period=period
    )
    assert diesel_engine.get_capacity() == MechanicalPower(20)


def test_generator_set_capacity_is_the_curve_maximum(
    energy_network_mapper_factory, expression_evaluator_factory, period
):
    yaml_network = YamlEnergyNetwork.model_validate(
        {
            "SOURCES": [{"NAME": "fuel", "TYPE": "FUEL_GAS_SOURCE"}],
            "UNITS": [{"NAME": "genset", "TYPE": "GENERATOR_SET", "INPUT": "fuel", "MODEL": GENERATOR_SET_MODEL}],
        }
    )
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[period])

    topology, factories, _ = energy_network_mapper_factory().map_energy_network(yaml_network, expression_evaluator)

    (genset,) = (factory for factory in factories if factory.get_name() == "genset")
    generator_set = genset.create(
        ElectricalPower(0), incoming_connections=topology.get_incoming_connections(genset.get_id()), period=period
    )
    assert generator_set.get_capacity() == ElectricalPower(10)


def test_generator_set_input_energy_type_follows_connected_source(
    energy_network_mapper_factory, expression_evaluator_factory, period
):
    yaml_network = YamlEnergyNetwork.model_validate(
        {
            "SOURCES": [{"NAME": "diesel", "TYPE": "DIESEL_SOURCE"}],
            "UNITS": [{"NAME": "genset", "TYPE": "GENERATOR_SET", "INPUT": "diesel", "MODEL": GENERATOR_SET_MODEL}],
        }
    )
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[period])

    _, factories, _ = energy_network_mapper_factory().map_energy_network(yaml_network, expression_evaluator)

    (genset,) = (factory for factory in factories if factory.get_name() == "genset")
    assert genset.input_energy_type is DieselRate


def test_generator_set_does_not_accept_capacity():
    with pytest.raises(ValueError, match="CAPACITY"):
        YamlEnergyNetwork.model_validate(
            {
                "SOURCES": [{"NAME": "fuel", "TYPE": "FUEL_GAS_SOURCE"}],
                "UNITS": [
                    {"NAME": "g", "TYPE": "GENERATOR_SET", "INPUT": "fuel", "CAPACITY": 5, "MODEL": GENERATOR_SET_MODEL}
                ],
            }
        )


def test_generator_set_with_gas_turbine_composes_capacity_from_engine_and_efficiency(
    energy_network_mapper_factory, expression_evaluator_factory, period
):
    generator_efficiency = 0.9
    yaml_network = YamlEnergyNetwork.model_validate(
        {
            "SOURCES": [{"NAME": "fuel", "TYPE": "FUEL_GAS_SOURCE", "LOWER_HEATING_VALUE": 38}],
            "UNITS": [
                {
                    "NAME": "genset",
                    "TYPE": "GENERATOR_SET",
                    "INPUT": "fuel",
                    "MODEL": {
                        "TYPE": "GAS_TURBINE_DRIVEN",
                        "ENGINE": TURBINE,
                        "GENERATOR_EFFICIENCY": generator_efficiency,
                    },
                }
            ],
        }
    )
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[period])

    topology, factories, _ = energy_network_mapper_factory().map_energy_network(yaml_network, expression_evaluator)

    (genset,) = (factory for factory in factories if factory.get_name() == "genset")
    generator_set = genset.create(
        ElectricalPower(0), incoming_connections=topology.get_incoming_connections(genset.get_id()), period=period
    )
    assert generator_set.get_capacity() == ElectricalPower(20 * generator_efficiency)


def test_generator_set_with_diesel_engine_composes_capacity_from_engine_and_efficiency(
    energy_network_mapper_factory, expression_evaluator_factory, period
):
    generator_efficiency = 0.85
    yaml_network = YamlEnergyNetwork.model_validate(
        {
            "SOURCES": [{"NAME": "diesel", "TYPE": "DIESEL_SOURCE", "LOWER_HEATING_VALUE": 35.8}],
            "UNITS": [
                {
                    "NAME": "genset",
                    "TYPE": "GENERATOR_SET",
                    "INPUT": "diesel",
                    "MODEL": {
                        "TYPE": "DIESEL_ENGINE_DRIVEN",
                        "ENGINE": TURBINE,
                        "GENERATOR_EFFICIENCY": generator_efficiency,
                    },
                }
            ],
        }
    )
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[period])

    topology, factories, _ = energy_network_mapper_factory().map_energy_network(yaml_network, expression_evaluator)

    (genset,) = (factory for factory in factories if factory.get_name() == "genset")
    generator_set = genset.create(
        ElectricalPower(0), incoming_connections=topology.get_incoming_connections(genset.get_id()), period=period
    )
    assert generator_set.get_capacity() == ElectricalPower(20 * generator_efficiency)


def test_maps_sources_units_connections_and_expressions(
    energy_network_mapper_factory, expression_evaluator_factory, period
):
    yaml_network = YamlEnergyNetwork.model_validate(
        {
            "SOURCES": [
                {"NAME": "fuel", "TYPE": "FUEL_GAS_SOURCE", "LOWER_HEATING_VALUE": 38},
                {"NAME": "grid", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 20},
                {"NAME": "diesel", "TYPE": "DIESEL_SOURCE"},
                {"NAME": "backup_fuel", "TYPE": "FUEL_GAS_SOURCE"},
            ],
            "UNITS": [
                {"NAME": "genset", "TYPE": "GENERATOR_SET", "INPUT": "fuel", "MODEL": GENERATOR_SET_MODEL},
                {"NAME": "turbine", "TYPE": "GAS_TURBINE", "INPUT": "fuel", "MODEL": TURBINE},
                {"NAME": "motor", "TYPE": "ELECTRICAL_MOTOR", "INPUT": "genset", "CAPACITY": 5, "EFFICIENCY": 0.9},
                {"NAME": "cable", "TYPE": "ELECTRICAL_CABLE", "INPUT": "grid", "CAPACITY": 4, "EFFICIENCY": 0.96},
                {"NAME": "bus", "TYPE": "ELECTRICAL_BUS", "INPUT": ["cable", "grid"], "DISPATCH_STRATEGY": "PRIORITY"},
                {"NAME": "electrical_load", "TYPE": "ELECTRICAL_CONSUMER", "INPUT": "bus", "LOAD": 5},
                {"NAME": "mechanical_load", "TYPE": "MECHANICAL_CONSUMER", "INPUT": "motor", "LOAD": 2},
                {"NAME": "fuel_load", "TYPE": "FUEL_GAS_CONSUMER", "INPUT": "backup_fuel", "RATE": 10},
                {"NAME": "diesel_load", "TYPE": "DIESEL_CONSUMER", "INPUT": "diesel", "RATE": 20},
            ],
        }
    )

    expression_evaluator = expression_evaluator_factory.from_periods(periods=[period])
    topology, energy_unit_factories, consumers = energy_network_mapper_factory().map_energy_network(
        yaml_network, expression_evaluator
    )

    assert {connection.energy_type for connection in topology.get_connections()} == {
        DieselRate,
        ElectricalPower,
        FuelGasRate,
        MechanicalPower,
    }

    assert all(
        isinstance(factory, TimeSeriesSourceFactory)
        for factory in energy_unit_factories
        if factory.get_name() in {"fuel", "grid", "diesel", "backup_fuel"}
    )

    # Consumers are returned separately, not as factories.
    assert all(isinstance(consumer, TimeSeriesConsumer) for consumer in consumers)

    # Each consumer's input energy type is derived from its connection, per YAML consumer type.
    consumer_energy_types = {
        consumer.get_name(): next(
            connection.energy_type
            for connection in topology.get_connections()
            if connection.target_id == consumer.get_id()
        )
        for consumer in consumers
    }
    assert consumer_energy_types == {
        "electrical_load": ElectricalPower,
        "mechanical_load": MechanicalPower,
        "fuel_load": FuelGasRate,
        "diesel_load": DieselRate,
    }

    all_nodes = [*energy_unit_factories, *consumers]
    assert {node.get_id() for node in all_nodes} == set(topology.get_nodes())

    factories_by_name = {factory.get_name(): factory for factory in energy_unit_factories}

    expected_capacities = {
        "grid": 20,
        "motor": 5,
        "cable": 4,
    }
    for name, capacity in expected_capacities.items():
        assert factories_by_name[name].capacity.get_original_expression() == capacity

    # Consumer demand is a callable producing the appropriate Energy type per period.
    consumers_by_name = {consumer.get_name(): consumer for consumer in consumers}
    assert consumers_by_name["electrical_load"].get_demand(period) == ElectricalPower(5)
    assert consumers_by_name["mechanical_load"].get_demand(period) == MechanicalPower(2)
    assert consumers_by_name["fuel_load"].get_demand(period) == FuelGasRate(10)
    assert consumers_by_name["diesel_load"].get_demand(period) == DieselRate(20)

    # Efficiency and loss fraction are kept on the relevant factories.
    assert factories_by_name["motor"].efficiency.get_original_expression() == 0.9
    assert factories_by_name["cable"].loss_fraction.get_original_expression() == "1 {-} (0.96)"


def test_bus_input_falls_back_to_the_supplying_units_own_capacity(
    energy_network_mapper_factory, expression_evaluator_factory
):
    """A bus INPUT with no CAPACITY of its own should dispatch against the cable's own declared CAPACITY."""
    period = Period(start=datetime(2020, 1, 1), end=datetime(2021, 1, 1))
    second_period = Period(start=datetime(2021, 1, 1), end=datetime(2022, 1, 1))
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[period, second_period])
    yaml_network = YamlEnergyNetwork.model_validate(
        {
            "SOURCES": [
                {"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 20},
                {"NAME": "wind", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 100},
            ],
            "UNITS": [
                {"NAME": "cable", "TYPE": "ELECTRICAL_CABLE", "INPUT": "shore", "CAPACITY": 4, "EFFICIENCY": 1},
                {
                    "NAME": "bus",
                    "TYPE": "ELECTRICAL_BUS",
                    "INPUT": ["cable", "wind"],
                    "DISPATCH_STRATEGY": "PRIORITY",
                },
                {"NAME": "load", "TYPE": "ELECTRICAL_CONSUMER", "INPUT": "bus", "LOAD": 10},
            ],
        }
    )
    topology, energy_unit_factories, consumers = energy_network_mapper_factory().map_energy_network(
        yaml_network, expression_evaluator
    )
    simulation = EnergyNetworkSimulation(topology=topology, energy_unit_factories=energy_unit_factories)
    ids_by_name = {node.get_name(): node.get_id() for node in [*energy_unit_factories, *consumers]}
    (consumer,) = consumers
    (connection,) = topology.get_incoming_connections(consumer.get_id())
    result = simulation.run({connection.id: consumer.get_demand(period)}, period=period)

    def energy(source: str, target: str) -> float:
        return result.get_energy()[topology.get_connection(ids_by_name[source], ids_by_name[target]).id].value

    # cable's own 4 MW CAPACITY governs even though the bus INPUT declares none; the remaining 6 MW spills to wind.
    assert energy("cable", "bus") == pytest.approx(4)
    assert energy("wind", "bus") == pytest.approx(6)


def test_bus_input_capacity_override_above_the_supplying_units_own_capacity_is_clamped(
    energy_network_mapper_factory, expression_evaluator_factory
):
    period = Period(start=datetime(2020, 1, 1), end=datetime(2021, 1, 1))
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[period])
    yaml_network = YamlEnergyNetwork.model_validate(
        {
            "SOURCES": [
                {"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 20},
                {"NAME": "wind", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 100},
            ],
            "UNITS": [
                {"NAME": "cable", "TYPE": "ELECTRICAL_CABLE", "INPUT": "shore", "CAPACITY": 4, "EFFICIENCY": 1},
                {
                    "NAME": "bus",
                    "TYPE": "ELECTRICAL_BUS",
                    "INPUT": [{"NAME": "cable", "CAPACITY": 5}, "wind"],
                    "DISPATCH_STRATEGY": "PRIORITY",
                },
                {"NAME": "load", "TYPE": "ELECTRICAL_CONSUMER", "INPUT": "bus", "LOAD": 10},
            ],
        }
    )
    topology, energy_unit_factories, consumers = energy_network_mapper_factory().map_energy_network(
        yaml_network, expression_evaluator
    )
    simulation = EnergyNetworkSimulation(topology=topology, energy_unit_factories=energy_unit_factories)
    ids_by_name = {node.get_name(): node.get_id() for node in [*energy_unit_factories, *consumers]}
    (consumer,) = consumers
    (connection,) = topology.get_incoming_connections(consumer.get_id())
    result = simulation.run({connection.id: consumer.get_demand(period)}, period=period)

    def energy(source: str, target: str) -> float:
        return result.get_energy()[topology.get_connection(ids_by_name[source], ids_by_name[target]).id].value

    # the bus INPUT's CAPACITY override (5) is a rating that exceeds what the cable can actually deliver (4);
    # the tighter value wins, same as if no override had been declared at all.
    assert energy("cable", "bus") == pytest.approx(4)
    assert energy("wind", "bus") == pytest.approx(6)


def test_bus_effective_capacity_accounts_for_a_shared_upstream_bottleneck(
    energy_network_mapper_factory, expression_evaluator_factory
):
    """Two cables fed from the same source and reconverging on one bus must not have their capacities summed as
    if independent: the bus can still only draw as much as the shared source can deliver."""
    period = Period(start=datetime(2020, 1, 1), end=datetime(2021, 1, 1))
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[period])
    yaml_network = YamlEnergyNetwork.model_validate(
        {
            "SOURCES": [
                {"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 10},
                {"NAME": "wind", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 100},
            ],
            "UNITS": [
                {"NAME": "cable_a", "TYPE": "ELECTRICAL_CABLE", "INPUT": "shore", "EFFICIENCY": 1},
                {"NAME": "cable_b", "TYPE": "ELECTRICAL_CABLE", "INPUT": "shore", "EFFICIENCY": 1},
                {
                    "NAME": "bus1",
                    "TYPE": "ELECTRICAL_BUS",
                    "INPUT": ["cable_a", "cable_b"],
                    "DISPATCH_STRATEGY": "PRIORITY",
                },
                {
                    "NAME": "bus2",
                    "TYPE": "ELECTRICAL_BUS",
                    "INPUT": ["bus1", "wind"],
                    "DISPATCH_STRATEGY": "PRIORITY",
                },
                {"NAME": "load", "TYPE": "ELECTRICAL_CONSUMER", "INPUT": "bus2", "LOAD": 15},
            ],
        }
    )
    topology, energy_unit_factories, consumers = energy_network_mapper_factory().map_energy_network(
        yaml_network, expression_evaluator
    )
    simulation = EnergyNetworkSimulation(topology=topology, energy_unit_factories=energy_unit_factories)
    ids_by_name = {node.get_name(): node.get_id() for node in [*energy_unit_factories, *consumers]}
    (consumer,) = consumers
    (connection,) = topology.get_incoming_connections(consumer.get_id())
    result = simulation.run({connection.id: consumer.get_demand(period)}, period=period)

    def energy(source: str, target: str) -> float:
        return result.get_energy()[topology.get_connection(ids_by_name[source], ids_by_name[target]).id].value

    # bus1's effective capacity (as seen by bus2) is bottlenecked by shore's 10 MW rather than cable_a's and
    # cable_b's individually-unconstrained capacities summed to 20 MW; the remaining 5 MW of the 15 MW demand
    # spills to wind.
    assert energy("bus1", "bus2") == pytest.approx(10)
    assert energy("wind", "bus2") == pytest.approx(5)


def test_bus_input_capacity_accounts_for_cable_transmission_loss(
    energy_network_mapper_factory, expression_evaluator_factory
):
    """A lossy cable's effective capacity is the upstream source's capacity scaled by its EFFICIENCY rather than
    the raw upstream capacity."""
    period = Period(start=datetime(2020, 1, 1), end=datetime(2021, 1, 1))
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[period])
    yaml_network = YamlEnergyNetwork.model_validate(
        {
            "SOURCES": [
                {"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 10},
                {"NAME": "wind", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 100},
            ],
            "UNITS": [
                {"NAME": "cable", "TYPE": "ELECTRICAL_CABLE", "INPUT": "shore", "EFFICIENCY": 0.5},
                {
                    "NAME": "bus",
                    "TYPE": "ELECTRICAL_BUS",
                    "INPUT": ["cable", "wind"],
                    "DISPATCH_STRATEGY": "PRIORITY",
                },
                {"NAME": "load", "TYPE": "ELECTRICAL_CONSUMER", "INPUT": "bus", "LOAD": 10},
            ],
        }
    )
    topology, energy_unit_factories, consumers = energy_network_mapper_factory().map_energy_network(
        yaml_network, expression_evaluator
    )
    simulation = EnergyNetworkSimulation(topology=topology, energy_unit_factories=energy_unit_factories)
    ids_by_name = {node.get_name(): node.get_id() for node in [*energy_unit_factories, *consumers]}
    (consumer,) = consumers
    (connection,) = topology.get_incoming_connections(consumer.get_id())
    result = simulation.run({connection.id: consumer.get_demand(period)}, period=period)

    def energy(source: str, target: str) -> float:
        return result.get_energy()[topology.get_connection(ids_by_name[source], ids_by_name[target]).id].value

    # shore's 10 MW arrives at the cable's output scaled by the 0.5 EFFICIENCY, i.e. 5 MW; the remaining
    # 5 MW of the 10 MW demand spills to wind.
    assert energy("cable", "bus") == pytest.approx(5)
    assert energy("wind", "bus") == pytest.approx(5)


def test_bus_input_capacity_override_below_the_supplying_units_own_capacity_is_a_real_cap(
    energy_network_mapper_factory, expression_evaluator_factory
):
    """A bus INPUT CAPACITY override tighter than what the supplying unit could otherwise deliver is a real
    dispatch cap. It's not merely clamped against the physical maximum."""
    period = Period(start=datetime(2020, 1, 1), end=datetime(2021, 1, 1))
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[period])
    yaml_network = YamlEnergyNetwork.model_validate(
        {
            "SOURCES": [
                {"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 20},
                {"NAME": "wind", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 100},
            ],
            "UNITS": [
                {"NAME": "cable", "TYPE": "ELECTRICAL_CABLE", "INPUT": "shore", "CAPACITY": 10, "EFFICIENCY": 1},
                {
                    "NAME": "bus",
                    "TYPE": "ELECTRICAL_BUS",
                    "INPUT": [{"NAME": "cable", "CAPACITY": 3}, "wind"],
                    "DISPATCH_STRATEGY": "PRIORITY",
                },
                {"NAME": "load", "TYPE": "ELECTRICAL_CONSUMER", "INPUT": "bus", "LOAD": 10},
            ],
        }
    )
    topology, energy_unit_factories, consumers = energy_network_mapper_factory().map_energy_network(
        yaml_network, expression_evaluator
    )
    simulation = EnergyNetworkSimulation(topology=topology, energy_unit_factories=energy_unit_factories)
    ids_by_name = {node.get_name(): node.get_id() for node in [*energy_unit_factories, *consumers]}
    (consumer,) = consumers
    (connection,) = topology.get_incoming_connections(consumer.get_id())
    result = simulation.run({connection.id: consumer.get_demand(period)}, period=period)

    def energy(source: str, target: str) -> float:
        return result.get_energy()[topology.get_connection(ids_by_name[source], ids_by_name[target]).id].value

    # cable could physically deliver 10 MW, but the bus INPUT's override of 3 MW is a real cap on the non-last
    # input; the remaining 7 MW of the 10 MW demand spills to wind.
    assert energy("cable", "bus") == pytest.approx(3)
    assert energy("wind", "bus") == pytest.approx(7)


def test_last_bus_input_capacity_override_does_not_limit_actual_dispatch(
    energy_network_mapper_factory, expression_evaluator_factory
):
    """The last bus INPUT in priority order always receives whatever demand is left over, regardless of its own
    declared CAPACITY override or physical capacity: PriorityDispatch.allocate gives it the full remainder."""
    period = Period(start=datetime(2020, 1, 1), end=datetime(2021, 1, 1))
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[period])
    yaml_network = YamlEnergyNetwork.model_validate(
        {
            "SOURCES": [
                {"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 20},
                {"NAME": "wind", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 100},
            ],
            "UNITS": [
                {"NAME": "cable", "TYPE": "ELECTRICAL_CABLE", "INPUT": "shore", "EFFICIENCY": 1},
                {
                    "NAME": "bus",
                    "TYPE": "ELECTRICAL_BUS",
                    "INPUT": [{"NAME": "wind", "CAPACITY": 2}, {"NAME": "cable", "CAPACITY": 1}],
                    "DISPATCH_STRATEGY": "PRIORITY",
                },
                {"NAME": "load", "TYPE": "ELECTRICAL_CONSUMER", "INPUT": "bus", "LOAD": 5},
            ],
        }
    )
    topology, energy_unit_factories, consumers = energy_network_mapper_factory().map_energy_network(
        yaml_network, expression_evaluator
    )
    simulation = EnergyNetworkSimulation(topology=topology, energy_unit_factories=energy_unit_factories)
    ids_by_name = {node.get_name(): node.get_id() for node in [*energy_unit_factories, *consumers]}
    (consumer,) = consumers
    (connection,) = topology.get_incoming_connections(consumer.get_id())
    result = simulation.run({connection.id: consumer.get_demand(period)}, period=period)

    def energy(source: str, target: str) -> float:
        return result.get_energy()[topology.get_connection(ids_by_name[source], ids_by_name[target]).id].value

    # wind (non-last) is capped at its 2 MW override; cable (last) declares an override of only 1 MW, but since it
    # is last in priority order it still receives the full 3 MW remainder rather than just 1 MW.
    assert energy("wind", "bus") == pytest.approx(2)
    assert energy("cable", "bus") == pytest.approx(3)


def test_non_last_bus_inputs_sharing_an_upstream_bottleneck_split_correctly(
    energy_network_mapper_factory, expression_evaluator_factory
):
    """Two non-last bus INPUTs fed from the same upstream source must have their dispatch limits computed
    sequentially (marginal to priority order) rather than independently, or both could report the full shared
    capacity and dispatch would over-draw the shared source."""
    period = Period(start=datetime(2020, 1, 1), end=datetime(2021, 1, 1))
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[period])
    yaml_network = YamlEnergyNetwork.model_validate(
        {
            "SOURCES": [
                {"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 10},
                {"NAME": "wind", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 100},
            ],
            "UNITS": [
                {"NAME": "cable_a", "TYPE": "ELECTRICAL_CABLE", "INPUT": "shore", "EFFICIENCY": 1},
                {"NAME": "cable_b", "TYPE": "ELECTRICAL_CABLE", "INPUT": "shore", "EFFICIENCY": 1},
                {
                    "NAME": "bus",
                    "TYPE": "ELECTRICAL_BUS",
                    "INPUT": [{"NAME": "cable_a", "CAPACITY": 6}, "cable_b", "wind"],
                    "DISPATCH_STRATEGY": "PRIORITY",
                },
                {"NAME": "load", "TYPE": "ELECTRICAL_CONSUMER", "INPUT": "bus", "LOAD": 15},
            ],
        }
    )
    topology, energy_unit_factories, consumers = energy_network_mapper_factory().map_energy_network(
        yaml_network, expression_evaluator
    )
    simulation = EnergyNetworkSimulation(topology=topology, energy_unit_factories=energy_unit_factories)
    ids_by_name = {node.get_name(): node.get_id() for node in [*energy_unit_factories, *consumers]}
    (consumer,) = consumers
    (connection,) = topology.get_incoming_connections(consumer.get_id())
    result = simulation.run({connection.id: consumer.get_demand(period)}, period=period)

    def energy(source: str, target: str) -> float:
        return result.get_energy()[topology.get_connection(ids_by_name[source], ids_by_name[target]).id].value

    # cable_a (priority 1) claims its 6 MW override first; cable_b (priority 2) can only draw what's left of the
    # shared 10 MW shore capacity, i.e. 4 MW rather than another independent 10 MW; wind (last) takes the
    # remaining 5 MW.
    assert energy("cable_a", "bus") == pytest.approx(6)
    assert energy("cable_b", "bus") == pytest.approx(4)
    assert energy("wind", "bus") == pytest.approx(5)


SHORE_AND_WIND = {
    "SOURCES": [
        {"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 20},
        {"NAME": "wind", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 4.4},
    ],
    "UNITS": [
        {"NAME": "load", "TYPE": "ELECTRICAL_CONSUMER", "INPUT": "bus", "LOAD": "SIM1;LOAD"},
        {
            "NAME": "bus",
            "TYPE": "ELECTRICAL_BUS",
            "INPUT": [{"NAME": "cable", "CAPACITY": "SIM1;CABLE_AT_BUS"}, "wind"],
            "DISPATCH_STRATEGY": "PRIORITY",
        },
        {"NAME": "cable", "TYPE": "ELECTRICAL_CABLE", "INPUT": "shore", "EFFICIENCY": 0.97},
    ],
}


class TestMappedNetworkSimulation:
    def test_dispatches_each_period_with_that_periods_input_capacity(
        self, expression_evaluator_factory, energy_network_mapper_factory
    ):
        """Declaration order must not affect priority or per-period dispatch limits."""
        first_period = Period(start=datetime(2020, 1, 1), end=datetime(2021, 1, 1))
        second_period = Period(start=datetime(2021, 1, 1), end=datetime(2022, 1, 1))
        expression_evaluator = expression_evaluator_factory.from_periods(
            periods=[first_period, second_period],
            variables={"SIM1;LOAD": [22, 20], "SIM1;CABLE_AT_BUS": [19.4, 15]},
        )
        topology, energy_unit_factories, consumers = energy_network_mapper_factory().map_energy_network(
            YamlEnergyNetwork.model_validate(SHORE_AND_WIND), expression_evaluator
        )
        simulation = EnergyNetworkSimulation(topology=topology, energy_unit_factories=energy_unit_factories)
        ids_by_name = {node.get_name(): node.get_id() for node in [*energy_unit_factories, *consumers]}

        def run(period: Period):
            connection_demands = {}
            for consumer in consumers:
                (connection,) = topology.get_incoming_connections(consumer.get_id())
                demand = consumer.get_demand(period)
                assert demand is not None
                connection_demands[connection.id] = demand
            return simulation.run(connection_demands, period=period)

        def energy(network, source: str, target: str) -> float:
            return network.get_energy()[topology.get_connection(ids_by_name[source], ids_by_name[target]).id].value

        first = run(first_period)
        second = run(second_period)

        # 19.4 MW at the bus is what 20 MW from shore delivers through the 97 % cable, so nothing is overloaded.
        assert energy(first, "cable", "bus") == pytest.approx(19.4)
        assert energy(first, "wind", "bus") == pytest.approx(2.6)
        assert energy(first, "shore", "cable") == pytest.approx(20)
        assert not first.get_capacity_failures()

        # A lower limit at the bus moves demand onto wind, which is then over its own 4.4 MW rating.
        assert energy(second, "cable", "bus") == pytest.approx(15)
        assert energy(second, "wind", "bus") == pytest.approx(5)
        assert set(second.get_capacity_failures()) == {ids_by_name["wind"]}


GENERATOR_SET_MODEL_AFTER_UPGRADE = {"TYPE": "POWER_TO_FUEL", "CURVE": {"POWER": [5, 10], "FUEL": [10000, 20000]}}

FIRST_YEAR = Period(start=datetime(2020, 1, 1), end=datetime(2021, 1, 1))
SECOND_YEAR = Period(start=datetime(2021, 1, 1), end=datetime(2022, 1, 1))


class TestGeneratorSetModelEvents:
    @staticmethod
    def _upgrade_event() -> TimelineEvent:
        return TimelineEvent(
            reference="upgrade",
            title="Generator upgrade",
            type=TimelineEventType.ENERGY_EFFICIENCY_MEASURE,
            from_when=SECOND_YEAR.start,
            description=None,
        )

    @staticmethod
    def _network() -> YamlEnergyNetwork:
        return YamlEnergyNetwork.model_validate(
            {
                "SOURCES": [{"NAME": "fuel", "TYPE": "FUEL_GAS_SOURCE"}],
                "UNITS": [
                    {
                        "NAME": "genset",
                        "TYPE": "GENERATOR_SET",
                        "INPUT": "fuel",
                        "MODEL": GENERATOR_SET_MODEL,
                        "CHANGES": [{"CHANGE_TO": GENERATOR_SET_MODEL_AFTER_UPGRADE, "REF": "upgrade"}],
                    }
                ],
            }
        )

    def test_events_select_the_active_fuel_model_per_period(
        self, energy_network_mapper_factory, expression_evaluator_factory
    ):
        service = TimelineEventService(timeline_events=[self._upgrade_event()])
        expression_evaluator = expression_evaluator_factory.from_periods(periods=[FIRST_YEAR, SECOND_YEAR])

        _, factories, _ = energy_network_mapper_factory(timeline_event_service=service).map_energy_network(
            self._network(), expression_evaluator
        )

        (genset,) = (factory for factory in factories if factory.get_name() == "genset")
        connection = EnergyConnection(
            id=EnergyConnectionId(UUID(int=1)),
            source_id=EnergyUnitId(UUID(int=2)),
            target_id=genset.get_id(),
            energy_type=FuelGasRate,
        )

        first = genset.create(ElectricalPower(5), incoming_connections=(connection,), period=FIRST_YEAR)
        second = genset.create(ElectricalPower(5), incoming_connections=(connection,), period=SECOND_YEAR)

        assert first.get_input_energies()[connection.id] == FuelGasRate(20000)
        assert second.get_input_energies()[connection.id] == FuelGasRate(10000)

    def test_unknown_event_reference_is_rejected(self, energy_network_mapper_factory, expression_evaluator_factory):
        service = TimelineEventService(timeline_events=[])
        expression_evaluator = expression_evaluator_factory.from_periods(periods=[FIRST_YEAR, SECOND_YEAR])

        with pytest.raises(TimelineEventNotFoundException, match="upgrade"):
            energy_network_mapper_factory(timeline_event_service=service).map_energy_network(
                self._network(), expression_evaluator
            )


# Doubles every efficiency of TURBINE, so the same load burns half the fuel.
TURBINE_AFTER_UPGRADE = {"TYPE": "LOAD_TO_EFFICIENCY", "CURVE": {"LOAD": [10, 20], "EFFICIENCY": [0.4, 0.6]}}

COMBUSTION_ENGINES = [
    pytest.param("GAS_TURBINE", "FUEL_GAS_SOURCE", FuelGasRate, id="gas turbine"),
    pytest.param("DIESEL_ENGINE", "DIESEL_SOURCE", DieselRate, id="diesel engine"),
]


@pytest.mark.parametrize(("unit_type", "source_type", "input_energy_type"), COMBUSTION_ENGINES)
class TestCombustionEngineModelEvents:
    @staticmethod
    def _upgrade_event() -> TimelineEvent:
        return TimelineEvent(
            reference="upgrade",
            title="Engine upgrade",
            type=TimelineEventType.ENERGY_EFFICIENCY_MEASURE,
            from_when=SECOND_YEAR.start,
            description=None,
        )

    @staticmethod
    def _network(unit_type: str, source_type: str) -> YamlEnergyNetwork:
        return YamlEnergyNetwork.model_validate(
            {
                "SOURCES": [{"NAME": "fuel", "TYPE": source_type, "LOWER_HEATING_VALUE": 38}],
                "UNITS": [
                    {
                        "NAME": "engine",
                        "TYPE": unit_type,
                        "INPUT": "fuel",
                        "MODEL": TURBINE,
                        "CHANGES": [{"CHANGE_TO": TURBINE_AFTER_UPGRADE, "REF": "upgrade"}],
                    }
                ],
            }
        )

    def test_events_select_the_active_fuel_model_per_period(
        self, energy_network_mapper_factory, expression_evaluator_factory, unit_type, source_type, input_energy_type
    ):
        service = TimelineEventService(timeline_events=[self._upgrade_event()])
        expression_evaluator = expression_evaluator_factory.from_periods(periods=[FIRST_YEAR, SECOND_YEAR])

        _, factories, _ = energy_network_mapper_factory(timeline_event_service=service).map_energy_network(
            self._network(unit_type, source_type), expression_evaluator
        )

        (engine_factory,) = (factory for factory in factories if factory.get_name() == "engine")
        connection = EnergyConnection(
            id=EnergyConnectionId(UUID(int=1)),
            source_id=EnergyUnitId(UUID(int=2)),
            target_id=engine_factory.get_id(),
            energy_type=input_energy_type,
        )

        engine = engine_factory.create(MechanicalPower(20), incoming_connections=(connection,), period=FIRST_YEAR)
        engine_upgraded = engine_factory.create(
            MechanicalPower(20), incoming_connections=(connection,), period=SECOND_YEAR
        )

        fuel = engine.get_input_energies()[connection.id].value
        fuel_upgraded = engine_upgraded.get_input_energies()[connection.id].value
        assert fuel_upgraded == pytest.approx(fuel / 2)
