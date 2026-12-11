import pytest
from pydantic import ValidationError

from libecalc.presentation.yaml.yaml_types.process.yaml_stream_distribution import YamlOverflow
from libecalc.testing.process_builders import (
    YamlCommonStreamDistributionBuilder,
    YamlIndividualStreamDistributionBuilder,
    YamlInletStreamBuilder,
    YamlProcessSimulationBuilder,
)


def _simulation_with_targets_a_and_b(stream_distribution) -> YamlProcessSimulationBuilder:
    return (
        YamlProcessSimulationBuilder()
        .with_name("simulation")
        .with_target("train_a")
        .with_target("train_b")
        .with_stream_distribution(stream_distribution)
    )


def test_common_stream_rate_fractions_are_keyed_by_target():
    stream_distribution = (
        YamlCommonStreamDistributionBuilder()
        .with_test_data()
        .with_rate_fractions({"train_b": 0.4, "train_a": 0.6})
        .validate()
    )

    simulation = _simulation_with_targets_a_and_b(stream_distribution).validate()

    assert simulation.stream_distribution.settings[0].rate_fractions == {"train_b": 0.4, "train_a": 0.6}


def test_common_stream_requires_a_rate_fraction_for_each_target():
    stream_distribution = (
        YamlCommonStreamDistributionBuilder().with_test_data().with_rate_fractions({"train_a": 1.0}).validate()
    )

    with pytest.raises(
        ValidationError,
        match="RATE_FRACTIONS and INACTIVE in common stream setting 1 must have one entry per target in TARGETS "
        r"\(train_a, train_b\): missing train_b\.",
    ):
        _simulation_with_targets_a_and_b(stream_distribution).validate()


def test_common_stream_rejects_target_in_both_rate_fractions_and_inactive():
    stream_distribution = (
        YamlCommonStreamDistributionBuilder()
        .with_test_data()
        .with_rate_fractions({"train_a": 1.0, "train_b": 0.0}, inactive=["train_b"])
        .validate()
    )

    with pytest.raises(ValidationError, match="train_b can not be in both RATE_FRACTIONS and INACTIVE"):
        _simulation_with_targets_a_and_b(stream_distribution).validate()


def test_common_stream_rejects_overflow_with_inactive_target():
    stream_distribution = (
        YamlCommonStreamDistributionBuilder()
        .with_test_data()
        .with_rate_fractions(
            {"train_a": 1.0},
            inactive=["train_b"],
            overflow=[YamlOverflow(from_reference="train_a", to_reference="train_b")],
        )
        .validate()
    )

    with pytest.raises(ValidationError, match="OVERFLOW can not be to or from train_b, which is INACTIVE"):
        _simulation_with_targets_a_and_b(stream_distribution).validate()


def test_common_stream_rejects_rate_fraction_for_unknown_target():
    stream_distribution = (
        YamlCommonStreamDistributionBuilder()
        .with_test_data()
        .with_rate_fractions({"train_a": 0.5, "train_b": 0.25, "train_c": 0.25})
        .validate()
    )

    with pytest.raises(ValidationError, match=r"train_c not in TARGETS\."):
        _simulation_with_targets_a_and_b(stream_distribution).validate()


def test_individual_streams_requires_an_inlet_stream_for_each_target():
    stream_distribution = (
        YamlIndividualStreamDistributionBuilder()
        .with_inlet_streams({"train_a": YamlInletStreamBuilder().with_test_data().validate()})
        .validate()
    )

    with pytest.raises(
        ValidationError,
        match=r"INLET_STREAMS must have one entry per target in TARGETS \(train_a, train_b\): missing train_b\.",
    ):
        _simulation_with_targets_a_and_b(stream_distribution).validate()
