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
from libecalc.process.process_pipeline.process_pipeline import ProcessPipelineId
from libecalc.process.process_pipeline.process_unit import ProcessUnitId


@pytest.fixture
def pump_pipeline(pump_pipeline_factory):
    return pump_pipeline_factory()


@pytest.fixture
def pump_problem(pump_problem_factory, pump_pipeline):
    return pump_problem_factory(pump_pipeline)


@pytest.fixture
def make_common_distribution(liquid_stream_factory, expression_factory):
    """A common stream distribution with one setting per mapping of rate fractions by pump pipeline.

    A pump pipeline with the rate fraction ``None`` is inactive.
    """

    def create(*fractions_by_setting: Mapping[ProcessPipelineId, float | None]) -> PumpCommonStreamDistributionConfig:
        return PumpCommonStreamDistributionConfig(
            inlet_stream=liquid_stream_factory(),
            settings=[
                PumpCommonStreamSettings(
                    rate_fractions={
                        pump_pipeline_id: expression_factory(fraction)
                        for pump_pipeline_id, fraction in fractions.items()
                        if fraction is not None
                    },
                    inactive=[pump_pipeline_id for pump_pipeline_id, fraction in fractions.items() if fraction is None],
                )
                for fractions in fractions_by_setting
            ],
        )

    return create


def _by_pipeline(*pump_problems: PumpProblem) -> dict[ProcessPipelineId, list[PumpProblem]]:
    grouped: dict[ProcessPipelineId, list[PumpProblem]] = {}
    for pump_problem in pump_problems:
        grouped.setdefault(pump_problem.get_pump_pipeline_id(), []).append(pump_problem)
    return grouped


def test_pump_problem_keeps_given_id(pump_problem):
    pump_problem_id = PumpProblemId(uuid.uuid4())

    problem = PumpProblem(
        constraint=pump_problem.get_constraint(),
        pump_pipeline_id=pump_problem.get_pump_pipeline_id(),
        pump_problem_id=pump_problem_id,
    )

    assert problem.get_id() == pump_problem_id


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


def test_pump_simulation_with_a_common_stream_has_one_inlet_stream(
    pump_pipeline_factory, pump_problem_factory, make_common_distribution, periods
):
    pipelines = [pump_pipeline_factory(name) for name in ("pump_a", "pump_b")]
    stream_distribution = make_common_distribution({pipeline.get_id(): 0.5 for pipeline in pipelines})

    simulation = PumpSimulation(
        name="a",
        stream_distribution=stream_distribution,
        pump_problems=_by_pipeline(*(pump_problem_factory(pipeline) for pipeline in pipelines)),
        process_periods=periods,
    )

    assert simulation.get_inlet_streams() == [stream_distribution.inlet_stream]


def test_pump_simulation_with_individual_streams_has_the_inlet_stream_of_each_pump_pipeline(
    pump_pipeline_factory, pump_problem_factory, liquid_stream_factory, periods
):
    pipelines = [pump_pipeline_factory(name) for name in ("pump_a", "pump_b")]
    inlet_streams = {pipeline.get_id(): liquid_stream_factory() for pipeline in pipelines}

    simulation = PumpSimulation(
        name="a",
        stream_distribution=PumpIndividualStreamDistributionConfig(inlet_streams=inlet_streams),
        pump_problems=_by_pipeline(*(pump_problem_factory(pipeline) for pipeline in pipelines)),
        process_periods=periods,
    )

    assert simulation.get_inlet_streams() == list(inlet_streams.values())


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


@pytest.mark.parametrize(
    "fractions",
    [
        pytest.param({"pump_b": 0.0, "pump_a": 1.0}, id="rate fraction of 0"),
        pytest.param({"pump_b": None, "pump_a": 1.0}, id="inactive"),
    ],
)
def test_pump_simulation_common_allows_zero_outlet_pressure_when_the_pump_never_runs(
    pump_pipeline_factory, pump_problem_factory, make_common_distribution, periods, fractions
):
    pipelines = {name: pump_pipeline_factory(name) for name in ("pump_a", "pump_b")}

    PumpSimulation(
        name="a",
        stream_distribution=make_common_distribution(
            {pipelines[name].get_id(): fraction for name, fraction in fractions.items()}
        ),
        pump_problems=_by_pipeline(
            pump_problem_factory(pipelines["pump_a"]), pump_problem_factory(pipelines["pump_b"], outlet_pressure=0)
        ),
        process_periods=periods,
    )


def test_pump_simulation_common_requires_positive_outlet_pressure_when_running_in_any_setting(
    pump_pipeline_factory, pump_problem_factory, make_common_distribution, periods
):
    pipelines = [pump_pipeline_factory(name) for name in ("pump_a", "pump_b")]

    with pytest.raises(InvalidEcalcModelException, match="outlet pressure \\[bara\\] must be greater than 0"):
        PumpSimulation(
            name="a",
            stream_distribution=make_common_distribution(
                {pipelines[0].get_id(): 1.0, pipelines[1].get_id(): None},
                {pipelines[0].get_id(): 0.5, pipelines[1].get_id(): 0.5},
                {pipelines[0].get_id(): 1.0, pipelines[1].get_id(): None},
            ),
            pump_problems=_by_pipeline(
                pump_problem_factory(pipelines[0]), pump_problem_factory(pipelines[1], outlet_pressure=0)
            ),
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
        make_common_distribution({ProcessPipelineId(uuid.uuid4()): fraction for fraction in fractions})


def test_common_stream_distribution_requires_settings(liquid_stream_factory):
    with pytest.raises(InvalidEcalcModelException, match="at least one setting"):
        PumpCommonStreamDistributionConfig(inlet_stream=liquid_stream_factory(), settings=[])


@pytest.mark.parametrize(
    "active, inactive",
    [
        pytest.param(["pump_a"], [], id="in neither"),
        pytest.param(["pump_a", "pump_b"], ["pump_b"], id="in both"),
    ],
)
def test_pump_simulation_requires_each_pump_pipeline_to_be_either_active_or_inactive_in_every_setting(
    pump_pipeline_factory,
    pump_problem_factory,
    liquid_stream_factory,
    expression_factory,
    periods,
    active,
    inactive,
):
    pipelines = {name: pump_pipeline_factory(name) for name in ("pump_a", "pump_b")}
    settings = [
        PumpCommonStreamSettings(
            rate_fractions={pipelines[name].get_id(): expression_factory(0.5) for name in active_names},
            inactive=[pipelines[name].get_id() for name in inactive_names],
        )
        for active_names, inactive_names in ((["pump_a", "pump_b"], []), (active, inactive))
    ]

    with pytest.raises(InvalidEcalcModelException, match="inactive in common stream setting 2"):
        PumpSimulation(
            name="a",
            stream_distribution=PumpCommonStreamDistributionConfig(
                inlet_stream=liquid_stream_factory(), settings=settings
            ),
            pump_problems=_by_pipeline(*(pump_problem_factory(pipeline) for pipeline in pipelines.values())),
            process_periods=periods,
        )


def test_individual_stream_distribution_requires_inlet_streams():
    with pytest.raises(InvalidEcalcModelException, match="at least one inlet stream"):
        PumpIndividualStreamDistributionConfig(inlet_streams={})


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
