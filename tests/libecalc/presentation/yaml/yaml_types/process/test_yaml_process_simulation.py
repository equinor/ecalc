import pytest
from pydantic import ValidationError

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
        match="RATE_FRACTIONS in common stream setting 1 must have one entry per target in TARGETS "
        r"\(train_a, train_b\): missing train_b\.",
    ):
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
