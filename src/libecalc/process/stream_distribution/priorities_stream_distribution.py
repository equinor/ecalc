import abc
from collections.abc import Sequence

from libecalc.process.fluid_stream.fluid_stream import FluidStream
from libecalc.process.stream_distribution.stream_distribution import StreamDistribution


class HasValidity(abc.ABC):
    @abc.abstractmethod
    def is_valid(self, inlet_stream: FluidStream) -> bool: ...


def find_first_valid(
    stream_distributions: Sequence[StreamDistribution], items: Sequence[HasValidity]
) -> tuple[int, list[FluidStream]]:
    """The index of the first stream distribution under which every item is valid, else the last one."""
    assert len(stream_distributions) > 0
    *preferred, last = stream_distributions
    for index, stream_distribution in enumerate(preferred):
        streams = stream_distribution.get_streams()
        if all(item.is_valid(stream) for item, stream in zip(items, streams, strict=True)):
            return index, streams

    return len(preferred), last.get_streams()


class PrioritiesStreamDistribution(StreamDistribution):
    def __init__(self, stream_distributions: Sequence[StreamDistribution], items: Sequence[HasValidity]):
        self._stream_distributions = tuple(stream_distributions)
        self._items = tuple(items)

    def get_number_of_streams(self) -> int:
        return len(self._items)

    def get_streams(self) -> list[FluidStream]:
        _, streams = self.select()
        return streams

    def select(self) -> tuple[int, list[FluidStream]]:
        """The index of the selected stream distribution and its streams."""
        return find_first_valid(self._stream_distributions, self._items)
