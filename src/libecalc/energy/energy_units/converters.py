from collections.abc import Callable

from libecalc.energy.converter import Converter
from libecalc.energy.energy_types import DieselRate, ElectricalPower, Energy, FuelGasRate, MechanicalPower
from libecalc.energy.errors import InvalidEfficiencyError
from libecalc.energy.ids import EnergyConnectionId, EnergyUnitId


class Generator(Converter):
    """Generator converting a fuel (gas or diesel) to electrical power.

    The power_to_fuel curve determines the fuel consumption characteristic.
    A smooth curve represents a single generator unit; a stepped curve with
    discontinuities can encode multiple physical generators switching on at
    load breakpoints (as in the legacy eCalc model).
    """

    def __init__(
        self,
        name: str,
        output_energy: Energy,
        *,
        input_connection_id: EnergyConnectionId,
        power_to_fuel: Callable[[float], float] = lambda power: power,
        input_energy_type: type[Energy],
        capacity: Energy | None = None,
        minimum_load: Energy | None = None,
        energy_unit_id: EnergyUnitId | None = None,
    ) -> None:
        super().__init__(
            name,
            output_energy=output_energy,
            input_connection_id=input_connection_id,
            capacity=capacity,
            minimum_load=minimum_load,
            energy_unit_id=energy_unit_id,
        )
        self._power_to_fuel = power_to_fuel
        self._input_energy_type = input_energy_type

    def get_input_energy_type(self) -> type[Energy]:
        return self._input_energy_type

    @classmethod
    def get_output_energy_type(cls) -> type[ElectricalPower]:
        return ElectricalPower

    def get_input_energies(self) -> dict[EnergyConnectionId, Energy]:
        return {self._input_connection_id: self._input_energy_type(self._power_to_fuel(self._output_energy.value))}


class GasTurbine(Converter):
    """Gas turbine converting fuel gas to mechanical power (e.g. for compressor drive)."""

    def __init__(
        self,
        name: str,
        output_energy: Energy,
        *,
        input_connection_id: EnergyConnectionId,
        power_to_fuel: Callable[[float], float],
        capacity: Energy | None = None,
        minimum_load: Energy | None = None,
        energy_unit_id: EnergyUnitId | None = None,
    ) -> None:
        super().__init__(
            name,
            output_energy=output_energy,
            input_connection_id=input_connection_id,
            capacity=capacity,
            minimum_load=minimum_load,
            energy_unit_id=energy_unit_id,
        )
        self._power_to_fuel = power_to_fuel

    @classmethod
    def get_input_energy_type(cls) -> type[FuelGasRate]:
        return FuelGasRate

    @classmethod
    def get_output_energy_type(cls) -> type[MechanicalPower]:
        return MechanicalPower

    def get_input_energies(self) -> dict[EnergyConnectionId, Energy]:
        return {self._input_connection_id: FuelGasRate(self._power_to_fuel(self._output_energy.value))}


class DieselEngine(Converter):
    """Diesel engine converting diesel to mechanical power (e.g. for compressor drive)."""

    def __init__(
        self,
        name: str,
        output_energy: Energy,
        *,
        input_connection_id: EnergyConnectionId,
        power_to_fuel: Callable[[float], float],
        capacity: Energy | None = None,
        minimum_load: Energy | None = None,
        energy_unit_id: EnergyUnitId | None = None,
    ) -> None:
        super().__init__(
            name,
            output_energy=output_energy,
            input_connection_id=input_connection_id,
            capacity=capacity,
            minimum_load=minimum_load,
            energy_unit_id=energy_unit_id,
        )
        self._power_to_fuel = power_to_fuel

    @classmethod
    def get_input_energy_type(cls) -> type[DieselRate]:
        return DieselRate

    @classmethod
    def get_output_energy_type(cls) -> type[MechanicalPower]:
        return MechanicalPower

    def get_input_energies(self) -> dict[EnergyConnectionId, Energy]:
        return {self._input_connection_id: DieselRate(self._power_to_fuel(self._output_energy.value))}


class ElectricalMotor(Converter):
    """Electrical motor converting electrical power to mechanical power."""

    def __init__(
        self,
        name: str,
        output_energy: Energy,
        *,
        input_connection_id: EnergyConnectionId,
        efficiency: float | None = None,
        capacity: Energy | None = None,
        minimum_load: Energy | None = None,
        energy_unit_id: EnergyUnitId | None = None,
    ) -> None:
        super().__init__(
            name,
            output_energy=output_energy,
            input_connection_id=input_connection_id,
            capacity=capacity,
            minimum_load=minimum_load,
            energy_unit_id=energy_unit_id,
        )
        self._efficiency = efficiency if efficiency is not None else 0.95
        if not 0 < self._efficiency <= 1:
            raise InvalidEfficiencyError(name, "Efficiency", self._efficiency, "(0, 1]")

    @classmethod
    def get_input_energy_type(cls) -> type[ElectricalPower]:
        return ElectricalPower

    @classmethod
    def get_output_energy_type(cls) -> type[MechanicalPower]:
        return MechanicalPower

    def get_efficiency(self) -> float:
        return self._efficiency

    def get_input_energies(self) -> dict[EnergyConnectionId, Energy]:
        return {self._input_connection_id: ElectricalPower(self._output_energy.value / self._efficiency)}
