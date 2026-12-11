from collections.abc import Iterable
from typing import Annotated, Literal

from pydantic import Field

from libecalc.presentation.yaml.yaml_types import YamlBase
from libecalc.presentation.yaml.yaml_types.components.yaml_expression_type import YamlExpressionType
from libecalc.presentation.yaml.yaml_types.process.yaml_process_references import InstanceReference
from libecalc.presentation.yaml.yaml_types.streams.yaml_inlet_stream import YamlInletStream


class YamlOverflow(YamlBase):
    from_reference: InstanceReference
    to_reference: InstanceReference


class YamlCommonStreamSetting(YamlBase):
    rate_fractions: Annotated[
        dict[InstanceReference, YamlExpressionType],
        Field(
            title="RATE_FRACTIONS",
            description="Fraction of the inlet stream rate to each active target. Key is the pipeline name in TARGETS.",
        ),
    ]
    inactive: Annotated[
        list[InstanceReference] | None,
        Field(
            title="INACTIVE",
            description="Targets that are off under this setting. They get no stream and are not simulated. "
            "Each target in TARGETS is either in RATE_FRACTIONS or in INACTIVE.",
        ),
    ] = None
    overflow: list[YamlOverflow] | None = None


class YamlCommonStreamDistribution(YamlBase):
    method: Literal["COMMON_STREAM"]
    inlet_stream: InstanceReference | YamlInletStream
    settings: list[YamlCommonStreamSetting]


class YamlIndividualStreamDistribution(YamlBase):
    method: Literal["INDIVIDUAL_STREAMS"]
    inlet_streams: Annotated[
        dict[InstanceReference, InstanceReference | YamlInletStream],
        Field(
            title="INLET_STREAMS",
            description="The inlet stream of each target. Key is the pipeline name in TARGETS.",
        ),
    ]


YamlStreamDistribution = Annotated[
    YamlCommonStreamDistribution | YamlIndividualStreamDistribution, Field(discriminator="method")
]


def validate_keys_match_targets(keys: Iterable[str], targets: Iterable[str], subject: str) -> None:
    """Values given per target, such as RATE_FRACTIONS, must name each target in TARGETS exactly once."""
    target_names = list(targets)
    key_names = list(keys)
    missing = [target for target in target_names if target not in key_names]
    unknown = [key for key in key_names if key not in target_names]
    if not missing and not unknown:
        return

    problems = []
    if missing:
        problems.append(f"missing {', '.join(missing)}")
    if unknown:
        problems.append(f"{', '.join(unknown)} not in TARGETS")
    raise ValueError(
        f"{subject} must have one entry per target in TARGETS ({', '.join(target_names)}): {'; '.join(problems)}."
    )
