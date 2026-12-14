from collections.abc import Mapping


class CompressorOutletCalculationError(Exception):
    """Raised when the compressor outlet pressure calculation does not produce a usable value."""

    def __init__(
        self,
        operation: str,
        reason: str,
        details: Mapping[str, object | None] | None = None,
    ):
        self.operation = operation
        self.reason = reason
        self.details = {name: value for name, value in (details or {}).items() if value is not None}
        super().__init__(self._format_message())

    def _format_message(self) -> str:
        message = f"Compressor outlet calculation failed during {self.operation}: {self.reason}"
        if not self.details:
            return message

        formatted_details = ", ".join(f"{name}={value}" for name, value in self.details.items())
        return f"{message} Context: {formatted_details}."
