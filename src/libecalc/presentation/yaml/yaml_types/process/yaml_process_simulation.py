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
from libecalc.process.process_solver.anti_surge.anti_surge_strategy import AntiSurgeType
from libecalc.process.process_solver.pressure_control.pressure_control_strategy import PressureControlType


class YamlProcessConstraint(YamlBase):
    process_unit: Annotated[
        InstanceReference | None,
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


class YamlProcessSimulation(YamlBase):
    name: str
    targets: Annotated[
        list[InstanceReference],
        Field(title="TARGETS"),
    ]
    stream_distribution: YamlStreamDistribution
    constraints: Annotated[
        dict[InstanceReference, list[YamlProcessConstraint]],
        Field(
            title="CONSTRAINTS",
            description="Constraints per target. Key is pipeline name, value is list of constraints.",
        ),
    ]

    @model_validator(mode="after")
    def validate_stream_distribution(self):
        match self.stream_distribution:
            case YamlCommonStreamDistribution():
                for setting_number, setting in enumerate(self.stream_distribution.settings, start=1):
                    inactive = setting.inactive or []
                    both = [target for target in inactive if target in setting.rate_fractions]
                    if both:
                        raise ValueError(
                            f"Common stream setting {setting_number}: {', '.join(both)} can not be in both "
                            "RATE_FRACTIONS and INACTIVE."
                        )
                    validate_keys_match_targets(
                        keys=[*setting.rate_fractions, *inactive],
                        targets=self.targets,
                        subject=f"RATE_FRACTIONS and INACTIVE in common stream setting {setting_number}",
                    )
                    for overflow in setting.overflow or []:
                        for reference in (overflow.from_reference, overflow.to_reference):
                            if reference not in self.targets:
                                raise ValueError(
                                    f"Common stream setting {setting_number}: OVERFLOW can not be to or from "
                                    f"{reference}, which is not in TARGETS."
                                )
                            if reference in inactive:
                                raise ValueError(
                                    f"Common stream setting {setting_number}: OVERFLOW can not be to or from "
                                    f"{reference}, which is INACTIVE."
                                )
            case YamlIndividualStreamDistribution():
                validate_keys_match_targets(
                    keys=self.stream_distribution.inlet_streams,
                    targets=self.targets,
                    subject="INLET_STREAMS",
                )

        return self
