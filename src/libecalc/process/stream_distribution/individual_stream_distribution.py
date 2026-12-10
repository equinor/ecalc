from collections.abc import Hashable, Mapping

from libecalc.process.fluid_stream.fluid_stream import FluidStream
from libecalc.process.stream_distribution.stream_distribution import StreamDistribution


class IndividualStreamDistribution[T: Hashable](StreamDistribution[T]):
    def __init__(self, streams: Mapping[T, FluidStream]):
        self._streams = dict(streams)

    def get_streams(self) -> dict[T, FluidStream]:
        return dict(self._streams)
