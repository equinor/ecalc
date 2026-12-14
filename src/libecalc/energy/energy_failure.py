import math
from enum import StrEnum

from libecalc.energy.energy_types import Energy
from libecalc.energy.errors import InvalidCapacityTypeError, InvalidMinimumLoadTypeError

ENERGY_RELATIVE_TOLERANCE = 1e-9


class EnergyFailureStatus(StrEnum):
    CAPACITY_EXCEEDED = "CAPACITY_EXCEEDED"
    BELOW_MINIMUM_LOAD = "BELOW_MINIMUM_LOAD"


class EnergyFailure:
    def __init__(self, status: EnergyFailureStatus) -> None:
        self.status = status


class CapacityFailure(EnergyFailure):
    def __init__(
        self,
        status: EnergyFailureStatus,
        required_energy: Energy,
        capacity: Energy,
    ) -> None:
        super().__init__(status=status)
        self.required_energy = required_energy
        self.capacity = capacity


class MinimumLoadFailure(EnergyFailure):
    def __init__(
        self,
        status: EnergyFailureStatus,
        required_energy: Energy,
        minimum_load: Energy,
    ) -> None:
        super().__init__(status=status)
        self.required_energy = required_energy
        self.minimum_load = minimum_load


def _is_same_energy(first: Energy, second: Energy) -> bool:
    # Limits derived from efficiencies carry rounding noise, e.g. 1.1 * 0.9 = 0.9900000000000001.
    return math.isclose(first.value, second.value, rel_tol=ENERGY_RELATIVE_TOLERANCE)


def capacity_failures(required_energy: Energy, capacity: Energy | None) -> list[EnergyFailure]:
    """Report a capacity failure when a unit must deliver more than its rating.

    Energy is never capped, so exceeding capacity is reported rather than enforced. A unit without a
    capacity is unlimited and never fails. Shared by every unit that carries a capacity.
    """
    if capacity is not None and required_energy > capacity and not _is_same_energy(required_energy, capacity):
        return [
            CapacityFailure(
                status=EnergyFailureStatus.CAPACITY_EXCEEDED,
                required_energy=required_energy,
                capacity=capacity,
            )
        ]
    return []


def minimum_load_failures(required_energy: Energy, minimum_load: Energy | None) -> list[EnergyFailure]:
    """Report a minimum-load failure when a unit runs (delivers more than nothing) below its minimum load.

    Energy is never raised to the minimum, so running below it is reported rather than enforced. A unit
    that isn't delivering anything (off) never fails, and a unit without a minimum load never fails.
    """
    nothing = type(required_energy)(value=0)
    if (
        minimum_load is not None
        and nothing < required_energy < minimum_load
        and not _is_same_energy(required_energy, minimum_load)
    ):
        return [
            MinimumLoadFailure(
                status=EnergyFailureStatus.BELOW_MINIMUM_LOAD,
                required_energy=required_energy,
                minimum_load=minimum_load,
            )
        ]
    return []


def check_capacity(unit_name: str, capacity: Energy | None, output_energy: Energy) -> Energy | None:
    if capacity is not None and type(capacity) is not type(output_energy):
        raise InvalidCapacityTypeError(unit_name, type(output_energy).__name__, type(capacity).__name__)
    return capacity


def check_minimum_load(unit_name: str, minimum_load: Energy | None, output_energy: Energy) -> Energy | None:
    if minimum_load is not None and type(minimum_load) is not type(output_energy):
        raise InvalidMinimumLoadTypeError(unit_name, type(output_energy).__name__, type(minimum_load).__name__)
    return minimum_load
