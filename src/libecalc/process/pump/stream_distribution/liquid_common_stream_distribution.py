from collections.abc import Hashable, Mapping

from libecalc.process.pump.liquid_stream import LiquidStream
from libecalc.process.pump.stream_distribution.liquid_stream_distribution import LiquidStreamDistribution


class LiquidCommonStreamDistribution[T: Hashable](LiquidStreamDistribution[T]):
    """One inlet stream divided between the pumps by rate fractions."""

    def __init__(self, inlet_stream: LiquidStream, rate_fractions: Mapping[T, float]):
        self._inlet_stream = inlet_stream
        self._rate_fractions = dict(rate_fractions)

    def get_streams(self) -> dict[T, LiquidStream]:
        return {
            item_id: self._inlet_stream.with_mass_rate(self._inlet_stream.mass_rate_kg_per_h * rate_fraction)
            for item_id, rate_fraction in self._rate_fractions.items()
        }
