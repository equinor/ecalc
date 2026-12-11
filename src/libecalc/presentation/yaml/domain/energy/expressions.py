import math
from collections.abc import Mapping

from libecalc.common.time_utils import Period
from libecalc.energy.energy_types import Energy
from libecalc.energy.errors import InvalidEnergyNetworkInputError


def resolve_energy(
    values: Mapping[Period, float],
    energy_type: type[Energy],
    *,
    period: Period | None,
    description: str,
) -> Energy:
    """Evaluate a non-negative per-period energy value for `period`, as `energy_type`."""
    if not isinstance(period, Period):
        raise InvalidEnergyNetworkInputError(
            f"{description} is an expression and needs a period to be evaluated, got {period!r}"
        )

    try:
        value = float(values[period])
    except KeyError as error:
        raise InvalidEnergyNetworkInputError(f"{description} has no value for period {period}") from error

    if not math.isfinite(value) or value < 0:
        raise InvalidEnergyNetworkInputError(
            f"{description} must be finite and non-negative, got {value} for period {period}"
        )
    return energy_type(value)


def resolve_optional_energy(
    values: Mapping[Period, float] | None,
    energy_type: type[Energy],
    *,
    period: Period | None,
    description: str,
) -> Energy | None:
    if values is None:
        return None
    return resolve_energy(values, energy_type, period=period, description=description)
