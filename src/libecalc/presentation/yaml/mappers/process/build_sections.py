from collections.abc import Mapping

from libecalc.ecalc_model.equipment.equipment_id import EquipmentId
from libecalc.ecalc_model.equipment.shaft_equipment import ShaftEquipment
from libecalc.ecalc_model.process.process_units import TimeSeriesProcessUnit
from libecalc.presentation.yaml.mappers.process.mapped_section_validator import MappedSectionValidator
from libecalc.presentation.yaml.mappers.process.process_partitioner import (
    MappedSection,
    ProcessPartitioner,
)
from libecalc.presentation.yaml.mappers.process.section_assembly import AssembledSection, assemble_process_section
from libecalc.presentation.yaml.yaml_types.process.yaml_process_references import InstanceReference
from libecalc.presentation.yaml.yaml_types.process.yaml_process_simulation import YamlProcessConstraint
from libecalc.process.process_pipeline.process_unit import ProcessUnitId


class ProcessSectionBuilder:
    """
    Partition → validate → assemble.

    To move section building to the backend, call `partition_and_validate` from core and
    have the backend invoke `assemble_section` over the returned sections.
    """

    def __init__(self):
        self._partitioner = ProcessPartitioner()
        self._validator = MappedSectionValidator()

    def partition_and_validate(
        self,
        process_unit_map: dict[ProcessUnitId, TimeSeriesProcessUnit],
        unit_name_to_id: dict[InstanceReference, ProcessUnitId],
        pipeline_constraints: list[YamlProcessConstraint],
        shaft_by_compressor: Mapping[EquipmentId, ShaftEquipment],
    ) -> list[MappedSection]:
        sections = self._partitioner.partition(
            process_unit_map=process_unit_map,
            unit_name_to_id=unit_name_to_id,
            pipeline_constraints=pipeline_constraints,
        )
        self._validator.validate(sections, shaft_by_compressor)
        return sections

    @staticmethod
    def assemble_sections(mapped_sections: list[MappedSection]) -> list[AssembledSection]:
        return [
            assemble_process_section(
                process_units=s.process_units,
                anti_surge=s.constraint.anti_surge,
                pressure_control=s.constraint.pressure_control,
            )
            for s in mapped_sections
        ]
