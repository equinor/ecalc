from collections.abc import Hashable, Mapping

from libecalc.process.pump.liquid_stream import LiquidStream
from libecalc.process.pump.stream_distribution.liquid_stream_distribution import LiquidStreamDistribution


class LiquidIndividualStreamDistribution[T: Hashable](LiquidStreamDistribution[T]):
    """One inlet stream per pump."""

    def __init__(self, streams: Mapping[T, LiquidStream]):
        self._streams = dict(streams)

    def get_streams(self) -> dict[T, LiquidStream]:
        return dict(self._streams)
