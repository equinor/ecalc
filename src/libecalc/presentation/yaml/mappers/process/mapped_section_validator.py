from collections.abc import Mapping, Sequence

from libecalc.common.errors.ecalc_validation_error import EcalcValidationException
from libecalc.ecalc_model.equipment.equipment_id import EquipmentId
from libecalc.ecalc_model.equipment.shaft_equipment import ShaftEquipment
from libecalc.ecalc_model.process.process_units import (
    TimeSeriesCompressorProcessUnit,
    TimeSeriesMixerProcessUnit,
    TimeSeriesSplitterProcessUnit,
)
from libecalc.presentation.yaml.mappers.process.process_partitioner import MappedSection
from libecalc.process.process_solver.anti_surge.anti_surge_strategy import AntiSurgeType

_PRESSURE_CONTROL_REQUIRES_ANTI_SURGE = {
    "COMMON_ASV": AntiSurgeType.COMMON_ASV,
    "INDIVIDUAL_ASV_RATE": AntiSurgeType.INDIVIDUAL_ASV,
    "INDIVIDUAL_ASV_PRESSURE": AntiSurgeType.INDIVIDUAL_ASV,
}


class MappedSectionValidator:
    """Validates section strategies and unit composition. Operates on process sections only."""

    def validate(
        self,
        sections: Sequence[MappedSection],
        shaft_by_compressor: Mapping[EquipmentId, ShaftEquipment],
    ) -> None:
        for s in sections:
            self._validate_section_has_compressor(s)
            self._validate_strategy_compatibility(s)
            self._validate_anti_surge_vs_compressors(s)
            self._validate_common_asv_units(s)
        for shaft_sections in self._group_by_shaft(sections, shaft_by_compressor):
            self._validate_choke_placement(shaft_sections)

    def _group_by_shaft(
        self,
        sections: Sequence[MappedSection],
        shaft_by_compressor: Mapping[EquipmentId, ShaftEquipment],
    ) -> list[list[MappedSection]]:
        groups: dict[EquipmentId, list[MappedSection]] = {}
        previous_shaft_id: EquipmentId | None = None
        for s in sections:
            shafts = {
                shaft.get_id(): shaft
                for shaft in (
                    shaft_by_compressor[u.compressor_equipment_id]
                    for u in s.process_units
                    if isinstance(u, TimeSeriesCompressorProcessUnit)
                )
            }
            if len(shafts) > 1:
                raise EcalcValidationException(
                    f"Compressors on different shafts cannot share a section, "
                    f"add a constraint between them. See {self._section_location(s)}."
                )
            shaft_id, shaft = next(iter(shafts.items()))
            if shaft_id in groups and shaft_id != previous_shaft_id:
                raise EcalcValidationException(
                    f"Shaft '{shaft.name}' is used in separate parts of the pipeline. "
                    "Compressors on the same shaft must be next to each other."
                )
            groups.setdefault(shaft_id, []).append(s)
            previous_shaft_id = shaft_id
        return list(groups.values())

    def _validate_choke_placement(self, shaft_sections: Sequence[MappedSection]) -> None:
        for s in shaft_sections[1:]:
            if s.constraint.pressure_control == "UPSTREAM_CHOKE":
                raise EcalcValidationException(
                    f"UPSTREAM_CHOKE can only be used for the first section on a shaft. See {self._section_location(s)}."
                )
        for s in shaft_sections[:-1]:
            if s.constraint.pressure_control == "DOWNSTREAM_CHOKE":
                raise EcalcValidationException(
                    f"DOWNSTREAM_CHOKE can only be used for the last section on a shaft. See {self._section_location(s)}."
                )

    @staticmethod
    def _validate_strategy_compatibility(s: MappedSection) -> None:
        required = _PRESSURE_CONTROL_REQUIRES_ANTI_SURGE.get(s.constraint.pressure_control)
        if required and s.constraint.anti_surge != required:
            raise EcalcValidationException(
                f"PRESSURE_CONTROL '{s.constraint.pressure_control}' requires ANTI_SURGE '{required}', got '{s.constraint.anti_surge}'"
            )

    def _validate_anti_surge_vs_compressors(self, s: MappedSection) -> None:
        location = self._section_location(s)
        has_compressors = any(isinstance(u, TimeSeriesCompressorProcessUnit) for u in s.process_units)
        if has_compressors and s.constraint.anti_surge is AntiSurgeType.NO_ASV:
            raise EcalcValidationException(
                f"'{s.constraint.anti_surge}' cannot be used for {location}. Sections with compressors must use "
                f" COMMON_ASV or INDIVIDUAL_ASV anti-surge."
            )
        if not has_compressors and s.constraint.anti_surge is not AntiSurgeType.NO_ASV:
            raise EcalcValidationException(
                f"'{s.constraint.anti_surge}' cannot be used for {location}. Sections without cannot have anti-surge."
            )

    def _validate_section_has_compressor(self, s: MappedSection) -> None:
        if not any(isinstance(u, TimeSeriesCompressorProcessUnit) for u in s.process_units):
            raise EcalcValidationException(
                f"Process sections without compressors are not supported yet for {self._section_location(s)}."
            )

    def _validate_common_asv_units(self, s: MappedSection) -> None:
        location = self._section_location(s)
        if s.constraint.anti_surge == "COMMON_ASV" and any(
            isinstance(u, (TimeSeriesMixerProcessUnit, TimeSeriesSplitterProcessUnit)) for u in s.process_units
        ):
            raise EcalcValidationException(
                f"COMMON_ASV cannot be used for {location} because the section contains a mixer or splitter."
            )

    @staticmethod
    def _section_location(section: MappedSection) -> str:
        if section.constraint.process_unit is not None:
            return f"constraint at process unit '{section.constraint.process_unit}'"
        return "constraint at pipeline outlet"
