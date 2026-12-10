import abc
from collections.abc import Hashable

from libecalc.process.fluid_stream.fluid_stream import FluidStream


class StreamDistribution[T: Hashable](abc.ABC):
    @abc.abstractmethod
    def get_streams(self) -> dict[T, FluidStream]: ...
