from unittest.mock import MagicMock, create_autospec
from uuid import uuid4

import pytest

from libecalc.common.errors.ecalc_validation_error import EcalcValidationException
from libecalc.ecalc_model.equipment.equipment_id import EquipmentId
from libecalc.ecalc_model.process.process_units import TimeSeriesCompressorProcessUnit
from libecalc.presentation.yaml.mappers.process.mapped_section_validator import MappedSectionValidator
from libecalc.presentation.yaml.mappers.process.process_partitioner import MappedSection
from libecalc.process.process_solver.anti_surge.anti_surge_strategy import AntiSurgeType


def _section(*compressor_ids: EquipmentId) -> MappedSection:
    """A fake section where only the compressor ids matter, because the shaft rules look up the shaft by compressor id."""
    units = []
    for compressor_id in compressor_ids:
        unit = create_autospec(TimeSeriesCompressorProcessUnit, instance=True)
        unit.compressor_equipment_id = compressor_id
        units.append(unit)
    # Anti-surge is set so the other validator checks pass and only the shaft rules can fail
    constraint = MagicMock(pressure_control=None, anti_surge=AntiSurgeType.INDIVIDUAL_ASV, process_unit=None)
    return MappedSection(process_units=units, constraint=constraint, target_process_unit_id=MagicMock())


def test_compressors_on_different_shafts_cannot_share_a_section():
    compressor_1, compressor_2 = EquipmentId(uuid4()), EquipmentId(uuid4())
    shaft_a, shaft_b = EquipmentId(uuid4()), EquipmentId(uuid4())

    with pytest.raises(EcalcValidationException, match="different shafts cannot share a section"):
        MappedSectionValidator().validate(
            sections=[_section(compressor_1, compressor_2)],
            shaft_by_compressor={compressor_1: shaft_a, compressor_2: shaft_b},
        )


def test_compressors_on_the_same_shaft_must_be_next_to_each_other():
    compressor_1, compressor_2, compressor_3 = (EquipmentId(uuid4()) for _ in range(3))
    shaft_a, shaft_b = EquipmentId(uuid4()), EquipmentId(uuid4())

    # Shaft a, then shaft b, then shaft a again
    with pytest.raises(EcalcValidationException, match="next to each other"):
        MappedSectionValidator().validate(
            sections=[_section(compressor_1), _section(compressor_2), _section(compressor_3)],
            shaft_by_compressor={compressor_1: shaft_a, compressor_2: shaft_b, compressor_3: shaft_a},
        )
