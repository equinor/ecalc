from unittest.mock import MagicMock, create_autospec
from uuid import uuid4

import pytest

from libecalc.common.errors.ecalc_validation_error import EcalcValidationException
from libecalc.ecalc_model.equipment.equipment_id import EquipmentId
from libecalc.ecalc_model.equipment.shaft_equipment import ShaftEquipment
from libecalc.ecalc_model.process.process_units import TimeSeriesCompressorProcessUnit
from libecalc.presentation.yaml.mappers.process.mapped_section_validator import MappedSectionValidator
from libecalc.presentation.yaml.mappers.process.process_partitioner import MappedSection
from libecalc.process.process_solver.anti_surge.anti_surge_strategy import AntiSurgeType
from libecalc.process.process_solver.pressure_control.pressure_control_strategy import PressureControlType


def _section(*compressor_ids: EquipmentId, pressure_control: PressureControlType | None = None) -> MappedSection:
    """A fake section where only the compressor ids and pressure control matter for the shaft rules."""
    units = []
    for compressor_id in compressor_ids:
        unit = create_autospec(TimeSeriesCompressorProcessUnit, instance=True)
        unit.compressor_equipment_id = compressor_id
        units.append(unit)
    # Anti-surge is set so the other validator checks pass and only the shaft rules can fail
    constraint = MagicMock(
        pressure_control=pressure_control, anti_surge=AntiSurgeType.INDIVIDUAL_ASV, process_unit=None
    )
    return MappedSection(process_units=units, constraint=constraint, target_process_unit_id=MagicMock())


def _shaft(name: str, *compressor_ids: EquipmentId) -> dict[EquipmentId, ShaftEquipment]:
    shaft = ShaftEquipment(name=name, compressor_equipment_ids=compressor_ids)
    return dict.fromkeys(compressor_ids, shaft)


def test_compressors_on_different_shafts_cannot_share_a_section():
    compressor_1, compressor_2 = EquipmentId(uuid4()), EquipmentId(uuid4())

    with pytest.raises(EcalcValidationException, match="different shafts cannot share a section"):
        MappedSectionValidator().validate(
            sections=[_section(compressor_1, compressor_2)],
            shaft_by_compressor=_shaft("shaft_a", compressor_1) | _shaft("shaft_b", compressor_2),
        )


def test_compressors_on_the_same_shaft_must_be_next_to_each_other():
    compressor_1, compressor_2, compressor_3 = (EquipmentId(uuid4()) for _ in range(3))

    # Shaft a, then shaft b, then shaft a again
    with pytest.raises(EcalcValidationException, match="Shaft 'shaft_a' is used in separate parts"):
        MappedSectionValidator().validate(
            sections=[_section(compressor_1), _section(compressor_2), _section(compressor_3)],
            shaft_by_compressor=_shaft("shaft_a", compressor_1, compressor_3) | _shaft("shaft_b", compressor_2),
        )


def test_chokes_are_allowed_at_the_ends_of_each_shaft():
    compressor_1, compressor_2, compressor_3 = (EquipmentId(uuid4()) for _ in range(3))

    MappedSectionValidator().validate(
        sections=[
            _section(compressor_1, pressure_control="UPSTREAM_CHOKE"),
            _section(compressor_2, pressure_control="DOWNSTREAM_CHOKE"),
            _section(compressor_3, pressure_control="UPSTREAM_CHOKE"),
        ],
        shaft_by_compressor=_shaft("shaft_a", compressor_1, compressor_2) | _shaft("shaft_b", compressor_3),
    )


@pytest.mark.parametrize(
    "first, second, message",
    [
        ("DOWNSTREAM_CHOKE", "INDIVIDUAL_ASV_RATE", "DOWNSTREAM_CHOKE can only be used for the last section"),
        ("INDIVIDUAL_ASV_RATE", "UPSTREAM_CHOKE", "UPSTREAM_CHOKE can only be used for the first section"),
    ],
)
def test_chokes_between_sections_on_the_same_shaft_are_rejected(first, second, message):
    compressor_1, compressor_2 = EquipmentId(uuid4()), EquipmentId(uuid4())

    with pytest.raises(EcalcValidationException, match=message):
        MappedSectionValidator().validate(
            sections=[
                _section(compressor_1, pressure_control=first),
                _section(compressor_2, pressure_control=second),
            ],
            shaft_by_compressor=_shaft("shaft_a", compressor_1, compressor_2),
        )
