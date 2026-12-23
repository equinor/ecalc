import abc

from libecalc.energy import ElectricalPower, Energy, EnergyUnit, EnergyUnitId, MechanicalPower
from libecalc.energy.energy_failure import EnergyFailure
from libecalc.energy.errors import InvalidEfficiencyError
from libecalc.energy.ids import EnergyConnectionId
from libecalc.energy.operating_limits import OperatingLimits


class Transporter(EnergyUnit, abc.ABC):
    """Moves energy without changing form, possibly with loss.

    Subclasses set energy_type — input and output are always the same.
    """

    def __init__(
        self,
        name: str,
        output_energy: Energy,
        *,
        input_connection_id: EnergyConnectionId,
        capacity: Energy | None = None,
        energy_unit_id: EnergyUnitId | None = None,
    ) -> None:
        super().__init__(name, energy_unit_id)
        self._output_energy = output_energy
        self._input_connection_id = input_connection_id
        self._operating_limits = OperatingLimits.from_energy(capacity=capacity)

    def get_output_energy(self) -> Energy:
        return self._output_energy

    def get_capacity(self) -> Energy | None:
        capacity = self._operating_limits.capacity
        return capacity.energy if capacity is not None else None

    def get_failures(self) -> list[EnergyFailure]:
        return self._operating_limits.failures_for(self._output_energy)

    @classmethod
    @abc.abstractmethod
    def get_energy_type(cls) -> type[Energy]: ...

    @classmethod
    def get_input_energy_type(cls) -> type[Energy]:
        return cls.get_energy_type()

    @classmethod
    def get_output_energy_type(cls) -> type[Energy]:
        return cls.get_energy_type()


class ElectricalCable(Transporter):
    """Electrical cable with transmission loss (e.g. subsea cable from shore)."""

    def __init__(
        self,
        name: str,
        output_energy: Energy,
        *,
        input_connection_id: EnergyConnectionId,
        loss_fraction: float | None = None,
        capacity: Energy | None = None,
        energy_unit_id: EnergyUnitId | None = None,
    ) -> None:
        super().__init__(
            name,
            output_energy=output_energy,
            input_connection_id=input_connection_id,
            capacity=capacity,
            energy_unit_id=energy_unit_id,
        )
        self._loss_fraction = loss_fraction if loss_fraction is not None else 0.0
        if not 0 <= self._loss_fraction < 1:
            raise InvalidEfficiencyError(name, "Loss fraction", self._loss_fraction, "[0, 1)")

    @classmethod
    def get_energy_type(cls) -> type[ElectricalPower]:
        return ElectricalPower

    def get_loss_fraction(self) -> float:
        return self._loss_fraction

    def get_input_energies(self) -> dict[EnergyConnectionId, Energy]:
        return {self._input_connection_id: ElectricalPower(self._output_energy.value / (1 - self._loss_fraction))}


class DriveTrain(Transporter):
    """
    Mechanical transmission between a driver (gas turbine or electrical motor) and the equipment on its shaft.

    Efficiency covers transmission losses that are not part of the driven equipment's efficiency. Losses in the
    driver are not included. A compressor's mechanical efficiency already covers its share of the gearbox and
    couplings (see `compressor_shaft_power`), so for compressors this efficiency must stay 1.0 unless that definition
    changes. Otherwise those losses are counted twice.
    """

    def __init__(
        self,
        name: str,
        output_energy: Energy,
        *,
        input_connection_id: EnergyConnectionId,
        efficiency: float | None = None,
        capacity: Energy | None = None,
        energy_unit_id: EnergyUnitId | None = None,
    ) -> None:
        super().__init__(
            name,
            output_energy=output_energy,
            input_connection_id=input_connection_id,
            capacity=capacity,
            energy_unit_id=energy_unit_id,
        )
        self._efficiency = efficiency if efficiency is not None else 1.0

    @classmethod
    def get_energy_type(cls) -> type[MechanicalPower]:
        return MechanicalPower

    def get_efficiency(self) -> float:
        return self._efficiency

    def get_input_energies(self) -> dict[EnergyConnectionId, Energy]:
        return {self._input_connection_id: MechanicalPower(self._output_energy.value / self._efficiency)}
