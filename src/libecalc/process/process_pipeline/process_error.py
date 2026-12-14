from libecalc.common.errors.exceptions import EcalcError
from libecalc.process.process_pipeline.process_unit import ProcessUnitId


class ProcessError(EcalcError):
    def __init__(self, reason: str | None = None):
        self.reason = reason
        super().__init__(title="Unable to produce an outlet stream", message=reason or "")


class ProcessUnitError(ProcessError):
    """A process unit was unable to produce an outlet stream."""

    def __init__(self, process_unit_id: ProcessUnitId, reason: str | None = None):
        self.process_unit_id = process_unit_id
        super().__init__(reason)


class CompressorSurgeError(ProcessUnitError):
    """Compressor inlet is below its surge line. Anti-surge recirculation may recover this."""

    def __init__(
        self,
        process_unit_id: ProcessUnitId,
        actual_rate: float | None = None,
        boundary_rate: float | None = None,
    ):
        self.actual_rate = actual_rate
        self.boundary_rate = boundary_rate
        super().__init__(
            process_unit_id,
            f"Compressor {process_unit_id} is below surge line"
            + (
                f": actual {actual_rate:.3f}, minimum {boundary_rate:.3f} m³/h."
                if actual_rate and boundary_rate
                else "."
            ),
        )


class CompressorStonewallError(ProcessUnitError):
    """Compressor inlet is above its stonewall limit."""

    def __init__(
        self,
        process_unit_id: ProcessUnitId,
        actual_rate: float | None = None,
        boundary_rate: float | None = None,
    ):
        self.actual_rate = actual_rate
        self.boundary_rate = boundary_rate
        super().__init__(
            process_unit_id,
            f"Compressor {process_unit_id} is above stonewall"
            + (
                f": actual {actual_rate:.3f}, maximum {boundary_rate:.3f} m³/h."
                if actual_rate and boundary_rate
                else "."
            ),
        )


class LiquidAtInletError(ProcessUnitError):
    def __init__(
        self,
        process_unit_id: ProcessUnitId,
        vapor_fraction: float,
    ):
        self.vapor_fraction = vapor_fraction
        super().__init__(process_unit_id, f"Inlet stream contains liquid (vapor fraction: {vapor_fraction:.3f})")


class OfftakeExceedsInletError(ProcessUnitError):
    def __init__(
        self,
        process_unit_id: ProcessUnitId,
        available_rate: float,
        offtake_rate: float,
    ):
        self.available_rate = available_rate
        self.offtake_rate = offtake_rate
        super().__init__(
            process_unit_id,
            f"Inlet rate {available_rate:.3f} sm³/day is less than demanded rate {offtake_rate:.3f} sm³/day.",
        )


class InsufficientInletPressureError(ProcessUnitError):
    def __init__(
        self,
        process_unit_id: ProcessUnitId,
        inlet_pressure_bara: float,
        required_delta_pressure_bara: float,
    ):
        self.inlet_pressure_bara = inlet_pressure_bara
        self.required_delta_pressure_bara = required_delta_pressure_bara
        super().__init__(
            process_unit_id,
            f"Inlet pressure {inlet_pressure_bara:.3f} bara is insufficient for required pressure drop "
            f"{required_delta_pressure_bara:.3f} bara.",
        )


class ProcessUnitThermodynamicCalculationError(ProcessUnitError):
    """Thermodynamic calculations in a process unit could not produce a usable state."""

    def __init__(self, process_unit_id: ProcessUnitId, operation: str, reason: str):
        self.operation = operation
        super().__init__(
            process_unit_id,
            f"Process unit {process_unit_id} thermodynamic calculation failed during {operation}: {reason}",
        )
