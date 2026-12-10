import enum
from typing import Annotated, Literal

from pydantic import ConfigDict, Field, model_validator

from libecalc.presentation.yaml.yaml_types import YamlBase
from libecalc.presentation.yaml.yaml_types.components.yaml_expression_type import YamlExpressionType
from libecalc.presentation.yaml.yaml_types.process.yaml_process_references import InstanceReference
from libecalc.presentation.yaml.yaml_types.process.yaml_stream_distribution import validate_keys_match_targets
from libecalc.presentation.yaml.yaml_types.pump.yaml_liquid_stream import YamlLiquidInletStream
from libecalc.presentation.yaml.yaml_types.yaml_pump import PumpReference


class YamlPumpCommonStreamSetting(YamlBase):
    model_config = ConfigDict(title="PUMP_COMMON_STREAM_SETTING")

    rate_fractions: Annotated[
        dict[InstanceReference, YamlExpressionType],
        Field(
            title="RATE_FRACTIONS",
            description="Fraction of the inlet stream rate to each target. Key is the pump pipeline name in TARGETS.",
        ),
    ]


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
            description="Ordered settings. The first setting where every pump is within its chart is used.",
        ),
    ]


class YamlPumpIndividualStreamDistribution(YamlBase):
    model_config = ConfigDict(title="PUMP_INDIVIDUAL_STREAM_DISTRIBUTION")

    method: Literal["INDIVIDUAL_STREAMS"]
    inlet_streams: Annotated[
        dict[InstanceReference, YamlLiquidInletStream],
        Field(
            title="INLET_STREAMS",
            description="The inlet stream of each target. Key is the pump pipeline name in TARGETS.",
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
            description="Requested outlet pressure [bara]. Greater than 0 in periods where the pump pipeline may get "
            "a rate, and 0 or greater in the other periods. A pump with no rate does not run, and its outlet is at "
            "its inlet pressure.",
        ),
    ]
    pressure_control: Annotated[
        YamlPumpPressureControl,
        Field(
            title="PRESSURE_CONTROL",
            description="How to meet OUTLET_PRESSURE when the pump cannot run at a head low enough for it. "
            "DOWNSTREAM_CHOKE: a choke after the pump drops the discharge pressure to OUTLET_PRESSURE. NONE: no "
            "choke, so the discharge pressure may be above OUTLET_PRESSURE. Defaults to NONE.",
        ),
    ] = YamlPumpPressureControl.NONE


class YamlPumpSimulation(YamlBase):
    model_config = ConfigDict(title="PUMP_SIMULATION")

    name: Annotated[str, Field(title="NAME", description="Name of the pump simulation.")]
    targets: Annotated[
        list[InstanceReference],
        Field(title="TARGETS", description="The pump pipelines in PUMP_PIPELINES to simulate together."),
    ]
    stream_distribution: Annotated[
        YamlPumpStreamDistribution,
        Field(title="STREAM_DISTRIBUTION", description="How the inlet rate is distributed over the targets."),
    ]
    constraints: Annotated[
        dict[InstanceReference, list[YamlPumpConstraint]],
        Field(title="CONSTRAINTS", description="Constraints per target. Key is the pump pipeline name."),
    ]

    @model_validator(mode="after")
    def validate_stream_distribution(self):
        match self.stream_distribution:
            case YamlPumpCommonStreamDistribution():
                for setting_number, setting in enumerate(self.stream_distribution.settings, start=1):
                    validate_keys_match_targets(
                        keys=setting.rate_fractions,
                        targets=self.targets,
                        subject=f"RATE_FRACTIONS in common stream setting {setting_number}",
                    )
            case YamlPumpIndividualStreamDistribution():
                validate_keys_match_targets(
                    keys=self.stream_distribution.inlet_streams,
                    targets=self.targets,
                    subject="INLET_STREAMS",
                )

        return self
