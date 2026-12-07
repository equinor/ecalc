from __future__ import annotations

import itertools
from collections.abc import Callable, Collection, Mapping
from typing import NamedTuple

from libecalc.energy.errors import InvalidEnergyNetworkInputError
from libecalc.presentation.yaml.yaml_types.energy.yaml_energy_network import YamlJunctionBase


def validate_no_implicit_sharing(
    buses: Mapping[str, YamlJunctionBase],
    constrained_nodes: frozenset[str],
    capacity_node: Callable[[str], str | None],
    electrical_sources: Collection[str],
    predecessors: Mapping[str, list[str]],
) -> None:
    """Reject a network where two unrelated buses both draw on the same capacity-constrained source, cable,
    generator set, or motor: there's no way to tell how much of its capacity belongs to each. A bus's last
    (spill) input still counts, since an unbounded spill draw uses up the same real capacity as any other.
    """
    bus_reaches = {name: _bus_reach(bus, constrained_nodes, capacity_node, predecessors) for name, bus in buses.items()}

    for bus_a, bus_b in itertools.combinations(buses, 2):
        shared = _shared_constrained_nodes(
            bus_a, bus_b, bus_reaches, buses, constrained_nodes, capacity_node, predecessors
        )
        if shared:
            hub = _shared_hub_bus(bus_a, bus_b, shared, buses, predecessors)
            remedy = _remedy(hub, shared, electrical_sources)
            raise InvalidEnergyNetworkInputError(_implicit_sharing_message(bus_a, bus_b, shared, remedy))


def _shared_constrained_nodes(
    bus_a: str,
    bus_b: str,
    bus_reaches: Mapping[str, _BusReach],
    buses: Mapping[str, YamlJunctionBase],
    constrained_nodes: frozenset[str],
    capacity_node: Callable[[str], str | None],
    predecessors: Mapping[str, list[str]],
) -> frozenset[str]:
    """The capacity-constrained nodes `bus_a` and `bus_b` would ambiguously share. If `bus_a` feeds into
    `bus_b` (or vice versa), whatever the downstream bus draws through the upstream one is already accounted
    for in the upstream bus's own resolved capacity. Only a separate feed to the same node, bypassing the
    upstream bus, counts as sharing here.
    """

    def bypass_shared(descendant: str, ancestor: str) -> frozenset[str]:
        """What `descendant` shares with `ancestor` beyond what the ancestor's own capacity already covers:
        recompute what `descendant` draws on with `ancestor` left out of the network, and compare that
        against what `ancestor` draws on.
        """
        bypass = _bus_reach(buses[descendant], constrained_nodes, capacity_node, predecessors, excluding=ancestor)
        return bypass.ambiguous_overlap(bus_reaches[ancestor])

    if bus_b in _ancestors(predecessors, bus_a):
        return bypass_shared(bus_a, bus_b)
    if bus_a in _ancestors(predecessors, bus_b):
        return bypass_shared(bus_b, bus_a)
    return bus_reaches[bus_a].ambiguous_overlap(bus_reaches[bus_b])


def _shared_hub_bus(
    bus_a: str,
    bus_b: str,
    shared: frozenset[str],
    buses: Mapping[str, YamlJunctionBase],
    predecessors: Mapping[str, list[str]],
) -> str | None:
    """A single bus that both `bus_a` and `bus_b` draw through, which alone explains every node in `shared`.
    This is the real place to restructure: splitting a shared source wouldn't separate them, since both would
    still feed back into that same bus.
    """
    return next(
        (
            bus_name
            for bus_name in buses
            if bus_name not in (bus_a, bus_b)
            and bus_name in _ancestors(predecessors, bus_a)
            and bus_name in _ancestors(predecessors, bus_b)
            and shared <= _ancestors(predecessors, bus_name)
        ),
        None,
    )


def _remedy(hub: str | None, shared: frozenset[str], electrical_sources: Collection[str]) -> str:
    """The fix tailored to what `bus_a` and `bus_b` share: a declared CAPACITY can be split across two
    sources, but a genset's, cable's, or motor's own rating can't be split; the network has to be
    restructured so it only feeds one bus. A shared hub bus is a special case of that.
    """
    if hub is not None:
        return (
            f"restructure the network so the shared bus {hub!r} only feeds one of them, or make {hub!r} "
            "the last (spill) input on every bus that uses it"
        )

    sources_shared = sorted(n for n in shared if n in electrical_sources)
    other_shared = sorted(n for n in shared if n not in electrical_sources)

    remedies = []
    if sources_shared:
        noun = "source" if len(sources_shared) == 1 else "sources"
        remedies.append(f"split {sources_shared!r} into separate, independently-capped {noun}, one per bus")
    if other_shared:
        remedies.append(
            f"{other_shared!r} can't be split the same way: restructure the network so each feeds only one "
            "of the buses, or make it the last (spill) input on every bus that uses it"
        )
    return "; ".join(remedies)


def _implicit_sharing_message(bus_a: str, bus_b: str, shared: frozenset[str], remedy: str) -> str:
    """The `validate_no_implicit_sharing` error for a bus pair, given the remedy tailored to what they share."""
    resource = "resource" if len(shared) == 1 else "resources"
    pronoun = "its" if len(shared) == 1 else "their"
    return (
        f"Bus '{bus_a}' and bus '{bus_b}' both draw on the same capacity-constrained {resource} "
        f"{sorted(shared)!r}, which is ambiguous: there's no way to tell how much of {pronoun} capacity "
        f"belongs to each bus. Instead, {remedy}."
    )


def _ancestors(predecessors: Mapping[str, list[str]], name: str, excluding: str | None = None) -> frozenset[str]:
    """Every node upstream of `name`, optionally with one node left out of the network. Used to find what a
    bus still draws on once a particular upstream bus is taken out of the picture.
    """
    seen: set[str] = set()
    stack = [node for node in predecessors.get(name, ()) if node != excluding]
    while stack:
        node = stack.pop()
        if node in seen:
            continue
        seen.add(node)
        stack.extend(predecessor for predecessor in predecessors.get(node, ()) if predecessor != excluding)
    return frozenset(seen)


class _BusReach(NamedTuple):
    """The capacity-constrained nodes a bus draws on: through its non-last (priority) inputs, and through any
    input at all.
    """

    non_last: frozenset[str]
    any_reach: frozenset[str]

    def ambiguous_overlap(self, other: _BusReach) -> frozenset[str]:
        """Nodes both buses draw on, where at least one of them draws on it through a non-last (priority)
        input. If the only thing they'd share were an unbounded last (spill) input, that wouldn't be
        ambiguous to split.
        """
        return (self.non_last & other.any_reach) | (other.non_last & self.any_reach)


def _bus_reach(
    bus: YamlJunctionBase,
    constrained_nodes: frozenset[str],
    capacity_node: Callable[[str], str | None],
    predecessors: Mapping[str, list[str]],
    excluding: str | None = None,
) -> _BusReach:
    """Builds `bus`'s `_BusReach`. `excluding`, if given, is left out of the network first (see `_ancestors`)."""
    inputs = bus.get_inputs()
    non_last: set[str] = set()
    reach: set[str] = set()
    for index, junction_input in enumerate(inputs):
        upstream = capacity_node(junction_input.name)
        if upstream is None or upstream == excluding:
            continue
        upstream_reach = ({upstream} | _ancestors(predecessors, upstream, excluding)) & constrained_nodes
        reach |= upstream_reach
        if index != len(inputs) - 1:
            non_last |= upstream_reach
    return _BusReach(frozenset(non_last), frozenset(reach))
