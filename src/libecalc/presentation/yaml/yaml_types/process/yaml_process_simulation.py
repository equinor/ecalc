from typing import Annotated

from pydantic import Field, model_validator

from libecalc.presentation.yaml.yaml_types import YamlBase
from libecalc.presentation.yaml.yaml_types.components.yaml_expression_type import YamlExpressionType
from libecalc.presentation.yaml.yaml_types.process.yaml_process_references import (
    InstanceReference,
)
from libecalc.presentation.yaml.yaml_types.process.yaml_stream_distribution import (
    YamlCommonStreamDistribution,
    YamlIndividualStreamDistribution,
    YamlStreamDistribution,
    validate_keys_match_targets,
)
from libecalc.presentation.yaml.yaml_types.yaml_compressor import CompressorReference
from libecalc.process.process_solver.anti_surge.anti_surge_strategy import AntiSurgeType
from libecalc.process.process_solver.pressure_control.pressure_control_strategy import PressureControlType


class YamlProcessConstraint(YamlBase):
    process_unit: Annotated[
        CompressorReference | None,
        Field(
            title="PROCESS_UNIT",
            description="The COMPRESSOR of a compressor process unit in this pipeline. The pipeline is split after "
            "it. If omitted, the constraint applies at the pipeline outlet.",
        ),
    ] = None
    outlet_pressure: Annotated[
        YamlExpressionType,
        Field(
            title="OUTLET_PRESSURE",
            description="Target outlet pressure [bara].",
        ),
    ]
    pressure_control: Annotated[
        PressureControlType,
        Field(
            title="PRESSURE_CONTROL",
            description="How to meet the target pressure at this constraint point.",
        ),
    ]
    anti_surge: Annotated[
        AntiSurgeType,
        Field(
            title="ANTI_SURGE",
            description="Anti-surge strategy to keep the compressor train within safe operating capacity.",
        ),
    ]


class YamlProcessTarget(YamlBase):
    constraints: Annotated[
        list[YamlProcessConstraint],
        Field(
            title="CONSTRAINTS",
            description="Constraints for this process pipeline.",
        ),
    ]


class YamlProcessSimulation(YamlBase):
    name: str
    targets: Annotated[
        dict[InstanceReference, YamlProcessTarget],
        Field(
            title="TARGETS",
            description="The process pipelines in PROCESS_PIPELINES to simulate together. Key is the pipeline name.",
        ),
    ]
    stream_distribution: YamlStreamDistribution

    @model_validator(mode="after")
    def validate_stream_distribution(self):
        match self.stream_distribution:
            case YamlCommonStreamDistribution():
                for setting_number, setting in enumerate(self.stream_distribution.settings, start=1):
                    validate_keys_match_targets(
                        keys=setting.rate_fractions,
                        targets=self.targets,
                        subject=f"RATE_FRACTIONS in common stream setting {setting_number}",
                    )
            case YamlIndividualStreamDistribution():
                validate_keys_match_targets(
                    keys=self.stream_distribution.inlet_streams,
                    targets=self.targets,
                    subject="INLET_STREAMS",
                )

        return self
