import uuid
from collections.abc import Mapping

import pytest

from libecalc.ecalc_model.process.pump.pump_simulation import (
    PumpCommonStreamDistributionConfig,
    PumpCommonStreamSettings,
    PumpIndividualStreamDistributionConfig,
    PumpProblem,
    PumpProblemId,
    PumpSimulation,
    PumpSimulationId,
)
from libecalc.ecalc_model.time_series_configuration import TimeSeriesPressureDropperConfiguration
from libecalc.ecalc_model.validation import InvalidEcalcModelException
from libecalc.presentation.yaml.domain.expression_time_series_flow_rate import InvalidFlowRateException
from libecalc.process.process_pipeline.process_pipeline import ProcessPipelineId
from libecalc.process.process_pipeline.process_unit import ProcessUnitId
from libecalc.process.stream_distribution.common_stream_distribution import Overflow


@pytest.fixture
def pump_pipeline(pump_pipeline_factory):
    return pump_pipeline_factory()


@pytest.fixture
def pump_problem(pump_problem_factory, pump_pipeline):
    return pump_problem_factory(pump_pipeline)


@pytest.fixture
def make_common_distribution(liquid_stream_factory, expression_factory):
    """A common stream distribution with one setting, which has the given rate fraction for each pump pipeline."""

    def create(fractions: Mapping[ProcessPipelineId, float], overflow=()) -> PumpCommonStreamDistributionConfig:
        return PumpCommonStreamDistributionConfig(
            inlet_stream=liquid_stream_factory(),
            settings=[
                PumpCommonStreamSettings(
                    rate_fractions={
                        pump_pipeline_id: expression_factory(fraction)
                        for pump_pipeline_id, fraction in fractions.items()
                    },
                    overflow=list(overflow),
                )
            ],
        )

    return create


def _by_pipeline(*pump_problems: PumpProblem) -> dict[ProcessPipelineId, list[PumpProblem]]:
    grouped: dict[ProcessPipelineId, list[PumpProblem]] = {}
    for pump_problem in pump_problems:
        grouped.setdefault(pump_problem.get_pump_pipeline_id(), []).append(pump_problem)
    return grouped


def test_pump_problem_references_pipeline(pump_problem, pump_pipeline):
    choke = pump_pipeline.get_process_units()[-2]
    constraint = pump_problem.get_constraint()

    assert pump_problem.get_pump_pipeline_id() == pump_pipeline.get_id()
    assert constraint.target_process_unit_id == choke.get_id()
    assert constraint.target_process_connection_id == pump_pipeline.get_process_unit_connections()[-1].get_id()
    assert constraint.outlet_pressure.get_masked_values() == [150.0, 200.0]


def test_pump_problem_keeps_given_id(pump_problem):
    pump_problem_id = PumpProblemId(uuid.uuid4())

    problem = PumpProblem(
        constraint=pump_problem.get_constraint(),
        pump_pipeline_id=pump_problem.get_pump_pipeline_id(),
        pump_problem_id=pump_problem_id,
    )

    assert problem.get_id() == pump_problem_id


def test_pump_problem_choke_pressure_control_id_is_optional(pump_problem, pump_pipeline):
    choke = pump_pipeline.get_process_units()[-2]

    with_choke = PumpProblem(
        constraint=pump_problem.get_constraint(),
        pump_pipeline_id=pump_problem.get_pump_pipeline_id(),
        choke_pressure_control_id=choke.get_id(),
    )

    assert pump_problem.get_choke_pressure_control_id() is None
    assert with_choke.get_choke_pressure_control_id() == choke.get_id()


@pytest.mark.parametrize(
    "pressure, density, message",
    [
        (0, 1010, "pressure \\[bara\\] must be greater than 0"),
        (10, 0, "density \\[kg/m3\\] must be greater than 0"),
    ],
)
def test_liquid_stream_requires_positive_pressure_and_density(liquid_stream_factory, pressure, density, message):
    with pytest.raises(InvalidEcalcModelException, match=message):
        liquid_stream_factory(pressure=pressure, density=density)


def test_liquid_stream_rejects_negative_rate(liquid_stream_factory):
    with pytest.raises(InvalidFlowRateException):
        liquid_stream_factory(rate=-1)


def test_pump_simulation_holds_stream_distribution_and_problems(liquid_stream_factory, pump_problem, periods):
    stream_distribution = PumpIndividualStreamDistributionConfig(
        inlet_streams={pump_problem.get_pump_pipeline_id(): liquid_stream_factory()}
    )
    simulation = PumpSimulation(
        name="water_injection",
        stream_distribution=stream_distribution,
        pump_problems=_by_pipeline(pump_problem),
        process_periods=periods,
    )

    assert simulation.get_name() == "water_injection"
    assert simulation.get_stream_distribution() == stream_distribution
    assert simulation.get_pump_problems() == {pump_problem.get_pump_pipeline_id(): [pump_problem]}
    assert simulation.get_pump_pipeline_ids() == [pump_problem.get_pump_pipeline_id()]
    assert simulation.get_process_periods() == periods
    [stream] = simulation.get_inlet_streams()
    assert stream.volumetric_rate_m3_per_day.get_stream_day_values() == [12000.0, 12000.0]
    assert stream.pressure_bara.get_masked_values() == [10.0, 10.0]
    assert stream.density_kg_per_m3.get_masked_values() == [1010.0, 1010.0]


def test_pump_simulation_common_stream_distribution(
    pump_pipeline_factory, pump_problem_factory, make_common_distribution, periods
):
    pipelines = [pump_pipeline_factory(name) for name in ("pump_a", "pump_b")]
    overflow = Overflow(from_id=pipelines[0].get_id(), to_id=pipelines[1].get_id())
    stream_distribution = make_common_distribution(
        fractions={pipelines[0].get_id(): 0.6, pipelines[1].get_id(): 0.4}, overflow=[overflow]
    )

    simulation = PumpSimulation(
        name="water_injection",
        stream_distribution=stream_distribution,
        pump_problems=_by_pipeline(*(pump_problem_factory(pipeline) for pipeline in pipelines)),
        process_periods=periods,
    )

    assert simulation.get_inlet_streams() == [stream_distribution.inlet_stream]
    [stream_settings] = simulation.get_stream_distribution().settings
    assert stream_settings.get_rate_fraction_values() == {
        pipelines[0].get_id(): [0.6, 0.6],
        pipelines[1].get_id(): [0.4, 0.4],
    }
    assert stream_settings.overflow == [overflow]


def test_pump_simulation_ids(liquid_stream_factory, pump_problem, periods):
    pump_simulation_id = PumpSimulationId(uuid.uuid4())

    given = PumpSimulation(
        name="a",
        stream_distribution=PumpIndividualStreamDistributionConfig(
            inlet_streams={pump_problem.get_pump_pipeline_id(): liquid_stream_factory()}
        ),
        pump_problems=_by_pipeline(pump_problem),
        process_periods=periods,
        pump_simulation_id=pump_simulation_id,
    )
    generated = PumpSimulation(
        name="b",
        stream_distribution=PumpIndividualStreamDistributionConfig(
            inlet_streams={pump_problem.get_pump_pipeline_id(): liquid_stream_factory()}
        ),
        pump_problems=_by_pipeline(pump_problem),
        process_periods=periods,
    )

    assert given.get_id() == pump_simulation_id
    assert generated.get_id() != given.get_id()


def test_pump_simulation_requires_problems(liquid_stream_factory, periods):
    with pytest.raises(InvalidEcalcModelException, match="at least one pump pipeline"):
        PumpSimulation(
            name="a",
            stream_distribution=PumpIndividualStreamDistributionConfig(
                inlet_streams={ProcessPipelineId(uuid.uuid4()): liquid_stream_factory()}
            ),
            pump_problems={},
            process_periods=periods,
        )


def test_pump_simulation_rejects_an_inlet_stream_for_another_pump_pipeline(
    liquid_stream_factory, pump_problem, periods
):
    with pytest.raises(InvalidEcalcModelException, match="one inlet stream for each of its pump pipelines"):
        PumpSimulation(
            name="a",
            stream_distribution=PumpIndividualStreamDistributionConfig(
                inlet_streams={ProcessPipelineId(uuid.uuid4()): liquid_stream_factory()}
            ),
            pump_problems=_by_pipeline(pump_problem),
            process_periods=periods,
        )


def test_pump_simulation_allows_several_problems_in_one_pipeline(
    liquid_stream_factory, pump_problem_factory, pump_pipeline, periods
):
    problems = [pump_problem_factory(pump_pipeline), pump_problem_factory(pump_pipeline)]

    simulation = PumpSimulation(
        name="a",
        stream_distribution=PumpIndividualStreamDistributionConfig(
            inlet_streams={pump_pipeline.get_id(): liquid_stream_factory()}
        ),
        pump_problems={pump_pipeline.get_id(): problems},
        process_periods=periods,
    )

    assert simulation.get_pump_problems() == {pump_pipeline.get_id(): problems}


def test_pump_simulation_requires_problems_for_each_pipeline(liquid_stream_factory, pump_pipeline, periods):
    with pytest.raises(InvalidEcalcModelException, match="at least one pump problem for pump pipeline"):
        PumpSimulation(
            name="a",
            stream_distribution=PumpIndividualStreamDistributionConfig(
                inlet_streams={pump_pipeline.get_id(): liquid_stream_factory()}
            ),
            pump_problems={pump_pipeline.get_id(): []},
            process_periods=periods,
        )


def test_pump_simulation_rejects_problem_under_other_pipeline(liquid_stream_factory, pump_problem, periods):
    with pytest.raises(InvalidEcalcModelException, match="but is given for pump pipeline"):
        PumpSimulation(
            name="a",
            stream_distribution=PumpIndividualStreamDistributionConfig(
                inlet_streams={pump_problem.get_pump_pipeline_id(): liquid_stream_factory()}
            ),
            pump_problems={ProcessPipelineId(uuid.uuid4()): [pump_problem]},
            process_periods=periods,
        )


def test_pump_simulation_rejects_duplicate_problem_ids(liquid_stream_factory, pump_problem, periods):
    with pytest.raises(InvalidEcalcModelException, match="pump problem ids must be unique"):
        PumpSimulation(
            name="a",
            stream_distribution=PumpIndividualStreamDistributionConfig(
                inlet_streams={pump_problem.get_pump_pipeline_id(): liquid_stream_factory()}
            ),
            pump_problems={pump_problem.get_pump_pipeline_id(): [pump_problem, pump_problem]},
            process_periods=periods,
        )


def test_pump_simulation_checks_outlet_pressure_of_every_problem_in_running_pipeline(
    liquid_stream_factory, pump_problem_factory, pump_pipeline, periods
):
    with pytest.raises(InvalidEcalcModelException, match="outlet pressure \\[bara\\] must be greater than 0"):
        PumpSimulation(
            name="a",
            stream_distribution=PumpIndividualStreamDistributionConfig(
                inlet_streams={pump_pipeline.get_id(): liquid_stream_factory(rate=100)}
            ),
            pump_problems=_by_pipeline(
                pump_problem_factory(pump_pipeline), pump_problem_factory(pump_pipeline, outlet_pressure=0)
            ),
            process_periods=periods,
        )


def test_pump_simulation_rejects_other_periods(liquid_stream_factory, pump_problem, periods):
    with pytest.raises(InvalidEcalcModelException, match="same periods as the simulation"):
        PumpSimulation(
            name="a",
            stream_distribution=PumpIndividualStreamDistributionConfig(
                inlet_streams={pump_problem.get_pump_pipeline_id(): liquid_stream_factory()}
            ),
            pump_problems=_by_pipeline(pump_problem),
            process_periods=periods[:1],
        )


def test_pump_simulation_requires_positive_outlet_pressure_when_running(
    liquid_stream_factory, pump_problem_factory, pump_pipeline, periods
):
    with pytest.raises(InvalidEcalcModelException, match="outlet pressure \\[bara\\] must be greater than 0"):
        PumpSimulation(
            name="a",
            stream_distribution=PumpIndividualStreamDistributionConfig(
                inlet_streams={pump_pipeline.get_id(): liquid_stream_factory(rate=100)}
            ),
            pump_problems=_by_pipeline(pump_problem_factory(pump_pipeline, outlet_pressure=0)),
            process_periods=periods,
        )


def test_pump_simulation_allows_zero_outlet_pressure_when_not_running(
    liquid_stream_factory, pump_pipeline_factory, pump_problem_factory, periods
):
    running, not_running = (pump_pipeline_factory(name) for name in ("pump_a", "pump_b"))

    PumpSimulation(
        name="a",
        stream_distribution=PumpIndividualStreamDistributionConfig(
            inlet_streams={
                not_running.get_id(): liquid_stream_factory(rate=0),
                running.get_id(): liquid_stream_factory(rate=100),
            }
        ),
        pump_problems=_by_pipeline(pump_problem_factory(running), pump_problem_factory(not_running, outlet_pressure=0)),
        process_periods=periods,
    )


def test_pump_simulation_common_allows_zero_outlet_pressure_without_rate_fraction(
    pump_pipeline_factory, pump_problem_factory, make_common_distribution, periods
):
    pipelines = [pump_pipeline_factory(name) for name in ("pump_a", "pump_b")]

    PumpSimulation(
        name="a",
        stream_distribution=make_common_distribution(
            fractions={pipelines[1].get_id(): 0.0, pipelines[0].get_id(): 1.0}
        ),
        pump_problems=_by_pipeline(
            pump_problem_factory(pipelines[0]), pump_problem_factory(pipelines[1], outlet_pressure=0)
        ),
        process_periods=periods,
    )


def test_pump_simulation_common_requires_outlet_pressure_for_overflow_target(
    pump_pipeline_factory, pump_problem_factory, make_common_distribution, periods
):
    pipelines = [pump_pipeline_factory(name) for name in ("pump_a", "pump_b")]
    overflow = Overflow(from_id=pipelines[0].get_id(), to_id=pipelines[1].get_id())

    with pytest.raises(InvalidEcalcModelException, match="outlet pressure \\[bara\\] must be greater than 0"):
        PumpSimulation(
            name="a",
            stream_distribution=make_common_distribution(
                fractions={pipelines[0].get_id(): 1.0, pipelines[1].get_id(): 0.0}, overflow=[overflow]
            ),
            pump_problems=_by_pipeline(
                pump_problem_factory(pipelines[0]), pump_problem_factory(pipelines[1], outlet_pressure=0)
            ),
            process_periods=periods,
        )


def test_pump_simulation_rejects_overflow_to_unknown_pipeline(
    pump_pipeline_factory, pump_problem_factory, make_common_distribution, periods
):
    pipelines = [pump_pipeline_factory(name) for name in ("pump_a", "pump_b")]
    overflow = Overflow(from_id=pipelines[0].get_id(), to_id=ProcessPipelineId(uuid.uuid4()))

    with pytest.raises(InvalidEcalcModelException, match="overflow must refer to its own pump pipelines"):
        PumpSimulation(
            name="a",
            stream_distribution=make_common_distribution(
                fractions={pipelines[0].get_id(): 0.5, pipelines[1].get_id(): 0.5}, overflow=[overflow]
            ),
            pump_problems=_by_pipeline(*(pump_problem_factory(pipeline) for pipeline in pipelines)),
            process_periods=periods,
        )


@pytest.mark.parametrize(
    "fractions, message",
    [
        ([], "at least one rate fraction"),
        ([1.2, 0.0], "between 0 and 1"),
        ([-0.1, 0.5], "between 0 and 1"),
        ([0.7, 0.7], "must not sum to more than 1"),
    ],
)
def test_common_stream_settings_rejects_invalid_rate_fractions(make_common_distribution, fractions, message):
    with pytest.raises(InvalidEcalcModelException, match=message):
        make_common_distribution(fractions={ProcessPipelineId(uuid.uuid4()): fraction for fraction in fractions})


def test_common_stream_settings_rejects_overflow_to_itself(make_common_distribution):
    pipeline_id = ProcessPipelineId(uuid.uuid4())

    with pytest.raises(InvalidEcalcModelException, match="another pipeline"):
        make_common_distribution(
            fractions={pipeline_id: 1.0}, overflow=[Overflow(from_id=pipeline_id, to_id=pipeline_id)]
        )


def test_common_stream_settings_rejects_cyclic_overflow(make_common_distribution):
    a, b, c = (ProcessPipelineId(uuid.uuid4()) for _ in range(3))

    with pytest.raises(InvalidEcalcModelException, match="must not be cyclic"):
        make_common_distribution(
            fractions={a: 0.4, b: 0.3, c: 0.3},
            overflow=[Overflow(from_id=a, to_id=b), Overflow(from_id=b, to_id=c), Overflow(from_id=c, to_id=a)],
        )


def test_common_stream_settings_rejects_several_overflows_from_one_pipeline(make_common_distribution):
    a, b, c = (ProcessPipelineId(uuid.uuid4()) for _ in range(3))

    with pytest.raises(InvalidEcalcModelException, match="overflow sources must be unique"):
        make_common_distribution(
            fractions={a: 0.4, b: 0.3, c: 0.3}, overflow=[Overflow(from_id=a, to_id=b), Overflow(from_id=a, to_id=c)]
        )


def test_common_stream_distribution_requires_settings(liquid_stream_factory):
    with pytest.raises(InvalidEcalcModelException, match="at least one setting"):
        PumpCommonStreamDistributionConfig(inlet_stream=liquid_stream_factory(), settings=[])


@pytest.mark.parametrize(
    "pipelines_by_setting",
    [
        pytest.param(
            [["pump_a", "pump_b"], ["pump_a"]], id="a later setting without a rate fraction for a pump pipeline"
        ),
        pytest.param([["pump_a", "pump_c"]], id="the right number of rate fractions, one for another pump pipeline"),
    ],
)
def test_pump_simulation_requires_one_rate_fraction_per_pump_pipeline_in_every_setting(
    pump_pipeline_factory,
    pump_problem_factory,
    liquid_stream_factory,
    expression_factory,
    periods,
    pipelines_by_setting,
):
    pipelines = {name: pump_pipeline_factory(name) for name in ("pump_a", "pump_b", "pump_c")}
    stream_distribution = PumpCommonStreamDistributionConfig(
        inlet_stream=liquid_stream_factory(),
        settings=[
            PumpCommonStreamSettings(
                rate_fractions={pipelines[name].get_id(): expression_factory(0.3) for name in names}, overflow=[]
            )
            for names in pipelines_by_setting
        ],
    )

    with pytest.raises(InvalidEcalcModelException, match="one rate fraction for each of its pump pipelines"):
        PumpSimulation(
            name="a",
            stream_distribution=stream_distribution,
            pump_problems=_by_pipeline(
                pump_problem_factory(pipelines["pump_a"]), pump_problem_factory(pipelines["pump_b"])
            ),
            process_periods=periods,
        )


def test_individual_stream_distribution_requires_inlet_streams():
    with pytest.raises(InvalidEcalcModelException, match="at least one inlet stream"):
        PumpIndividualStreamDistributionConfig(inlet_streams={})


def test_pump_simulation_holds_process_configurations(liquid_stream_factory, pump_problem, expression_factory, periods):
    pressure_dropper_id = ProcessUnitId(uuid.uuid4())
    configuration = TimeSeriesPressureDropperConfiguration(pressure_drop_in_bara=expression_factory(4))

    simulation = PumpSimulation(
        name="a",
        stream_distribution=PumpIndividualStreamDistributionConfig(
            inlet_streams={pump_problem.get_pump_pipeline_id(): liquid_stream_factory()}
        ),
        pump_problems=_by_pipeline(pump_problem),
        process_periods=periods,
        process_configurations={pump_problem.get_pump_pipeline_id(): {pressure_dropper_id: configuration}},
    )

    assert simulation.get_process_configurations() == {
        pump_problem.get_pump_pipeline_id(): {pressure_dropper_id: configuration}
    }


def test_pump_simulation_rejects_process_configurations_for_other_pipeline(
    liquid_stream_factory, pump_problem, expression_factory, periods
):
    configuration = TimeSeriesPressureDropperConfiguration(pressure_drop_in_bara=expression_factory(4))

    with pytest.raises(InvalidEcalcModelException, match="which none of its pump problems simulate"):
        PumpSimulation(
            name="a",
            stream_distribution=PumpIndividualStreamDistributionConfig(
                inlet_streams={pump_problem.get_pump_pipeline_id(): liquid_stream_factory()}
            ),
            pump_problems=_by_pipeline(pump_problem),
            process_periods=periods,
            process_configurations={ProcessPipelineId(uuid.uuid4()): {ProcessUnitId(uuid.uuid4()): configuration}},
        )
