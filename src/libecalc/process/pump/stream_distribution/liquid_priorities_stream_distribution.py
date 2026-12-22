import abc
from collections.abc import Hashable, Mapping, Sequence

from libecalc.process.pump.exceptions import (
    MissingStreamDistributionException,
    StreamDistributionItemMismatchException,
)
from libecalc.process.pump.liquid_stream import LiquidStream
from libecalc.process.pump.stream_distribution.liquid_stream_distribution import LiquidStreamDistribution


class HasLiquidValidity(abc.ABC):
    @abc.abstractmethod
    def is_valid(self, inlet_stream: LiquidStream) -> bool: ...


class LiquidPrioritiesStreamDistribution[T: Hashable](LiquidStreamDistribution[T]):
    """The first stream distribution under which every item is valid, else the last one."""

    def __init__(
        self, stream_distributions: Sequence[LiquidStreamDistribution[T]], items: Mapping[T, HasLiquidValidity]
    ):
        if not stream_distributions:
            raise MissingStreamDistributionException()
        for index, stream_distribution in enumerate(stream_distributions):
            if set(stream_distribution.get_streams()) != set(items):
                raise StreamDistributionItemMismatchException(index)
        self._stream_distributions = tuple(stream_distributions)
        self._items = dict(items)

    def get_streams(self) -> dict[T, LiquidStream]:
        _, streams = self.select()
        return streams

    def select(self) -> tuple[int, dict[T, LiquidStream]]:
        """The index of the selected stream distribution and its streams."""
        *preferred, last = self._stream_distributions
        for index, stream_distribution in enumerate(preferred):
            streams = stream_distribution.get_streams()
            if all(self._items[item_id].is_valid(stream) for item_id, stream in streams.items()):
                return index, streams
        return len(preferred), last.get_streams()
