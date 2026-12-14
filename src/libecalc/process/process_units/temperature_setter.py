from typing import Final

from libecalc.process.fluid_stream.exceptions import FluidFlashCalculationError
from libecalc.process.fluid_stream.fluid_service import FluidService
from libecalc.process.fluid_stream.fluid_stream import FluidStream
from libecalc.process.process_pipeline.process_error import ProcessUnitThermodynamicCalculationError
from libecalc.process.process_pipeline.process_unit import ProcessUnit, ProcessUnitId


class TemperatureSetter(ProcessUnit):
    def __init__(
        self,
        fluid_service: FluidService,
        required_temperature_kelvin: float = 0,
        process_unit_id: ProcessUnitId | None = None,
    ):
        self._id: Final[ProcessUnitId] = process_unit_id or ProcessUnit._create_id()
        self._required_temperature_kelvin = required_temperature_kelvin
        self._fluid_service = fluid_service

    def get_id(self) -> ProcessUnitId:
        return self._id

    def set_temperature(self, temperature_kelvin: float) -> None:
        self._required_temperature_kelvin = temperature_kelvin

    @property
    def required_temperature_kelvin(self) -> float:
        return self._required_temperature_kelvin

    def propagate_stream(self, inlet_stream: FluidStream) -> FluidStream:
        """This process unit currently acts as both a cooler and a heater. This is because eCalc currently attaches
        all information about stream temperature to the compressor stage. We dont really know the temperature of the
        stream until the temperature setter is reached (stream could have standard temperature).

        If the inlet stream is hotter than the required temperature, it cools it down to the required temperature.
        If the inlet stream is cooler than the required temperature, it heats it up to the required temperature.

        TODO: When the YAML file has a full definition of inlet streams and hence temperatures are all defined in the
          correct place, make this unit into a cooler, that only reduces temperature, and raise an error if the inlet
          stream is cooler than the required temperature.

        Args:
            inlet_stream: The fluid stream to set the temperature of.

        Returns:
            A new FluidStream at the required temperature.
        """
        if inlet_stream.temperature_kelvin != self.required_temperature_kelvin:
            try:
                new_fluid = self._fluid_service.create_fluid(
                    inlet_stream.fluid_model,
                    inlet_stream.pressure_bara,
                    self.required_temperature_kelvin,
                )
            except FluidFlashCalculationError as e:
                raise ProcessUnitThermodynamicCalculationError(
                    process_unit_id=self._id, operation="temperature setting", reason=str(e)
                ) from e
            return inlet_stream.with_new_fluid(new_fluid)
        return inlet_stream
