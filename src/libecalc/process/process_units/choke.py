from typing import Final

from libecalc.process.fluid_stream.exceptions import FluidFlashCalculationError
from libecalc.process.fluid_stream.fluid_service import FluidService
from libecalc.process.fluid_stream.fluid_stream import FluidStream
from libecalc.process.process_pipeline.process_error import (
    InsufficientInletPressureError,
    ProcessUnitThermodynamicCalculationError,
)
from libecalc.process.process_pipeline.process_unit import ProcessUnit, ProcessUnitId


class Choke(ProcessUnit):
    def __init__(
        self,
        fluid_service: FluidService,
        process_unit_id: ProcessUnitId | None = None,
        pressure_change: float = 0.0,
    ):
        self._id: Final[ProcessUnitId] = process_unit_id or ProcessUnit._create_id()
        self._pressure_change = pressure_change
        self._fluid_service = fluid_service

    def get_id(self) -> ProcessUnitId:
        return self._id

    @property
    def pressure_change(self) -> float:
        return self._pressure_change

    def set_pressure_change(self, pressure_change: float) -> None:
        if pressure_change < 0:
            raise ValueError("Pressure_change cannot be negative")
        self._pressure_change = pressure_change

    def propagate_stream(self, inlet_stream: FluidStream) -> FluidStream:
        if self._pressure_change > 0.0:
            pressure_bara = inlet_stream.pressure_bara - self._pressure_change
            if pressure_bara < 0.0:
                raise InsufficientInletPressureError(
                    process_unit_id=self._id,
                    inlet_pressure_bara=inlet_stream.pressure_bara,
                    required_delta_pressure_bara=self._pressure_change,
                )
        else:
            # Delta pressure = 0, i.e. don't do anything
            return inlet_stream

        try:
            return self._fluid_service.create_stream_from_standard_rate(
                fluid_model=inlet_stream.fluid_model,
                pressure_bara=pressure_bara,
                temperature_kelvin=inlet_stream.temperature_kelvin,
                standard_rate_m3_per_day=inlet_stream.standard_rate_sm3_per_day,
            )
        except FluidFlashCalculationError as e:
            raise ProcessUnitThermodynamicCalculationError(
                process_unit_id=self._id, operation="choking", reason=str(e)
            ) from e
