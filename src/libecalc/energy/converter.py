from __future__ import annotations

import abc

from libecalc.energy.energy_failure import EnergyFailure
from libecalc.energy.energy_types import Energy
from libecalc.energy.energy_unit import EnergyUnit
from libecalc.energy.ids import EnergyConnectionId, EnergyUnitId
from libecalc.energy.operating_limits import OperatingLimits


class Converter(EnergyUnit, abc.ABC):
    """Converts one energy type to another.

    input_energy_type is what this converter needs as input,
    output_energy_type is what it delivers.

    Examples:
        Generator: input FuelGasRate, output ElectricalPower
        GasTurbine: input FuelGasRate, output MechanicalPower
        ElectricalMotor: input ElectricalPower, output MechanicalPower
    """

    def __init__(
        self,
        name: str,
        output_energy: Energy,
        *,
        input_connection_id: EnergyConnectionId,
        capacity: Energy | None = None,
        minimum_load: Energy | None = None,
        energy_unit_id: EnergyUnitId | None = None,
    ) -> None:
        super().__init__(name, energy_unit_id)
        self._output_energy = output_energy
        self._input_connection_id = input_connection_id
        self._operating_limits = OperatingLimits.from_energy(capacity=capacity, minimum_load=minimum_load)

    def get_output_energy(self) -> Energy:
        return self._output_energy

    def get_capacity(self) -> Energy | None:
        capacity = self._operating_limits.capacity
        return capacity.energy if capacity is not None else None

    def get_minimum_load(self) -> Energy | None:
        minimum_load = self._operating_limits.minimum_load
        return minimum_load.energy if minimum_load is not None else None

    def get_failures(self) -> list[EnergyFailure]:
        return self._operating_limits.failures_for(self._output_energy)

    @abc.abstractmethod
    def get_input_energy_type(self) -> type[Energy]: ...

    @classmethod
    @abc.abstractmethod
    def get_output_energy_type(cls) -> type[Energy]: ...
