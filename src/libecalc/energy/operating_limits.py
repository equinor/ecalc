import math
from dataclasses import dataclass

from libecalc.energy.energy_failure import (
    CapacityFailure,
    EnergyFailure,
    EnergyFailureStatus,
    MinimumLoadFailure,
)
from libecalc.energy.energy_types import Energy

ENERGY_RELATIVE_TOLERANCE = 1e-9
ENERGY_ABSOLUTE_TOLERANCE = 1e-12


def _is_off(energy: Energy) -> bool:
    return energy.value <= ENERGY_ABSOLUTE_TOLERANCE


def _is_close(first: Energy, second: Energy) -> bool:
    # Limits derived from efficiencies carry rounding noise, e.g. 1.1 * 0.9 = 0.9900000000000001.
    # The absolute tolerance covers limits at or near zero, where a relative tolerance never matches.
    return math.isclose(first.value, second.value, rel_tol=ENERGY_RELATIVE_TOLERANCE, abs_tol=ENERGY_ABSOLUTE_TOLERANCE)


@dataclass(frozen=True)
class Capacity:
    energy: Energy

    def is_violated_by(self, energy: Energy) -> bool:
        return energy > self.energy and not _is_close(energy, self.energy)


@dataclass(frozen=True)
class MinimumLoad:
    energy: Energy

    def is_violated_by(self, energy: Energy) -> bool:
        return not _is_off(energy) and energy < self.energy and not _is_close(energy, self.energy)


@dataclass(frozen=True)
class OperatingLimits:
    """A unit may deliver nothing (off), or anything from the minimum load up to the capacity.

    Not validated: minimum load above capacity, or limits of different energy types, cannot occur from YAML,
    where both limits come from the same strictly increasing curve and share the unit's energy type.
    """

    capacity: Capacity | None = None
    minimum_load: MinimumLoad | None = None

    @classmethod
    def from_energy(cls, *, capacity: Energy | None = None, minimum_load: Energy | None = None) -> "OperatingLimits":
        return cls(
            capacity=Capacity(capacity) if capacity is not None else None,
            minimum_load=MinimumLoad(minimum_load) if minimum_load is not None else None,
        )

    def failures_for(self, required_energy: Energy) -> list[EnergyFailure]:
        failures: list[EnergyFailure] = []
        if self.capacity is not None and self.capacity.is_violated_by(required_energy):
            failures.append(
                CapacityFailure(
                    status=EnergyFailureStatus.CAPACITY_EXCEEDED,
                    required_energy=required_energy,
                    capacity=self.capacity.energy,
                )
            )
        if self.minimum_load is not None and self.minimum_load.is_violated_by(required_energy):
            failures.append(
                MinimumLoadFailure(
                    status=EnergyFailureStatus.BELOW_MINIMUM_LOAD,
                    required_energy=required_energy,
                    minimum_load=self.minimum_load.energy,
                )
            )
        return failures
