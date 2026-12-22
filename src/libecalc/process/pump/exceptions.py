"""Exceptions for invalid liquid streams and pump configuration."""

from libecalc.common.errors.exceptions import EcalcError


class InvalidLiquidStreamException(EcalcError):
    def __init__(self, title: str | None = None, reason: str | None = None):
        super().__init__(title=f"Invalid liquid stream: {title or ''}", message=reason or "")


class NonPositiveDensityException(InvalidLiquidStreamException):
    """Raised when a liquid density is not strictly positive."""

    def __init__(self, density_kg_per_m3: float):
        self.density_kg_per_m3 = density_kg_per_m3
        super().__init__(reason="Liquid density must be positive.")


class NegativeMassRateException(InvalidLiquidStreamException):
    """Raised when a liquid stream mass rate is negative."""

    def __init__(self, mass_rate_kg_per_h: float):
        self.mass_rate_kg_per_h = mass_rate_kg_per_h
        super().__init__(reason="Mass rate cannot be negative.")


class NonPositivePressureException(InvalidLiquidStreamException):
    """Raised when a liquid pressure is not strictly positive."""

    def __init__(self, pressure_bara: float):
        self.pressure_bara = pressure_bara
        super().__init__(reason="Pressure must be positive.")


class InvalidStreamDistributionException(EcalcError):
    def __init__(self, reason: str):
        super().__init__(title="Invalid stream distribution", message=reason)


class MissingStreamDistributionException(InvalidStreamDistributionException):
    """Raised when no stream distribution is given."""

    def __init__(self):
        super().__init__(reason="At least one stream distribution is needed.")


class StreamDistributionItemMismatchException(InvalidStreamDistributionException):
    """Raised when a stream distribution does not have exactly one stream per item."""

    def __init__(self, stream_distribution_index: int):
        self.stream_distribution_index = stream_distribution_index
        super().__init__(reason=f"Stream distribution {stream_distribution_index} must have one stream per item.")
