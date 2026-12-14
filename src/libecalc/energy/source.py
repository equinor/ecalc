from __future__ import annotations

from libecalc.energy.energy_failure import EnergyFailure
from libecalc.energy.energy_types import Energy
from libecalc.energy.energy_unit import EnergyUnit
from libecalc.energy.ids import EnergyConnectionId, EnergyUnitId
from libecalc.energy.operating_limits import OperatingLimits


class Source(EnergyUnit):
    """Energy enters the system from an external source.

    A single concrete class covers every energy type (electrical, fuel gas, diesel,
    ...): the type is carried by the `output_energy` instance itself, so no per-type
    subclass is needed.
    """

    def __init__(
        self,
        name: str,
        output_energy: Energy,
        capacity: Energy | None = None,
        energy_unit_id: EnergyUnitId | None = None,
    ) -> None:
        super().__init__(name, energy_unit_id)
        self._output_energy = output_energy
        self._operating_limits = OperatingLimits.from_energy(capacity=capacity)

    def get_output_energy(self) -> Energy:
        return self._output_energy

    def get_capacity(self) -> Energy | None:
        capacity = self._operating_limits.capacity
        return capacity.energy if capacity is not None else None

    def get_input_energies(self) -> dict[EnergyConnectionId, Energy]:
        # Energy enters the network here, so nothing is drawn from a predecessor.
        return {}

    def get_failures(self) -> list[EnergyFailure]:
        return self._operating_limits.failures_for(self._output_energy)

    @classmethod
    def get_input_energy_type(cls) -> None:
        return None

    def get_output_energy_type(self) -> type[Energy]:
        return type(self._output_energy)
