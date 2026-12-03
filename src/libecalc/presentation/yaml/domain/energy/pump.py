from libecalc.ecalc_model.equipment.equipment_id import EquipmentId
from libecalc.energy import EnergyUnitId
from libecalc.presentation.yaml.domain.energy import TimeSeriesEnergyUnit


class TimeSeriesProcessPump(TimeSeriesEnergyUnit):
    """
    A pump solved by a pump simulation, consuming shaft power from its drive train.

    Its shaft power is only known once the pump simulation has run, so the caller supplies it as the demand. The pump
    has no mechanical efficiency: the efficiency in its chart includes the mechanical losses.
    """

    def __init__(
        self,
        *,
        pump_equipment_id: EquipmentId,
        name: str,
        energy_unit_id: EnergyUnitId | None = None,
    ) -> None:
        super().__init__(name=name, energy_unit_id=energy_unit_id)
        self.pump_equipment_id = pump_equipment_id
