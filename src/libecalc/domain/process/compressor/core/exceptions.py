from libecalc.common.errors.exceptions import EcalcError


class LegacyCompressorThermodynamicError(EcalcError):
    """Thermodynamic calculations in a legacy compressor model could not produce a usable state."""

    def __init__(self, operation: str, reason: str):
        self.operation = operation
        self.reason = reason
        super().__init__(
            title="Compressor thermodynamic calculation failed",
            message=f"Failed during {operation}: {reason}",
        )
