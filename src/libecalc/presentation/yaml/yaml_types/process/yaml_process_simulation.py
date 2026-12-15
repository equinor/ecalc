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
from libecalc.presentation.yaml.yaml_types.yaml_timeline import TimelinePhaseReference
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


class YamlProcessScenario(YamlBase):
    name: Annotated[
        str,
        Field(
            title="NAME",
            description="Name of the scenario.",
        ),
    ]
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
        YamlCommonStreamDistribution | None,
        Field(
            title="STREAM_DISTRIBUTION",
            description="How the inlet stream is distributed to the active targets in this scenario. Left out when "
            "all TARGETS are INACTIVE.",
        ),
    ] = None


class YamlProcessSimulation(YamlBase):
    name: str
    targets: Annotated[
        list[InstanceReference],
        Field(title="TARGETS"),
    ]
    stream_distribution: Annotated[
        YamlStreamDistribution | None,
        Field(
            title="STREAM_DISTRIBUTION",
            description="How the inlet stream is distributed to the targets. Use either STREAM_DISTRIBUTION or "
            "SCENARIOS.",
        ),
    ] = None
    scenarios: Annotated[
        list[YamlProcessScenario] | None,
        Field(
            title="SCENARIOS",
            description="Use instead of STREAM_DISTRIBUTION when trains are off or the stream is distributed "
            "differently in different phases. Each scenario has its own STREAM_DISTRIBUTION.",
            min_length=1,
        ),
    ] = None
    constraints: Annotated[
        dict[InstanceReference, list[YamlProcessConstraint]],
        Field(
            title="CONSTRAINTS",
            description="Constraints per target. Key is pipeline name, value is list of constraints.",
        ),
    ]

    @model_validator(mode="after")
    def validate_stream_distribution(self):
        if self.stream_distribution is not None and self.scenarios is None:
            _validate_stream_distribution(self.stream_distribution, targets=self.targets)
        elif self.scenarios is not None and self.stream_distribution is None:
            _validate_scenarios(self.scenarios, targets=self.targets)
        else:
            raise ValueError("Use either STREAM_DISTRIBUTION or SCENARIOS.")
        return self


def _validate_scenarios(scenarios: list[YamlProcessScenario], targets: list[InstanceReference]) -> None:
    scenario_names = [scenario.name for scenario in scenarios]
    duplicates = sorted({name for name in scenario_names if scenario_names.count(name) > 1})
    if duplicates:
        raise ValueError(f"Scenario names must be unique: {', '.join(duplicates)}.")

    for scenario in scenarios:
        _validate_scenario(scenario, targets=targets)


def _validate_scenario(scenario: YamlProcessScenario, targets: list[InstanceReference]) -> None:
    # INACTIVE must be targets of the simulation.
    inactive = scenario.inactive or []
    unknown = [target for target in inactive if target not in targets]
    if unknown:
        raise ValueError(f"Scenario '{scenario.name}': INACTIVE {', '.join(unknown)} not in TARGETS.")

    # A stream distribution is needed exactly when some target is active.
    active_targets = [target for target in targets if target not in inactive]
    stream_distribution = scenario.stream_distribution
    if stream_distribution is None:
        if active_targets:
            raise ValueError(
                f"Scenario '{scenario.name}': STREAM_DISTRIBUTION is required when a target is active: "
                f"{', '.join(active_targets)}."
            )
        return
    if not active_targets:
        raise ValueError(
            f"Scenario '{scenario.name}': all TARGETS are INACTIVE, so STREAM_DISTRIBUTION must be left out."
        )

    # A target that is off in the whole scenario can not be used anywhere in its stream distribution.
    referenced: set[InstanceReference] = set()
    for setting in stream_distribution.settings:
        referenced.update(setting.rate_fractions, setting.inactive or [])
        for overflow in setting.overflow or []:
            referenced.update((overflow.from_reference, overflow.to_reference))
    in_stream_distribution = [target for target in inactive if target in referenced]
    if in_stream_distribution:
        raise ValueError(
            f"Scenario '{scenario.name}': {', '.join(in_stream_distribution)} is INACTIVE in the scenario and can "
            "not be in its STREAM_DISTRIBUTION."
        )

    # The stream distribution must cover the active targets, as for a simulation without scenarios.
    _validate_stream_distribution(
        stream_distribution,
        targets=active_targets,
        context=f"Scenario '{scenario.name}': ",
    )


def _validate_stream_distribution(
    stream_distribution: YamlCommonStreamDistribution | YamlIndividualStreamDistribution,
    targets: list[InstanceReference],
    context: str = "",
) -> None:
    match stream_distribution:
        case YamlCommonStreamDistribution():
            for setting_number, setting in enumerate(stream_distribution.settings, start=1):
                inactive = setting.inactive or []
                both = [target for target in inactive if target in setting.rate_fractions]
                if both:
                    raise ValueError(
                        f"{context}Common stream setting {setting_number}: {', '.join(both)} can not be in both "
                        "RATE_FRACTIONS and INACTIVE."
                    )
                validate_keys_match_targets(
                    keys=[*setting.rate_fractions, *inactive],
                    targets=targets,
                    subject=f"{context}RATE_FRACTIONS and INACTIVE in common stream setting {setting_number}",
                )
                for overflow in setting.overflow or []:
                    for reference in (overflow.from_reference, overflow.to_reference):
                        if reference not in targets:
                            raise ValueError(
                                f"{context}Common stream setting {setting_number}: OVERFLOW can not be to or from "
                                f"{reference}, which is not in TARGETS."
                            )
                        if reference in inactive:
                            raise ValueError(
                                f"{context}Common stream setting {setting_number}: OVERFLOW can not be to or from "
                                f"{reference}, which is INACTIVE."
                            )
        case YamlIndividualStreamDistribution():
            validate_keys_match_targets(
                keys=stream_distribution.inlet_streams,
                targets=targets,
                subject=f"{context}INLET_STREAMS",
            )
