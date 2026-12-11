import abc
from collections.abc import Hashable, Mapping, Sequence

from libecalc.common.errors.exceptions import ProgrammingError
from libecalc.process.fluid_stream.fluid_stream import FluidStream
from libecalc.process.stream_distribution.stream_distribution import StreamDistribution


class HasValidity(abc.ABC):
    @abc.abstractmethod
    def is_valid(self, inlet_stream: FluidStream) -> bool: ...


def _is_every_item_valid[T: Hashable](items: Mapping[T, HasValidity], streams: Mapping[T, FluidStream]) -> bool:
    unknown_item_ids = set(streams) - set(items)
    if unknown_item_ids:
        raise ProgrammingError(
            f"A stream distribution has streams for unknown items: {sorted(map(str, unknown_item_ids))}."
        )
    return all(items[item_id].is_valid(stream) for item_id, stream in streams.items())


def find_first_valid[T: Hashable](
    stream_distributions: Sequence[StreamDistribution[T]], items: Mapping[T, HasValidity]
) -> tuple[int, dict[T, FluidStream]]:
    """The index of the first stream distribution under which every item is valid, else the last one."""
    assert len(stream_distributions) > 0
    *preferred, last = stream_distributions
    for index, stream_distribution in enumerate(preferred):
        streams = stream_distribution.get_streams()
        if _is_every_item_valid(items, streams):
            return index, streams

    return len(preferred), last.get_streams()


class PrioritiesStreamDistribution[T: Hashable](StreamDistribution[T]):
    def __init__(self, stream_distributions: Sequence[StreamDistribution[T]], items: Mapping[T, HasValidity]):
        self._stream_distributions = tuple(stream_distributions)
        self._items = dict(items)

    def get_streams(self) -> dict[T, FluidStream]:
        _, streams = self.select()
        return streams

    def select(self) -> tuple[int, dict[T, FluidStream]]:
        """The index of the selected stream distribution and its streams."""
        return find_first_valid(self._stream_distributions, self._items)
