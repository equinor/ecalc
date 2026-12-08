from enum import StrEnum
from typing import Annotated, Literal, Self, assert_never

from pydantic import ConfigDict, Field, model_validator

from libecalc.presentation.yaml.yaml_types import YamlBase
from libecalc.presentation.yaml.yaml_types.process.yaml_process_references import (
    DefinitionReference,
    validate_definition_reference_or_inline_model,
)
from libecalc.presentation.yaml.yaml_types.process.yaml_process_units import YamlPressureDropperDefinition
from libecalc.presentation.yaml.yaml_types.pump.yaml_pump_model import YamlPumpModel
from libecalc.presentation.yaml.yaml_types.yaml_pump import PumpReference
from libecalc.presentation.yaml.yaml_types.yaml_timeline import TimelineEventReference

PumpModelOrReference = Annotated[
    DefinitionReference | YamlPumpModel,
    validate_definition_reference_or_inline_model(YamlPumpModel),
]


class YamlPumpProcessUnit(YamlBase):
    """A pump from PUMPS, run with a pump model."""

    model_config = ConfigDict(title="PUMP_PROCESS_UNIT")

    type: Literal["PUMP"]
    pump: Annotated[
        PumpReference,
        Field(title="PUMP", description="Reference to a pump defined in PUMPS."),
    ]
    model: Annotated[
        PumpModelOrReference,
        Field(title="MODEL", description="The pump model, a reference to DEFINITIONS.PUMP_MODELS or inline."),
    ]


YamlPumpPipelineUnit = Annotated[
    YamlPumpProcessUnit | YamlPressureDropperDefinition,
    Field(discriminator="type"),
]


class PumpPipelineEventAction(StrEnum):
    CHANGE = "CHANGE"


class PumpPipelineEventChangeType(StrEnum):
    REBUNDLE = "REBUNDLE"


class YamlPumpPipelineChange(YamlBase):
    model_config = ConfigDict(title="PUMP_PIPELINE_CHANGE")

    type: Annotated[
        PumpPipelineEventAction,
        Field(title="TYPE", description="Action to perform. Only CHANGE is supported."),
    ]
    change_target: Annotated[
        PumpReference,
        Field(
            title="CHANGE_TARGET",
            description="Name of the PUMP of a pump process unit in this pipeline, from PUMPS.",
        ),
    ]
    change_to: Annotated[
        PumpModelOrReference,
        Field(
            title="CHANGE_TO",
            description="The pump model to use from the event on.",
        ),
    ]
    change_type: Annotated[
        PumpPipelineEventChangeType,
        Field(
            title="CHANGE_TYPE",
            description="Nature of the change, e.g. REBUNDLE (chart change, same physical pump).",
        ),
    ]
    ref: Annotated[
        TimelineEventReference,
        Field(
            title="REF",
            description="Reference to an event in TIMELINE.EVENTS. The change takes effect from the event date.",
        ),
    ]


class YamlPumpPipeline(YamlBase):
    model_config = ConfigDict(title="PUMP_PIPELINE")

    name: Annotated[str, Field(title="NAME", description="Name of the pump pipeline.")]
    process_units: Annotated[
        list[YamlPumpPipelineUnit],
        Field(title="PROCESS_UNITS", description="The process units in flow order, each given by its TYPE."),
    ]
    changes: Annotated[
        list[YamlPumpPipelineChange],
        Field(
            title="CHANGES",
            description="Changes to the pipeline over time, such as rebundling a pump. Each change takes effect "
            "from the date of its referenced TIMELINE.EVENTS entry.",
        ),
    ] = []

    @property
    def pumps(self) -> list[PumpReference]:
        """The pumps placed in this pipeline, in flow order."""
        return [unit.pump for unit in self.process_units if isinstance(unit, YamlPumpProcessUnit)]

    @model_validator(mode="after")
    def validate_changes(self) -> Self:
        """Rules for changes that need only this pipeline. Each change type defines its own rule."""
        pumps = self.pumps
        for change in self.changes:
            match change.change_type:
                case PumpPipelineEventChangeType.REBUNDLE:
                    if change.change_target not in pumps:
                        raise ValueError(
                            f"REBUNDLE change targets '{change.change_target}', which is not a pump in pipeline "
                            f"'{self.name}'. Pumps in this pipeline: {', '.join(pumps) or 'none'}."
                        )
                case _:
                    assert_never(change.change_type)
        return self
