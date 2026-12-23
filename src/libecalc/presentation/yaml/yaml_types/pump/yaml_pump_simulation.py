import enum
from typing import Annotated, Literal

from pydantic import ConfigDict, Field

from libecalc.presentation.yaml.yaml_types import YamlBase
from libecalc.presentation.yaml.yaml_types.components.yaml_expression_type import YamlExpressionType
from libecalc.presentation.yaml.yaml_types.process.yaml_process_references import InstanceReference
from libecalc.presentation.yaml.yaml_types.pump.yaml_liquid_stream import YamlLiquidInletStream
from libecalc.presentation.yaml.yaml_types.yaml_pump import PumpReference
from libecalc.presentation.yaml.yaml_types.yaml_timeline import TimelinePhaseReference


class YamlPumpCommonStreamSetting(YamlBase):
    model_config = ConfigDict(title="PUMP_COMMON_STREAM_SETTING")

    rate_fractions: Annotated[
        dict[InstanceReference, YamlExpressionType],
        Field(
            title="RATE_FRACTIONS",
            description="Fraction of the inlet stream rate to each active target. Key is the pump pipeline name in "
            "TARGETS.",
        ),
    ]
    inactive: Annotated[
        list[InstanceReference] | None,
        Field(
            title="INACTIVE",
            description="Targets that are off under this setting. They get no stream and are not simulated. "
            "Each target is either in RATE_FRACTIONS or in INACTIVE, except the ones that are INACTIVE in the "
            "scenario.",
        ),
    ] = None


class YamlPumpCommonStreamDistribution(YamlBase):
    model_config = ConfigDict(title="PUMP_COMMON_STREAM_DISTRIBUTION")

    method: Literal["COMMON_STREAM"]
    inlet_stream: Annotated[
        YamlLiquidInletStream,
        Field(title="INLET_STREAM", description="The stream shared by the targets."),
    ]
    settings: Annotated[
        list[YamlPumpCommonStreamSetting],
        Field(
            title="SETTINGS",
            description="Ordered settings. The first setting where every active pump is within its chart and meets its "
            "OUTLET_PRESSURE is used, else the last one.",
        ),
    ]


class YamlPumpIndividualStreamDistribution(YamlBase):
    model_config = ConfigDict(title="PUMP_INDIVIDUAL_STREAM_DISTRIBUTION")

    method: Literal["INDIVIDUAL_STREAMS"]
    inlet_streams: Annotated[
        dict[InstanceReference, YamlLiquidInletStream],
        Field(
            title="INLET_STREAMS",
            description="The inlet stream of each active target. Key is the pump pipeline name in TARGETS.",
        ),
    ]


YamlPumpStreamDistribution = Annotated[
    YamlPumpCommonStreamDistribution | YamlPumpIndividualStreamDistribution,
    Field(discriminator="method"),
]


class YamlPumpPressureControl(enum.StrEnum):
    DOWNSTREAM_CHOKE = "DOWNSTREAM_CHOKE"
    NONE = "NONE"


class YamlPumpConstraint(YamlBase):
    model_config = ConfigDict(title="PUMP_CONSTRAINT")

    process_unit: Annotated[
        PumpReference | None,
        Field(
            title="PROCESS_UNIT",
            description="The PUMP of a pump process unit in this pipeline. If omitted, the constraint applies at the "
            "pipeline outlet, after the last pump.",
        ),
    ] = None
    outlet_pressure: Annotated[
        YamlExpressionType,
        Field(
            title="OUTLET_PRESSURE",
            description="Requested outlet pressure [bara].",
        ),
    ]
    pressure_control: Annotated[
        YamlPumpPressureControl,
        Field(
            title="PRESSURE_CONTROL",
            description="How to meet OUTLET_PRESSURE when the pump cannot run at a head low enough for it. "
            "DOWNSTREAM_CHOKE: a choke after the pump drops the excess discharge pressure. NONE: no choke, so the "
            "discharge pressure may be above OUTLET_PRESSURE. Defaults to NONE.",
        ),
    ] = YamlPumpPressureControl.NONE


class YamlPumpScenario(YamlBase):
    model_config = ConfigDict(title="PUMP_SCENARIO")

    name: Annotated[str, Field(title="NAME", description="Name of the scenario.")]
    active_when: Annotated[
        list[TimelinePhaseReference],
        Field(
            title="ACTIVE_WHEN",
            description="Phases in TIMELINE.PHASES where the scenario is used. The scenario is active in a period "
            "when any of the phases is active. Exactly one scenario must be active in each period.",
            min_length=1,
        ),
    ]
    inactive: Annotated[
        list[InstanceReference] | None,
        Field(
            title="INACTIVE",
            description="Targets that are off in this scenario. They get no stream and are not simulated, and are "
            "left out of the STREAM_DISTRIBUTION of the scenario.",
        ),
    ] = None
    stream_distribution: Annotated[
        YamlPumpStreamDistribution | None,
        Field(
            title="STREAM_DISTRIBUTION",
            description="How the inlet rate is distributed over the active targets in this scenario. Left out when "
            "all TARGETS are INACTIVE.",
        ),
    ] = None


class YamlPumpSimulation(YamlBase):
    model_config = ConfigDict(title="PUMP_SIMULATION")

    name: Annotated[str, Field(title="NAME", description="Name of the pump simulation.")]
    targets: Annotated[
        list[InstanceReference],
        Field(title="TARGETS", description="The pump pipelines in PUMP_PIPELINES to simulate together."),
    ]
    stream_distribution: Annotated[
        YamlPumpStreamDistribution | None,
        Field(
            title="STREAM_DISTRIBUTION",
            description="How the inlet rate is distributed over the targets. Use either STREAM_DISTRIBUTION or "
            "SCENARIOS.",
        ),
    ] = None
    scenarios: Annotated[
        list[YamlPumpScenario] | None,
        Field(
            title="SCENARIOS",
            description="Use instead of STREAM_DISTRIBUTION when pumps are off or the inlet rate is distributed "
            "differently in different phases. Each scenario has its own STREAM_DISTRIBUTION.",
            min_length=1,
        ),
    ] = None
    constraints: Annotated[
        dict[InstanceReference, list[YamlPumpConstraint]],
        Field(title="CONSTRAINTS", description="Constraints per target. Key is the pump pipeline name."),
    ]
