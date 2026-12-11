import math
from datetime import datetime

import pytest

from libecalc.common.time_utils import Period
from libecalc.energy.energy_units import ElectricalCable, ElectricalMotor
from libecalc.energy.errors import InvalidEnergyNetworkInputError
from libecalc.presentation.yaml.domain.energy.capacity_graph import CapacityGraph
from libecalc.presentation.yaml.yaml_types.energy.yaml_energy_network import (
    YamlElectricalBus,
    YamlElectricalCable,
    YamlElectricalConsumer,
    YamlElectricalMotor,
    YamlElectricalSource,
    YamlGeneratorSet,
)

PERIOD = Period(start=datetime(2020, 1, 1), end=datetime(2021, 1, 1))


def test_for_unit_with_an_omitted_motor_efficiency_matches_the_domain_units_own_default(expression_evaluator_factory):
    """capacity_graph's fallback for an omitted EFFICIENCY must match what ElectricalMotor actually applies at
    runtime (ElectricalMotor.DEFAULT_EFFICIENCY) rather than an independently hardcoded value."""
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[PERIOD])
    source = YamlElectricalSource.model_validate({"NAME": "genset", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 10})
    motor = YamlElectricalMotor.model_validate(
        {"NAME": "motor", "TYPE": "ELECTRICAL_MOTOR", "INPUT": "genset"}
    )  # EFFICIENCY omitted
    graph = CapacityGraph([source], [motor], expression_evaluator, genset_model_capacities={})

    capacity = graph.for_unit("motor")

    # genset's 10 MW arrives at the motor's output scaled by its default efficiency, below the raw 10 MW.
    assert capacity is not None
    assert capacity[PERIOD] == pytest.approx(10 * ElectricalMotor.DEFAULT_EFFICIENCY)


def test_for_unit_with_an_omitted_cable_efficiency_matches_the_domain_units_own_default(expression_evaluator_factory):
    """capacity_graph's fallback for an omitted EFFICIENCY must match what ElectricalCable actually applies at
    runtime (1.0 - ElectricalCable.DEFAULT_LOSS_FRACTION) rather than an independently hardcoded value."""
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[PERIOD])
    source = YamlElectricalSource.model_validate({"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 10})
    cable = YamlElectricalCable.model_validate(
        {"NAME": "cable", "TYPE": "ELECTRICAL_CABLE", "INPUT": "shore"}
    )  # EFFICIENCY omitted
    graph = CapacityGraph([source], [cable], expression_evaluator, genset_model_capacities={})

    capacity = graph.for_unit("cable")

    assert capacity is not None
    assert capacity[PERIOD] == pytest.approx(10 * (1.0 - ElectricalCable.DEFAULT_LOSS_FRACTION))


def test_for_unit_on_a_non_capacity_bearing_unit_is_none_not_zero(expression_evaluator_factory):
    """A consumer never gets an edge in the capacity graph, so `for_unit` must report `None` (unknown/not
    applicable) instead of silently claiming a 0.0 capacity for a node that was never built."""
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[PERIOD])
    source = YamlElectricalSource.model_validate({"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 10})
    consumer = YamlElectricalConsumer.model_validate(
        {"NAME": "load", "TYPE": "ELECTRICAL_CONSUMER", "INPUT": "shore", "LOAD": 5}
    )
    graph = CapacityGraph([source], [consumer], expression_evaluator, genset_model_capacities={})

    assert graph.for_unit("load") is None


def test_for_unit_cable_capacity_bounds_output_not_input(expression_evaluator_factory):
    """A cable's CAPACITY is an output rating: with CAPACITY 10 and EFFICIENCY 0.9 fed by an ample source, the
    cable must still be able to deliver the full 10 MW rather than 10 * 0.9 = 9 MW."""
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[PERIOD])
    source = YamlElectricalSource.model_validate({"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 100})
    cable = YamlElectricalCable.model_validate(
        {"NAME": "cable", "TYPE": "ELECTRICAL_CABLE", "INPUT": "shore", "CAPACITY": 10, "EFFICIENCY": 0.9}
    )
    graph = CapacityGraph([source], [cable], expression_evaluator, genset_model_capacities={})

    capacity = graph.for_unit("cable")

    assert capacity is not None
    assert capacity[PERIOD] == pytest.approx(10.0)


def test_for_bus_inputs_marginal_capacity_accounts_for_differing_gains(expression_evaluator_factory):
    """Two non-last inputs sharing one capacity-constrained source, with different EFFICIENCY, must never be
    credited with more than the source can actually supply once the higher-priority input is pinned at its own
    assigned value."""
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[PERIOD])
    source = YamlElectricalSource.model_validate({"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 10})
    cable_a = YamlElectricalCable.model_validate(
        {"NAME": "cable_a", "TYPE": "ELECTRICAL_CABLE", "INPUT": "shore", "EFFICIENCY": 0.8}
    )
    cable_b = YamlElectricalCable.model_validate(
        {"NAME": "cable_b", "TYPE": "ELECTRICAL_CABLE", "INPUT": "shore", "EFFICIENCY": 1.0}
    )
    wind = YamlElectricalSource.model_validate({"NAME": "wind", "TYPE": "ELECTRICAL_SOURCE"})
    bus = YamlElectricalBus.model_validate(
        {
            "NAME": "bus",
            "TYPE": "ELECTRICAL_BUS",
            "INPUT": ["cable_a", "cable_b", "wind"],
            "DISPATCH_STRATEGY": "PRIORITY",
        }
    )
    graph = CapacityGraph([source, wind], [cable_a, cable_b, bus], expression_evaluator, genset_model_capacities={})

    result = graph.for_bus_inputs("bus")

    # cable_a (priority 1) can take the full 10 MW from shore, delivering 8 MW (10 * 0.8). That already
    # exhausts shore's 10 MW capacity, so cable_b (priority 2) has nothing left, even though an independent
    # calculation would give it 2 MW.
    assert result["cable_a"] is not None
    assert result["cable_a"][PERIOD] == pytest.approx(8.0)
    assert result["cable_b"] is not None
    assert result["cable_b"][PERIOD] == pytest.approx(0.0)
    assert result["wind"] is None  # last input: always unconstrained (spill), per for_bus_inputs' contract


def test_for_bus_inputs_does_not_crash_when_an_unconstrained_input_precedes_another(expression_evaluator_factory):
    """An uncapped higher-priority input must not produce a NaN marginal capacity for a later non-last input:
    once one input is unconstrained, every subsequent non-last input's marginal capacity is 0.0, not NaN."""
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[PERIOD])
    unconstrained_source = YamlElectricalSource.model_validate({"NAME": "a_source", "TYPE": "ELECTRICAL_SOURCE"})
    other_source = YamlElectricalSource.model_validate({"NAME": "b_source", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 5})
    last_source = YamlElectricalSource.model_validate({"NAME": "c_source", "TYPE": "ELECTRICAL_SOURCE"})
    bus = YamlElectricalBus.model_validate(
        {
            "NAME": "bus",
            "TYPE": "ELECTRICAL_BUS",
            "INPUT": ["a_source", "b_source", "c_source"],
            "DISPATCH_STRATEGY": "PRIORITY",
        }
    )
    graph = CapacityGraph(
        [unconstrained_source, other_source, last_source], [bus], expression_evaluator, genset_model_capacities={}
    )

    result = graph.for_bus_inputs("bus")

    assert result["a_source"] is None  # unconstrained
    assert result["b_source"] is not None
    assert not math.isnan(result["b_source"][PERIOD])
    assert result["b_source"][PERIOD] == pytest.approx(0.0)
    assert result["c_source"] is None  # last input: always unconstrained (spill)


def test_rejects_a_constrained_source_shared_as_a_non_last_input_by_two_unrelated_buses(
    expression_evaluator_factory,
):
    """Two unrelated buses both treating the same constrained source as a non-last (priority) input is
    ambiguous: there's no way to tell how much of it belongs to each. So it's rejected at construction,
    instead of silently double-counted or arbitrarily split by resolution order."""
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[PERIOD])
    source = YamlElectricalSource.model_validate({"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 10})
    wind_a = YamlElectricalSource.model_validate({"NAME": "wind_a", "TYPE": "ELECTRICAL_SOURCE"})
    wind_b = YamlElectricalSource.model_validate({"NAME": "wind_b", "TYPE": "ELECTRICAL_SOURCE"})
    bus_main = YamlElectricalBus.model_validate(
        {"NAME": "bus_main", "TYPE": "ELECTRICAL_BUS", "INPUT": ["shore", "wind_a"], "DISPATCH_STRATEGY": "PRIORITY"}
    )
    bus_aux = YamlElectricalBus.model_validate(
        {"NAME": "bus_aux", "TYPE": "ELECTRICAL_BUS", "INPUT": ["shore", "wind_b"], "DISPATCH_STRATEGY": "PRIORITY"}
    )

    with pytest.raises(InvalidEnergyNetworkInputError, match="shore"):
        CapacityGraph([source, wind_a, wind_b], [bus_main, bus_aux], expression_evaluator, genset_model_capacities={})


def test_rejects_a_shared_genset_and_the_remedy_does_not_suggest_splitting_a_source(expression_evaluator_factory):
    """A genset's capacity comes from its model rather than a declared CAPACITY, so the "split it into separate
    sources" remedy (correct for a shared ELECTRICAL_SOURCE) doesn't apply. The message must say so."""
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[PERIOD])
    fuel = YamlElectricalSource.model_validate({"NAME": "fuel", "TYPE": "ELECTRICAL_SOURCE"})
    wind_a = YamlElectricalSource.model_validate({"NAME": "wind_a", "TYPE": "ELECTRICAL_SOURCE"})
    wind_b = YamlElectricalSource.model_validate({"NAME": "wind_b", "TYPE": "ELECTRICAL_SOURCE"})
    genset_model = {"TYPE": "POWER_TO_FUEL", "CURVE": {"POWER": [5, 10], "FUEL": [20000, 35000]}}
    genset = YamlGeneratorSet.model_validate(
        {"NAME": "genset", "TYPE": "GENERATOR_SET", "INPUT": "fuel", "MODEL": genset_model}
    )
    bus_main = YamlElectricalBus.model_validate(
        {"NAME": "bus_main", "TYPE": "ELECTRICAL_BUS", "INPUT": ["genset", "wind_a"], "DISPATCH_STRATEGY": "PRIORITY"}
    )
    bus_aux = YamlElectricalBus.model_validate(
        {"NAME": "bus_aux", "TYPE": "ELECTRICAL_BUS", "INPUT": ["genset", "wind_b"], "DISPATCH_STRATEGY": "PRIORITY"}
    )

    with pytest.raises(InvalidEnergyNetworkInputError) as exc_info:
        CapacityGraph(
            [fuel, wind_a, wind_b],
            [genset, bus_main, bus_aux],
            expression_evaluator,
            genset_model_capacities={"genset": dict.fromkeys([PERIOD], 10.0)},
        )
    message = str(exc_info.value)
    assert "genset" in message
    assert "split" not in message.lower() or "can't be split" in message


def test_allows_a_constrained_source_shared_only_as_a_last_spill_input_by_both_buses(expression_evaluator_factory):
    """Two buses that both only ever spill, unbounded, onto the same constrained source (i.e. it's their last
    input on both sides) create no ambiguous dispatch hint, since `for_bus_inputs` never computes one for a
    last input. So this is not rejected."""
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[PERIOD])
    source = YamlElectricalSource.model_validate({"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 10})
    wind_a = YamlElectricalSource.model_validate({"NAME": "wind_a", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 5})
    wind_b = YamlElectricalSource.model_validate({"NAME": "wind_b", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 5})
    bus_main = YamlElectricalBus.model_validate(
        {"NAME": "bus_main", "TYPE": "ELECTRICAL_BUS", "INPUT": ["wind_a", "shore"], "DISPATCH_STRATEGY": "PRIORITY"}
    )
    bus_aux = YamlElectricalBus.model_validate(
        {"NAME": "bus_aux", "TYPE": "ELECTRICAL_BUS", "INPUT": ["wind_b", "shore"], "DISPATCH_STRATEGY": "PRIORITY"}
    )

    CapacityGraph([source, wind_a, wind_b], [bus_main, bus_aux], expression_evaluator, genset_model_capacities={})


def test_allows_a_constrained_source_shared_by_an_ancestor_and_descendant_bus(expression_evaluator_factory):
    """A bus that is fed (directly or indirectly) by another bus is not 'unrelated' to it: its own input is
    already backed by the ancestor's resolved capacity, not by a second, independent claim on the same
    resource, so sharing the ancestor's upstream source is not ambiguous."""
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[PERIOD])
    source = YamlElectricalSource.model_validate({"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 10})
    wind = YamlElectricalSource.model_validate({"NAME": "wind", "TYPE": "ELECTRICAL_SOURCE"})
    upstream_bus = YamlElectricalBus.model_validate(
        {"NAME": "upstream_bus", "TYPE": "ELECTRICAL_BUS", "INPUT": ["shore", "wind"], "DISPATCH_STRATEGY": "PRIORITY"}
    )
    downstream_bus = YamlElectricalBus.model_validate(
        {
            "NAME": "downstream_bus",
            "TYPE": "ELECTRICAL_BUS",
            "INPUT": ["upstream_bus", "wind"],
            "DISPATCH_STRATEGY": "PRIORITY",
        }
    )

    CapacityGraph([source, wind], [upstream_bus, downstream_bus], expression_evaluator, genset_model_capacities={})


def test_rejects_a_constrained_source_shared_by_a_descendant_that_also_draws_on_it_directly(
    expression_evaluator_factory,
):
    """A descendant bus is only exempt for what it draws *through* its ancestor: if it also has its own,
    separate ("bypass") input straight to the same constrained resource, that's a second, independent claim
    on it, just as ambiguous as sharing between two unrelated buses."""
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[PERIOD])
    source = YamlElectricalSource.model_validate({"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 10})
    wind = YamlElectricalSource.model_validate({"NAME": "wind", "TYPE": "ELECTRICAL_SOURCE"})
    upstream_bus = YamlElectricalBus.model_validate(
        {"NAME": "upstream_bus", "TYPE": "ELECTRICAL_BUS", "INPUT": ["shore", "wind"], "DISPATCH_STRATEGY": "PRIORITY"}
    )
    downstream_bus = YamlElectricalBus.model_validate(
        {
            "NAME": "downstream_bus",
            "TYPE": "ELECTRICAL_BUS",
            "INPUT": ["shore", "upstream_bus"],
            "DISPATCH_STRATEGY": "PRIORITY",
        }
    )

    with pytest.raises(InvalidEnergyNetworkInputError, match="shore"):
        CapacityGraph([source, wind], [upstream_bus, downstream_bus], expression_evaluator, genset_model_capacities={})


def test_for_unit_caps_a_bus_at_its_non_last_inputs_declared_capacity(expression_evaluator_factory):
    """A bus's own effective capacity must respect a non-last input's declared bus-input CAPACITY even when
    it's tighter than that input's physical source capacity. This matches `PriorityDispatch.allocate`'s
    runtime behaviour (every non-last candidate is hard-capped at its own resolved `available`). Treating
    non-last inputs as physically uncapped here would overstate the bus's own deliverable total, and so
    overstate it to any further downstream bus that draws on this one."""
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[PERIOD])
    shore = YamlElectricalSource.model_validate({"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 100})
    wind = YamlElectricalSource.model_validate({"NAME": "wind", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 20})
    bus = YamlElectricalBus.model_validate(
        {
            "NAME": "bus",
            "TYPE": "ELECTRICAL_BUS",
            "INPUT": [{"NAME": "shore", "CAPACITY": 5}, "wind"],
            "DISPATCH_STRATEGY": "PRIORITY",
        }
    )
    graph = CapacityGraph([shore, wind], [bus], expression_evaluator, genset_model_capacities={})

    # shore (non-last) is capped at its declared bus-input CAPACITY of 5 rather than its own 100 MW source
    # rating; wind (last/spill) is uncapped at the bus-input level but still bounded by its own 20 MW source
    # rating. Total: 5 + 20 = 25.
    capacity = graph.for_unit("bus")
    assert capacity is not None
    assert capacity[PERIOD] == pytest.approx(25.0)


def test_for_unit_leaves_a_downstream_bus_uncapped_through_an_upstream_buss_last_input(expression_evaluator_factory):
    """The last (spill) input of a bus is never capped, in this graph or at runtime, so a downstream bus
    reaching an upstream bus only via its last input must not be constrained by any sibling input's CAPACITY."""
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[PERIOD])
    shore = YamlElectricalSource.model_validate({"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 5})
    wind = YamlElectricalSource.model_validate({"NAME": "wind", "TYPE": "ELECTRICAL_SOURCE"})
    upstream_bus = YamlElectricalBus.model_validate(
        {
            "NAME": "upstream_bus",
            "TYPE": "ELECTRICAL_BUS",
            "INPUT": [{"NAME": "shore", "CAPACITY": 5}, "wind"],
            "DISPATCH_STRATEGY": "PRIORITY",
        }
    )
    graph = CapacityGraph([shore, wind], [upstream_bus], expression_evaluator, genset_model_capacities={})

    # wind is unconstrained and is upstream_bus's last (spill) input, so upstream_bus's own effective
    # capacity is unconstrained too, despite shore's 5 MW cap.
    assert graph.for_unit("upstream_bus") is None


def test_rejects_an_out_of_range_efficiency_expression(expression_evaluator_factory):
    """A literal EFFICIENCY is range-checked by the YAML schema, but a resolved *expression* value bypasses
    that check. It must still be rejected here, or a 0 or >1 gain would silently break the capacity math."""
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[PERIOD])
    source = YamlElectricalSource.model_validate({"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 10})
    cable = YamlElectricalCable.model_validate(
        {"NAME": "cable", "TYPE": "ELECTRICAL_CABLE", "INPUT": "shore", "EFFICIENCY": "1.5 {+} 0"}
    )

    with pytest.raises(InvalidEnergyNetworkInputError, match="EFFICIENCY"):
        CapacityGraph([source], [cable], expression_evaluator, genset_model_capacities={})


def test_for_bus_inputs_marginal_capacity_is_exact_despite_a_vastly_larger_pinned_input(expression_evaluator_factory):
    """A non-last input's marginal capacity must not be corrupted by floating-point cancellation from
    subtracting a much larger, already-pinned sibling input back out of the same-period total."""
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[PERIOD])
    big_source = YamlElectricalSource.model_validate(
        {"NAME": "big_source", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 1_000_000_000.0}
    )
    small_source = YamlElectricalSource.model_validate(
        {"NAME": "small_source", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 0.1}
    )
    wind = YamlElectricalSource.model_validate({"NAME": "wind", "TYPE": "ELECTRICAL_SOURCE"})
    bus = YamlElectricalBus.model_validate(
        {
            "NAME": "bus",
            "TYPE": "ELECTRICAL_BUS",
            "INPUT": ["big_source", "small_source", "wind"],
            "DISPATCH_STRATEGY": "PRIORITY",
        }
    )
    graph = CapacityGraph([big_source, small_source, wind], [bus], expression_evaluator, genset_model_capacities={})

    result = graph.for_bus_inputs("bus")

    assert result["big_source"] is not None
    assert result["big_source"][PERIOD] == pytest.approx(1_000_000_000.0)
    assert result["small_source"] is not None
    assert result["small_source"][PERIOD] == pytest.approx(0.1)


def test_rejects_a_source_shared_only_through_a_common_ancestor_bus_and_names_the_bus(expression_evaluator_factory):
    """When two sibling buses share a constrained resource only because they both draw on the same common
    ancestor bus (neither references the resource directly), splitting the resource wouldn't fix anything,
    since both splits would still have to feed back into that same downstream bus. The remedy must name the
    shared bus instead of suggesting splitting the source."""
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[PERIOD])
    shore = YamlElectricalSource.model_validate({"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 10})
    wind_hub = YamlElectricalSource.model_validate({"NAME": "wind_hub", "TYPE": "ELECTRICAL_SOURCE"})
    wind_d = YamlElectricalSource.model_validate({"NAME": "wind_d", "TYPE": "ELECTRICAL_SOURCE"})
    wind_e = YamlElectricalSource.model_validate({"NAME": "wind_e", "TYPE": "ELECTRICAL_SOURCE"})
    hub_bus = YamlElectricalBus.model_validate(
        {"NAME": "hub_bus", "TYPE": "ELECTRICAL_BUS", "INPUT": ["shore", "wind_hub"], "DISPATCH_STRATEGY": "PRIORITY"}
    )
    bus_d = YamlElectricalBus.model_validate(
        {"NAME": "bus_d", "TYPE": "ELECTRICAL_BUS", "INPUT": ["hub_bus", "wind_d"], "DISPATCH_STRATEGY": "PRIORITY"}
    )
    bus_e = YamlElectricalBus.model_validate(
        {"NAME": "bus_e", "TYPE": "ELECTRICAL_BUS", "INPUT": ["hub_bus", "wind_e"], "DISPATCH_STRATEGY": "PRIORITY"}
    )

    with pytest.raises(InvalidEnergyNetworkInputError) as exc_info:
        CapacityGraph(
            [shore, wind_hub, wind_d, wind_e],
            [hub_bus, bus_d, bus_e],
            expression_evaluator,
            genset_model_capacities={},
        )
    message = str(exc_info.value)
    assert "hub_bus" in message
    assert "split" not in message.lower()


def test_for_bus_inputs_raises_if_called_twice_for_the_same_bus(expression_evaluator_factory):
    """Calling `for_bus_inputs` twice for the same bus is caller misuse; the guard raises even though the
    computation itself would be harmless to repeat."""
    expression_evaluator = expression_evaluator_factory.from_periods(periods=[PERIOD])
    source = YamlElectricalSource.model_validate({"NAME": "shore", "TYPE": "ELECTRICAL_SOURCE", "CAPACITY": 10})
    wind = YamlElectricalSource.model_validate({"NAME": "wind", "TYPE": "ELECTRICAL_SOURCE"})
    bus = YamlElectricalBus.model_validate(
        {"NAME": "bus", "TYPE": "ELECTRICAL_BUS", "INPUT": ["shore", "wind"], "DISPATCH_STRATEGY": "PRIORITY"}
    )
    graph = CapacityGraph([source, wind], [bus], expression_evaluator, genset_model_capacities={})

    graph.for_bus_inputs("bus")

    with pytest.raises(RuntimeError, match="'bus'"):
        graph.for_bus_inputs("bus")
