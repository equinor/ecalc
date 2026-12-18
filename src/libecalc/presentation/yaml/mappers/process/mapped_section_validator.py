from collections.abc import Mapping, Sequence

from libecalc.common.errors.ecalc_validation_error import EcalcValidationException
from libecalc.ecalc_model.equipment.equipment_id import EquipmentId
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
        shaft_by_compressor: Mapping[EquipmentId, EquipmentId],
    ) -> None:
        for s in sections:
            self._validate_section_has_compressor(s)
            self._validate_strategy_compatibility(s)
            self._validate_anti_surge_vs_compressors(s)
            self._validate_common_asv_units(s)
        self._validate_one_shaft_per_section(sections, shaft_by_compressor)

    def _validate_one_shaft_per_section(
        self,
        sections: Sequence[MappedSection],
        shaft_by_compressor: Mapping[EquipmentId, EquipmentId],
    ) -> None:
        shafts_in_order: list[EquipmentId] = []
        for s in sections:
            section_shafts = {
                shaft_by_compressor[u.compressor_equipment_id]
                for u in s.process_units
                if isinstance(u, TimeSeriesCompressorProcessUnit)
            }
            if len(section_shafts) > 1:
                raise EcalcValidationException(
                    f"Compressors on different shafts cannot share a section, "
                    f"add a constraint between them. See {self._section_location(s)}."
                )
            shaft = next(iter(section_shafts), None)
            if shaft is not None and shaft in shafts_in_order[:-1]:
                raise EcalcValidationException(
                    f"Shaft '{shaft}' is used in separate parts of the pipeline. "
                    "Compressors on the same shaft must be next to each other."
                )
            if shaft is not None and (not shafts_in_order or shafts_in_order[-1] != shaft):
                shafts_in_order.append(shaft)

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
