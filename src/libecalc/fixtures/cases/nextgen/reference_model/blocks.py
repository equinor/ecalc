from dataclasses import dataclass, field
from typing import Any

_LISTS = (
    "sources",
    "units",
    "shafts",
    "compressors",
    "pumps",
    "pump_pipelines",
    "pump_simulations",
    "process_pipelines",
    "process_simulations",
)
_DEFINITIONS = ("performance_curves", "pump_models", "fluids", "compressor_models")
# Sources and units share one namespace in the energy network, so a name can only be used once across both
_NETWORK = ("sources", "units")


@dataclass(frozen=True)
class Contribution:
    """The parts a piece of a model adds to it."""

    sources: list[Any] = field(default_factory=list)
    units: list[Any] = field(default_factory=list)
    shafts: list[Any] = field(default_factory=list)
    compressors: list[Any] = field(default_factory=list)
    pumps: list[Any] = field(default_factory=list)
    pump_pipelines: list[Any] = field(default_factory=list)
    pump_simulations: list[Any] = field(default_factory=list)
    process_pipelines: list[Any] = field(default_factory=list)
    process_simulations: list[Any] = field(default_factory=list)
    performance_curves: dict[str, Any] = field(default_factory=dict)
    pump_models: dict[str, Any] = field(default_factory=dict)
    fluids: dict[str, Any] = field(default_factory=dict)
    compressor_models: dict[str, Any] = field(default_factory=dict)


def _merge_definitions(section: str, contributions: list[Contribution]) -> dict[str, Any]:
    merged: dict[str, Any] = {}
    for contribution in contributions:
        definitions = getattr(contribution, section)
        duplicated = merged.keys() & definitions.keys()
        if duplicated:
            raise ValueError(f"{section} defined more than once: {sorted(duplicated)}")
        merged |= definitions
    return merged


def _check_unique(namespace: str, items: list[Any]) -> None:
    names = [name for item in items if (name := getattr(item, "name", None))]
    duplicated = {name for name in names if names.count(name) > 1}
    if duplicated:
        raise ValueError(f"{namespace} defined more than once: {sorted(duplicated)}")


def _check_unique_drive_trains(units: list[Any]) -> None:
    shafts = [unit.shaft for unit in units if not getattr(unit, "name", None) and hasattr(unit, "shaft")]
    duplicated = {shaft for shaft in shafts if shafts.count(shaft) > 1}
    if duplicated:
        raise ValueError(f"shafts with more than one drive train: {sorted(duplicated)}")


def compose(contributions: list[Contribution]) -> Contribution:
    """Merge contributions in order. Fails on a name that is defined twice."""
    lists: dict[str, Any] = {
        section: [item for contribution in contributions for item in getattr(contribution, section)]
        for section in _LISTS
    }
    for section in _LISTS:
        if section not in _NETWORK:
            _check_unique(section, lists[section])
    _check_unique("sources and units", [item for section in _NETWORK for item in lists[section]])
    _check_unique_drive_trains(lists["units"])
    definitions: dict[str, Any] = {section: _merge_definitions(section, contributions) for section in _DEFINITIONS}
    return Contribution(**lists, **definitions)
