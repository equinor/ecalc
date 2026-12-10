import abc
from collections.abc import Hashable

from libecalc.process.pump.liquid_stream import LiquidStream


class LiquidStreamDistribution[T: Hashable](abc.ABC):
    @abc.abstractmethod
    def get_streams(self) -> dict[T, LiquidStream]: ...
