import abc
from collections import defaultdict
from collections.abc import Hashable, Iterable, Mapping
from dataclasses import dataclass
from typing import Generic, TypeVar

import networkx as nx

from libecalc.common.errors.ecalc_validation_error import EcalcValidationException
from libecalc.process.fluid_stream.fluid_service import FluidService
from libecalc.process.fluid_stream.fluid_stream import FluidStream
from libecalc.process.stream_distribution.stream_distribution import StreamDistribution


class HasExcessRate(abc.ABC):
    @abc.abstractmethod
    def get_excess_rate(self, inlet_stream: FluidStream) -> float: ...


T = TypeVar("T", bound=Hashable)


@dataclass
class Overflow(Generic[T]):
    from_id: T
    to_id: T


class CommonStreamDistribution(StreamDistribution, Generic[T]):
    def __init__(
        self,
        inlet_stream: FluidStream,
        items: Mapping[T, HasExcessRate],
        rate_fractions: list[float],
        overflows: list[Overflow[T]],
        fluid_service: FluidService,
    ):
        self._items = items
        self._rates = {
            item_id: inlet_stream.standard_rate_sm3_per_day * rate_fraction
            for item_id, rate_fraction in zip(items, rate_fractions, strict=True)
        }
        self._overflows = overflows
        self._inlet_stream = inlet_stream
        self._fluid_service = fluid_service
        self._adjusted: dict[T, float] | None = None
        self._overflow_graph: nx.DiGraph[T] = nx.DiGraph()
        for item_id in self._items.keys():
            self._overflow_graph.add_node(item_id)

        for overflow in self._overflows:
            self._overflow_graph.add_edge(overflow.from_id, overflow.to_id)

        if not nx.is_directed_acyclic_graph(self._overflow_graph):
            raise EcalcValidationException("Overflow can not be cyclic")

    def get_number_of_streams(self) -> int:
        return len(self._rates)

    def _get_sorted_items(self) -> Iterable[T]:
        return nx.topological_sort(self._overflow_graph)

    def _get_overflow_out(self, item_id: T) -> Overflow[T] | None:
        for overflow in self._overflows:
            if overflow.from_id == item_id:
                return overflow
        return None

    def _adjust_for_overflow(self) -> dict[T, float]:
        overflow_map: dict[T, list[float]] = defaultdict(list)
        adjusted_rates: dict[T, float] = {}
        for item_id in self._get_sorted_items():
            rate = self._rates[item_id]
            overflow = self._get_overflow_out(item_id)
            current_rate = rate + sum(overflow_map[item_id])
            if overflow is not None:
                item = self._items[item_id]
                stream = self._fluid_service.create_stream_from_standard_rate(
                    fluid_model=self._inlet_stream.fluid_model,
                    standard_rate_m3_per_day=current_rate,
                    temperature_kelvin=self._inlet_stream.temperature_kelvin,
                    pressure_bara=self._inlet_stream.pressure_bara,
                )
                excess_rate = item.get_excess_rate(stream)
                handled_rate = current_rate - excess_rate
                overflow_map[overflow.to_id].append(excess_rate)
                adjusted_rates[item_id] = handled_rate
            else:
                adjusted_rates[item_id] = current_rate
        return adjusted_rates

    def _get_adjusted(self) -> dict[T, float]:
        # Cached: probes each item's feasibility solver, needed by both get_streams() and get_active_item_ids().
        if self._adjusted is None:
            self._adjusted = self._adjust_for_overflow()
        return self._adjusted

    def get_streams(self) -> list[FluidStream]:
        rates = self._get_adjusted()
        streams = {
            item_id: self._fluid_service.create_stream_from_standard_rate(
                fluid_model=self._inlet_stream.fluid_model,
                standard_rate_m3_per_day=rate,
                temperature_kelvin=self._inlet_stream.temperature_kelvin,
                pressure_bara=self._inlet_stream.pressure_bara,
            )
            for item_id, rate in rates.items()
        }
        return [streams[item_id] for item_id in self._items]

    def get_active_item_ids(self) -> set[T]:
        """Item ids with a nonzero final rate under this setting, after overflow adjustment."""
        rates = self._get_adjusted()
        return {item_id for item_id in self._items if rates[item_id] > 0.0}
