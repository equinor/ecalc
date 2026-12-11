from __future__ import annotations

import abc

from libecalc.energy.energy_failure import (
    EnergyFailure,
    capacity_failures,
    check_capacity,
    check_minimum_load,
    minimum_load_failures,
)
from libecalc.energy.energy_types import Energy
from libecalc.energy.energy_unit import EnergyUnit
from libecalc.energy.ids import EnergyConnectionId, EnergyUnitId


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
        self._capacity = check_capacity(name, capacity, output_energy)
        self._minimum_load = check_minimum_load(name, minimum_load, output_energy)

    def get_output_energy(self) -> Energy:
        return self._output_energy

    def get_capacity(self) -> Energy | None:
        return self._capacity

    def get_minimum_load(self) -> Energy | None:
        return self._minimum_load

    def get_failures(self) -> list[EnergyFailure]:
        return [
            *capacity_failures(self._output_energy, self._capacity),
            *minimum_load_failures(self._output_energy, self._minimum_load),
        ]

    @abc.abstractmethod
    def get_input_energy_type(self) -> type[Energy]: ...

    @classmethod
    @abc.abstractmethod
    def get_output_energy_type(cls) -> type[Energy]: ...
