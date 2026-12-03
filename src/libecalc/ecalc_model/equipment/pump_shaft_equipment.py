from typing import Final, Self

from libecalc.common.ddd import Entity
from libecalc.common.utils.ecalc_uuid import ecalc_id_generator
from libecalc.ecalc_model.equipment.equipment_id import EquipmentId


class PumpShaftEquipment(Entity[EquipmentId]):
    """
    A physical shaft and the one pump on it, as declared in the model.

    A pump sets its own speed, and nothing solves a speed it shares with other equipment, so the shaft holds one pump
    and connects it to a drive train.
    """

    def __init__(self, name: str, pump_equipment_id: EquipmentId, shaft_equipment_id: EquipmentId | None = None):
        self._id: Final[EquipmentId] = shaft_equipment_id or PumpShaftEquipment._create_id()
        self._name = name
        self._pump_equipment_id = pump_equipment_id

    def get_id(self) -> EquipmentId:
        return self._id

    @classmethod
    def _create_id(cls: type[Self]) -> EquipmentId:
        return EquipmentId(ecalc_id_generator())

    @property
    def name(self) -> str:
        return self._name

    @property
    def pump_equipment_id(self) -> EquipmentId:
        return self._pump_equipment_id
