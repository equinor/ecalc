from __future__ import annotations

import math
from collections.abc import Mapping, Sequence
from dataclasses import dataclass
from typing import NamedTuple

import numpy as np
from scipy.optimize import linprog

from libecalc.common.time_utils import Period
from libecalc.common.variables import ExpressionEvaluator
from libecalc.energy.energy_units import ElectricalCable, ElectricalMotor
from libecalc.energy.errors import InvalidEnergyNetworkInputError
from libecalc.presentation.yaml.domain.energy.bus_sharing_validation import validate_no_implicit_sharing
from libecalc.presentation.yaml.domain.time_series_expression import TimeSeriesExpression
from libecalc.presentation.yaml.yaml_types.components.yaml_expression_type import YamlExpressionType
from libecalc.presentation.yaml.yaml_types.energy.yaml_energy_network import (
    YamlComponent,
    YamlElectricalCable,
    YamlElectricalMotor,
    YamlElectricalSource,
    YamlEnergySource,
    YamlGeneratorSet,
    YamlJunctionBase,
    YamlJunctionInput,
    get_named_units,
)

_SUPER_SOURCE = "\0super"


class CapacityGraph:
    """The *effective* capacity of every source, unit, and bus: the most it can actually deliver once every
    loss and upstream limit in the network is accounted for, worked out per period.

    Cables and motors lose some capacity to their EFFICIENCY, so this isn't just a matter of following the
    network and taking the smallest number along the way: it's solved as a small linear program instead, one
    per period, which also handles a network that splits and reconverges ("diamond" topologies) correctly,
    without double-counting anything.

    - SOURCE/GENERATOR_SET are roots fed directly from the super-source: fuel/diesel is assumed unconstrained,
      so a GENERATOR_SET's cap is its model-derived maximum power.
    - CABLE/MOTOR's CAPACITY bounds their output rather than their input, so it's applied after their
      EFFICIENCY loss.
    - A junction's (BUS) non-last inputs are capped at their own declared CAPACITY, matching
      `PriorityDispatch`'s runtime behaviour: only the last (spill) input is ever unconstrained.
      `for_bus_inputs` turns that same CAPACITY into a *marginal* dispatch hint for each non-last input.

    Nothing here raises when a declared value turns out to exceed what's upstream: declared CAPACITY is a
    rating of the equipment rather than an assertion about current supply, so the tighter value wins.
    """

    def __init__(
        self,
        sources: list[YamlEnergySource],
        units: list[YamlComponent],
        expression_evaluator: ExpressionEvaluator,
        genset_model_capacities: Mapping[str, dict[Period, float]],
    ) -> None:
        self._expression_evaluator = expression_evaluator
        self._periods = expression_evaluator.get_periods().periods
        self._units_by_name = {unit.name: unit for unit in get_named_units(units)}
        self._buses: dict[str, YamlJunctionBase] = {
            name: unit for name, unit in self._units_by_name.items() if isinstance(unit, YamlJunctionBase)
        }
        self._electrical_sources = {
            source.name: source for source in sources if isinstance(source, YamlElectricalSource)
        }
        self._edges = self._build_topology(genset_model_capacities)
        predecessors: dict[str, list[str]] = {}
        for edge in self._edges:
            predecessors.setdefault(edge.target, []).append(edge.source)
        # Resources whose sharing between unrelated buses would be ambiguous (`validate_no_implicit_sharing`).
        # Bus names are excluded: a non-last input's capacity belongs to the input, not the bus it targets.
        constrained_nodes = frozenset(
            edge.target for edge in self._edges if edge.capacity is not None and edge.target not in self._buses
        )
        self._resolved_buses: set[str] = set()
        validate_no_implicit_sharing(
            buses=self._buses,
            constrained_nodes=constrained_nodes,
            capacity_node=self._capacity_node,
            electrical_sources=self._electrical_sources,
            predecessors=predecessors,
        )

    def for_unit(self, name: str) -> Mapping[Period, float] | None:
        """The unit's own effective capacity: the most the network can actually deliver to it."""
        node = self._capacity_node(name)
        return None if node is None else self._effective_capacity(node)

    def for_bus_inputs(self, bus_name: str) -> dict[str, Mapping[Period, float] | None]:
        """The dispatch limit for each of a bus's inputs, in priority order. For every input but the last,
        that's whatever capacity is still left once every higher-priority input ahead of it has taken its
        own share. The last input gets `None` (unconstrained), since it always picks up whatever demand
        remains.

        Call this at most once per bus. Calling it twice would just give the same answer again, so this is
        only here to catch a caller mistake, like mapping the same bus twice.
        """
        if bus_name in self._resolved_buses:
            raise RuntimeError(f"for_bus_inputs already resolved for '{bus_name}'")
        self._resolved_buses.add(bus_name)

        junction_inputs = self._buses[bus_name].get_inputs()
        sink_node = f"{bus_name}\0dispatch"

        resolved: dict[str, Mapping[Period, float] | None] = {}
        same_bus_pinned: list[tuple[str, dict[Period, float]]] = []
        for index, junction_input in enumerate(junction_inputs):
            if index == len(junction_inputs) - 1:
                resolved[junction_input.name] = None
                continue
            upstream = self._capacity_node(junction_input.name)
            if upstream is None:
                # Every legal bus-input type is capacity-bearing, so this would mean an invalid network
                # slipped past schema validation.
                raise RuntimeError(f"Bus input '{junction_input.name}' has no capacity node")
            override = self._bus_input_capacity(junction_input)
            values = {
                period: self._marginal_capacity(upstream, override, same_bus_pinned, sink_node, period)
                for period in self._periods
            }
            resolved[junction_input.name] = _none_if_unbounded(values)
            same_bus_pinned.append((upstream, values))
        return resolved

    def _marginal_capacity(
        self,
        upstream: str,
        override: Mapping[Period, float] | None,
        pinned: Sequence[tuple[str, dict[Period, float]]],
        sink_node: str,
        period: Period,
    ) -> float:
        # An unconstrained higher-priority input absorbs all demand ahead of this one, so its marginal
        # capacity is 0: there's no finite value left to pin its edge at.
        if any(math.isinf(prior_values[period]) for _, prior_values in pinned):
            return 0.0
        pinned_edges = [
            _Edge(prior_upstream, sink_node, prior_values, pinned=True) for prior_upstream, prior_values in pinned
        ]
        candidate_edge = _Edge(upstream, sink_node, override)
        marginal = _solve_max_flow([*self._edges, *pinned_edges, candidate_edge], period, sink_node)
        return math.inf if math.isinf(marginal) else max(marginal, 0.0)

    def _bus_input_capacity(self, junction_input: YamlJunctionInput) -> dict[Period, float] | None:
        return _evaluate_non_negative_optional(
            junction_input.capacity, self._expression_evaluator, f"CAPACITY of bus input '{junction_input.name}'"
        )

    def _capacity_node(self, name: str) -> str | None:
        """`name`'s own capacity node, or `None` if it's not capacity-bearing (e.g. a consumer, gas turbine,
        or diesel engine; none of those get an edge in `_build_topology`).
        """
        if name in self._electrical_sources:
            return name
        unit = self._units_by_name.get(name)
        if isinstance(unit, YamlGeneratorSet | YamlElectricalCable | YamlElectricalMotor | YamlJunctionBase):
            return name
        return None

    def _build_topology(self, genset_model_capacities: Mapping[str, dict[Period, float]]) -> list[_Edge]:
        edges: list[_Edge] = []
        for name, source in self._electrical_sources.items():
            edges.append(
                _Edge(
                    _SUPER_SOURCE,
                    name,
                    _evaluate_non_negative_optional(
                        source.capacity, self._expression_evaluator, f"CAPACITY of '{name}'"
                    ),
                )
            )
        for name, unit in self._units_by_name.items():
            if isinstance(unit, YamlGeneratorSet):
                edges.append(_Edge(_SUPER_SOURCE, name, genset_model_capacities.get(name)))
            elif isinstance(unit, YamlElectricalCable | YamlElectricalMotor):
                edges.extend(self._cable_or_motor_edges(name, unit))
            elif isinstance(unit, YamlJunctionBase):
                edges.extend(self._bus_input_edges(name, unit))
        return edges

    def _cable_or_motor_edges(self, name: str, unit: YamlElectricalCable | YamlElectricalMotor) -> list[_Edge]:
        default_efficiency = (
            ElectricalMotor.DEFAULT_EFFICIENCY
            if isinstance(unit, YamlElectricalMotor)
            else 1.0 - ElectricalCable.DEFAULT_LOSS_FRACTION
        )
        efficiency_label = f"EFFICIENCY of '{name}'"
        gain = _validate_efficiency_range(
            _evaluate_non_negative_or_default(
                unit.efficiency, default_efficiency, self._expression_evaluator, efficiency_label
            ),
            efficiency_label,
        )
        pre_capacity_node = _pre_capacity_node(name)
        edges: list[_Edge] = []
        upstream_node = self._capacity_node(unit.input)
        if upstream_node is not None:
            edges.append(_Edge(upstream_node, pre_capacity_node, None, gain))
        edges.append(
            _Edge(
                pre_capacity_node,
                name,
                _evaluate_non_negative_optional(unit.capacity, self._expression_evaluator, f"CAPACITY of '{name}'"),
            )
        )
        return edges

    def _bus_input_edges(self, name: str, bus: YamlJunctionBase) -> list[_Edge]:
        inputs = bus.get_inputs()
        edges: list[_Edge] = []
        for index, junction_input in enumerate(inputs):
            upstream_node = self._capacity_node(junction_input.name)
            if upstream_node is None:
                continue
            capacity = None if index == len(inputs) - 1 else self._bus_input_capacity(junction_input)
            edges.append(_Edge(upstream_node, name, capacity))
        return edges

    def _effective_capacity(self, node: str) -> dict[Period, float] | None:
        result = {period: _solve_max_flow(self._edges, period, node) for period in self._periods}
        return _none_if_unbounded(result)


def _pre_capacity_node(name: str) -> str:
    r"""Pre-CAPACITY node for a cable/motor, between its EFFICIENCY-loss entry edge and its own output edge.
    Namespaced with `\0` so it can never collide with a name a user declares in YAML."""
    return f"{name}\0in"


# --- Max-flow LP engine: a generic, graph-agnostic solver for "max flow to `sink`, scaled by each edge's
# gain, with some edges optionally pinned to an exact value". `CapacityGraph` is the only caller, but nothing
# below this point knows about buses, cables, or CAPACITY/EFFICIENCY, only edges, gain, and pins.


@dataclass(frozen=True)
class _Edge:
    """`gain` is the fraction of inflow that reaches `target`: a plain `1.0` for every edge except a
    cable's/motor's EFFICIENCY-carrying entry edge."""

    source: str
    target: str
    capacity: Mapping[Period, float] | None
    gain: Mapping[Period, float] | float = 1.0
    pinned: bool = False


def _gain_at(gain: Mapping[Period, float] | float, period: Period) -> float:
    return gain[period] if isinstance(gain, Mapping) else gain


def _edge_bounds(edge: _Edge, period: Period) -> tuple[float, float | None]:
    if edge.pinned:
        assert edge.capacity is not None, "a pinned edge must declare the value it's pinned to"
        value = edge.capacity[period]
        return value, value
    return 0.0, None if edge.capacity is None else edge.capacity[period]


class _MaxFlowLP(NamedTuple):
    balance_nodes: list[str]
    a_eq: np.ndarray
    cost: np.ndarray
    bounds: list[tuple[float, float | None]]


def _max_flow_lp(edges: Sequence[_Edge], period: Period, sink: str) -> _MaxFlowLP:
    # Using dict.fromkeys instead of a set for a deterministic row order, independent of Python's string hashing.
    nodes = dict.fromkeys([_SUPER_SOURCE, sink, *(node for edge in edges for node in (edge.source, edge.target))])
    balance_nodes = [node for node in nodes if node not in (_SUPER_SOURCE, sink)]
    row_index = {node: i for i, node in enumerate(balance_nodes)}

    a_eq = np.zeros((len(balance_nodes), len(edges)))
    cost = np.zeros(len(edges))
    bounds: list[tuple[float, float | None]] = []
    for col, edge in enumerate(edges):
        gain = _gain_at(edge.gain, period)
        if edge.target in row_index:
            a_eq[row_index[edge.target], col] += gain
        if edge.source in row_index:
            a_eq[row_index[edge.source], col] -= 1.0
        if edge.target == sink and not edge.pinned:
            # Maximize inflow at sink == minimize its negative. Pinned edges are excluded: their flow is
            # already decided, so a marginal solve's one remaining free edge gets its flow directly, with
            # no floating-point-fragile "total minus already-pinned" subtraction.
            cost[col] -= gain
        bounds.append(_edge_bounds(edge, period))
    return _MaxFlowLP(balance_nodes, a_eq, cost, bounds)


def _solve_max_flow(edges: Sequence[_Edge], period: Period, sink: str) -> float:
    if len(edges) == 0:
        return 0.0

    lp = _max_flow_lp(edges, period, sink)
    result = linprog(
        lp.cost,
        A_eq=lp.a_eq if lp.balance_nodes else None,
        b_eq=np.zeros(len(lp.balance_nodes)) if lp.balance_nodes else None,
        bounds=lp.bounds,
        method="highs",
    )
    # unbounded: an unconstrained path to sink exists, and `_validate_efficiency_range` guarantees every
    # gain along it is positive, so it still diverges rather than decaying to a finite limit.
    if result.status == 3:
        return math.inf
    if result.status != 0 or result.fun is None:
        raise RuntimeError(f"Unexpected capacity LP status solving for '{sink}': {result.message}")
    return -result.fun


def _none_if_unbounded(values: Mapping[Period, float]) -> dict[Period, float] | None:
    return None if all(math.isinf(value) for value in values.values()) else dict(values)


def _validate_efficiency_range(values: Mapping[Period, float], description: str) -> dict[Period, float]:
    """Schema validation only range-checks a literal EFFICIENCY; a resolved expression value needs its own check."""
    for period, value in values.items():
        if not (0 < value <= 1):
            raise InvalidEnergyNetworkInputError(f"{description} must be in (0, 1], got {value} for period {period}")
    return dict(values)


def _validate_finite_non_negative(values: Mapping[Period, float], description: str) -> dict[Period, float]:
    for period, value in values.items():
        if not math.isfinite(value) or value < 0:
            raise InvalidEnergyNetworkInputError(
                f"{description} must be finite and non-negative, got {value} for period {period}"
            )
    return dict(values)


def _evaluate_non_negative(
    expression: YamlExpressionType, expression_evaluator: ExpressionEvaluator, description: str
) -> dict[Period, float]:
    values = TimeSeriesExpression(expression=expression, expression_evaluator=expression_evaluator).get_masked_items()
    return _validate_finite_non_negative(values, description)


def _evaluate_non_negative_optional(
    expression: YamlExpressionType | None, expression_evaluator: ExpressionEvaluator, description: str
) -> dict[Period, float] | None:
    return None if expression is None else _evaluate_non_negative(expression, expression_evaluator, description)


def _evaluate_non_negative_or_default(
    expression: YamlExpressionType | None, default: float, expression_evaluator: ExpressionEvaluator, description: str
) -> dict[Period, float]:
    if expression is None:
        return dict.fromkeys(expression_evaluator.get_periods().periods, default)
    return _evaluate_non_negative(expression, expression_evaluator, description)
