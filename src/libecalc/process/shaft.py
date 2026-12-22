from abc import ABC, abstractmethod
from typing import Final

from libecalc.common.errors.exceptions import ProgrammingError
from libecalc.process.process_pipeline.process_unit import ProcessUnitId
from libecalc.process.process_solver.boundary import Boundary
from libecalc.process.process_solver.configuration import Configuration, ConfigurationHandlerId, SpeedConfiguration
from libecalc.process.process_solver.configuration_handler import ConfigurationHandler
from libecalc.process.process_units.compressor import Compressor


class Shaft(ConfigurationHandler, ABC):
    """Abstract base class for a shaft.

    Can be expanded to include more properties and methods as needed.
    Name, id, units connected to it, etc
    """

    def __init__(
        self,
        configuration_handler_id: ConfigurationHandlerId | None = None,
        speed_rpm: float | None = None,
        compressors: list[Compressor] | None = None,
    ):
        self._id: Final[ConfigurationHandlerId] = configuration_handler_id or ConfigurationHandler._create_id()
        self._speed_rpm = speed_rpm
        self._compressors: list[Compressor] = compressors or []

    def get_id(self) -> ConfigurationHandlerId:
        return self._id

    def handle_configuration(self, configuration: Configuration):
        assert configuration.configuration_handler_id == self._id, (
            f"Configuration id '{configuration.configuration_handler_id}' does not match shaft id '{self._id}'"
        )
        assert isinstance(configuration.value, SpeedConfiguration), (
            f"Expected configuration value to be of type 'SpeedConfiguration' for shaft speed, got '{type(configuration.value)}'"
        )
        self.set_speed(configuration.value.speed)

    def reset(self) -> None:
        self.reset_speed()

    def get_compressor_process_unit_ids(self) -> list[ProcessUnitId]:
        return [compressor.get_id() for compressor in self._compressors]

    @abstractmethod
    def set_speed(self, value: float) -> None:
        pass

    def connect(self, compressor: Compressor) -> None:
        if compressor in self._compressors:
            raise ProgrammingError("Compressor is already registered on this shaft.")
        self._compressors.append(compressor)

    def get_speed(self) -> float:
        if self._speed_rpm is None:
            return float("nan")
        return self._speed_rpm

    def reset_speed(self):
        self._speed_rpm = None
        for compressor in self._compressors:
            compressor.reset_speed()

    @property
    def speed_is_defined(self) -> bool:
        return self._speed_rpm is not None

    def get_speed_boundary(self) -> Boundary:
        if not self._compressors:
            raise ValueError("No compressors registered on this shaft.")
        min_speed = max(c.compressor_chart.minimum_speed for c in self._compressors)
        max_speed = min(c.compressor_chart.maximum_speed for c in self._compressors)
        return Boundary(min=min_speed, max=max_speed)

    def _apply_speed(self, value: float):
        self._speed_rpm = value
        for compressor in self._compressors:
            compressor.set_speed(value)


class SingleSpeedShaft(Shaft):
    def set_speed(self, value: float):
        if self._speed_rpm is None:
            self._apply_speed(value)
        elif value != self._speed_rpm:
            raise AttributeError("Speed has already been set. Cannot modify speed of SingleSpeedShaft")


class VariableSpeedShaft(Shaft):
    def set_speed(self, value: float):
        self._apply_speed(value)
