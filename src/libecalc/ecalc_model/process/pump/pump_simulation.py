from collections import Counter, defaultdict
from collections.abc import Mapping, Sequence
from typing import Final, NewType, Self, assert_never
from uuid import UUID

from libecalc.common.ddd import value_object
from libecalc.common.ddd.entity import Entity
from libecalc.common.time_utils import Period
from libecalc.common.utils.ecalc_uuid import ecalc_id_generator
from libecalc.ecalc_model.process.pump.time_series_liquid_stream import TimeSeriesLiquidStream
from libecalc.ecalc_model.time_series_configuration import TimeSeriesPressureDropperConfiguration
from libecalc.ecalc_model.validation import (
    InvalidEcalcModelException,
    require_name,
    require_periods,
    require_sequential_periods,
    require_unique,
)
from libecalc.presentation.yaml.domain.time_series_expression import TimeSeriesExpression
from libecalc.process.process_pipeline.process_pipeline import ProcessPipelineId, ProcessUnitConnectionId
from libecalc.process.process_pipeline.process_unit import ProcessUnitId

_RATE_FRACTION_TOLERANCE = 1e-9


@value_object
class PumpCommonStreamSettings:
    """The rate fraction of each active pump pipeline, and the pump pipelines that are off."""

    rate_fractions: dict[ProcessPipelineId, TimeSeriesExpression]
    inactive: Sequence[ProcessPipelineId] = ()

    def __post_init__(self) -> None:
        if not self.rate_fractions:
            raise InvalidEcalcModelException("Pump common stream settings must have at least one rate fraction.")
        periods = self.get_periods()
        for rate_fraction in self.rate_fractions.values():
            if rate_fraction.get_periods() != periods:
                raise InvalidEcalcModelException("Pump rate fractions must be defined for the same periods.")
        for period, fractions in zip(periods, zip(*self.get_rate_fraction_values().values(), strict=True), strict=True):
            if any(not 0 <= fraction <= 1 for fraction in fractions):
                raise InvalidEcalcModelException(
                    f"Pump rate fractions must be between 0 and 1, got {fractions} in {period}."
                )
            if sum(fractions) > 1 + _RATE_FRACTION_TOLERANCE:
                raise InvalidEcalcModelException(
                    f"Pump rate fractions must not sum to more than 1, got {sum(fractions)} in {period}."
                )

    def get_periods(self) -> list[Period]:
        return next(iter(self.rate_fractions.values())).get_periods()

    def get_rate_fraction_values(self) -> dict[ProcessPipelineId, list[float]]:
        return {
            pump_pipeline_id: rate_fraction.get_masked_values()
            for pump_pipeline_id, rate_fraction in self.rate_fractions.items()
        }


@value_object
class PumpCommonStreamDistributionConfig:
    inlet_stream: TimeSeriesLiquidStream
    settings: list[PumpCommonStreamSettings]

    def __post_init__(self) -> None:
        if not self.settings:
            raise InvalidEcalcModelException("Pump common stream distribution must have at least one setting.")
        for setting in self.settings:
            if setting.get_periods() != self.inlet_stream.get_periods():
                raise InvalidEcalcModelException(
                    "Pump rate fractions must be defined for the same periods as the inlet stream."
                )


@value_object
class PumpIndividualStreamDistributionConfig:
    inlet_streams: dict[ProcessPipelineId, TimeSeriesLiquidStream]

    def __post_init__(self) -> None:
        if not self.inlet_streams:
            raise InvalidEcalcModelException("Pump individual stream distribution must have at least one inlet stream.")
        periods = next(iter(self.inlet_streams.values())).get_periods()
        if any(inlet_stream.get_periods() != periods for inlet_stream in self.inlet_streams.values()):
            raise InvalidEcalcModelException("Pump inlet streams must be defined for the same periods.")


type PumpStreamDistributionConfig = PumpCommonStreamDistributionConfig | PumpIndividualStreamDistributionConfig


@value_object
class PumpScenario:
    """The stream distribution of some of the periods, and the pump pipelines that are off in all of them.

    ``stream_distribution`` is ``None`` when every pump pipeline is off.
    """

    name: str
    periods: Sequence[Period]
    stream_distribution: PumpStreamDistributionConfig | None
    inactive: Sequence[ProcessPipelineId] = ()

    def get_inlet_streams(self) -> list[TimeSeriesLiquidStream]:
        match self.stream_distribution:
            case PumpCommonStreamDistributionConfig():
                return [self.stream_distribution.inlet_stream]
            case PumpIndividualStreamDistributionConfig():
                return list(self.stream_distribution.inlet_streams.values())
            case None:
                return []
            case _:
                assert_never(self.stream_distribution)


@value_object
class PumpConstraint:
    outlet_pressure: TimeSeriesExpression
    target_process_unit_id: ProcessUnitId
    target_process_connection_id: ProcessUnitConnectionId


PumpProblemId = NewType("PumpProblemId", UUID)


class PumpProblem(Entity[PumpProblemId]):
    def __init__(
        self,
        constraint: PumpConstraint,
        pump_pipeline_id: ProcessPipelineId,
        choke_pressure_control_id: ProcessUnitId | None = None,
        pump_problem_id: PumpProblemId | None = None,
    ):
        self._constraint = constraint
        self._pump_pipeline_id = pump_pipeline_id
        self._choke_pressure_control_id = choke_pressure_control_id
        self._id: Final[PumpProblemId] = pump_problem_id or PumpProblem._create_id()

    def get_id(self) -> PumpProblemId:
        return self._id

    @classmethod
    def _create_id(cls: type[Self]) -> PumpProblemId:
        return PumpProblemId(ecalc_id_generator())

    def get_constraint(self) -> PumpConstraint:
        return self._constraint

    def get_pump_pipeline_id(self) -> ProcessPipelineId:
        return self._pump_pipeline_id

    def get_choke_pressure_control_id(self) -> ProcessUnitId | None:
        return self._choke_pressure_control_id


type PumpProblems = Mapping[ProcessPipelineId, Sequence[PumpProblem]]

PumpSimulationId = NewType("PumpSimulationId", UUID)


class PumpSimulation(Entity[PumpSimulationId]):
    def __init__(
        self,
        name: str,
        scenarios: Sequence[PumpScenario],
        pump_problems: PumpProblems,
        process_periods: Sequence[Period],
        pump_simulation_id: PumpSimulationId | None = None,
        process_configurations: Mapping[
            ProcessPipelineId, Mapping[ProcessUnitId, TimeSeriesPressureDropperConfiguration]
        ]
        | None = None,
    ):
        PumpSimulation._validate(name, scenarios, pump_problems, process_periods)
        process_configurations = process_configurations or {}
        PumpSimulation._validate_process_configurations(name, pump_problems, process_configurations)
        self._process_configurations = {
            pipeline_id: dict(configurations) for pipeline_id, configurations in process_configurations.items()
        }
        self._name = name
        self._scenarios = list(scenarios)
        self._pump_problems = {pipeline_id: list(problems) for pipeline_id, problems in pump_problems.items()}
        self._process_periods = list(process_periods)
        self._id: Final[PumpSimulationId] = pump_simulation_id or PumpSimulation._create_id()

    @staticmethod
    def _validate(
        name: str,
        scenarios: Sequence[PumpScenario],
        pump_problems: PumpProblems,
        process_periods: Sequence[Period],
    ) -> None:
        require_name(name, "Pump simulation")
        subject = f"Pump simulation '{name}'"
        require_sequential_periods(process_periods, subject)
        if not pump_problems:
            raise InvalidEcalcModelException(f"{subject} must have at least one pump pipeline.")
        pump_pipeline_ids = list(pump_problems)
        for pump_pipeline_id, problems in pump_problems.items():
            if not problems:
                raise InvalidEcalcModelException(
                    f"{subject} must have at least one pump problem for pump pipeline '{pump_pipeline_id}'."
                )
            for problem in problems:
                if problem.get_pump_pipeline_id() != pump_pipeline_id:
                    raise InvalidEcalcModelException(
                        f"{subject} pump problem '{problem.get_id()}' is for pump pipeline "
                        f"'{problem.get_pump_pipeline_id()}', but is given for pump pipeline '{pump_pipeline_id}'."
                    )
        all_problems = [problem for problems in pump_problems.values() for problem in problems]
        require_unique((problem.get_id() for problem in all_problems), f"{subject} pump problem ids")

        PumpSimulation._validate_one_scenario_per_period(subject, scenarios, process_periods)
        for scenario in scenarios:
            PumpSimulation._validate_each_pump_pipeline_is_active_or_inactive(
                subject if len(scenarios) == 1 else f"{subject} scenario '{scenario.name}'",
                scenario,
                pump_pipeline_ids,
            )

        for problem in all_problems:
            require_periods(
                problem.get_constraint().outlet_pressure.get_periods(), process_periods, f"{subject} outlet pressure"
            )
        for scenario in scenarios:
            for inlet_stream in scenario.get_inlet_streams():
                require_periods(inlet_stream.get_periods(), process_periods, f"{subject} inlet stream")

        running_periods = PumpSimulation._get_running_periods(scenarios)
        for pump_pipeline_id, problems in pump_problems.items():
            for problem in problems:
                outlet_pressure = problem.get_constraint().outlet_pressure
                for period, value in outlet_pressure.get_masked_items().items():
                    if period in running_periods[pump_pipeline_id] and not value > 0:
                        raise InvalidEcalcModelException(
                            f"{subject} outlet pressure [bara] must be greater than 0 when the pump runs, got {value} "
                            f"in {period} for '{outlet_pressure.get_original_expression()}'."
                        )

    @staticmethod
    def _validate_one_scenario_per_period(
        subject: str, scenarios: Sequence[PumpScenario], process_periods: Sequence[Period]
    ) -> None:
        require_unique((scenario.name for scenario in scenarios), f"{subject} scenario names")
        names_by_period: dict[Period, list[str]] = defaultdict(list)
        for scenario in scenarios:
            for period in scenario.periods:
                names_by_period[period].append(scenario.name)
        for period in process_periods:
            active = names_by_period[period]
            date_range = f"{period.start.date().isoformat()} to {period.end.date().isoformat()}"
            if len(active) > 1:
                raise InvalidEcalcModelException(
                    f"{subject} has the scenarios {' and '.join(active)} active at the same time from {date_range}."
                )
            if not active:
                raise InvalidEcalcModelException(f"{subject} has no active scenario from {date_range}.")
        require_periods(sorted(names_by_period), process_periods, f"{subject} scenarios")

    @staticmethod
    def _validate_each_pump_pipeline_is_active_or_inactive(
        subject: str, scenario: PumpScenario, pump_pipeline_ids: Sequence[ProcessPipelineId]
    ) -> None:
        match scenario.stream_distribution:
            case PumpCommonStreamDistributionConfig(settings=settings):
                pump_pipelines_by_place = {
                    f" in common stream setting {setting_number}": [*setting.rate_fractions, *setting.inactive]
                    for setting_number, setting in enumerate(settings, start=1)
                }
            case PumpIndividualStreamDistributionConfig(inlet_streams=inlet_streams):
                pump_pipelines_by_place = {"": list(inlet_streams)}
            case None:
                pump_pipelines_by_place = {"": []}
            case _:
                assert_never(scenario.stream_distribution)
        for place, pump_pipelines in pump_pipelines_by_place.items():
            if Counter([*scenario.inactive, *pump_pipelines]) != Counter(pump_pipeline_ids):
                raise InvalidEcalcModelException(
                    f"{subject} must have each of its pump pipelines exactly once, with a stream or as inactive{place}."
                )

    @staticmethod
    def _validate_process_configurations(
        name: str,
        pump_problems: PumpProblems,
        process_configurations: Mapping[
            ProcessPipelineId, Mapping[ProcessUnitId, TimeSeriesPressureDropperConfiguration]
        ],
    ) -> None:
        for pump_pipeline_id in process_configurations:
            if pump_pipeline_id not in pump_problems:
                raise InvalidEcalcModelException(
                    f"Pump simulation '{name}' has process configurations for pump pipeline '{pump_pipeline_id}', "
                    "which none of its pump problems simulate."
                )

    @staticmethod
    def _get_running_periods(scenarios: Sequence[PumpScenario]) -> dict[ProcessPipelineId, set[Period]]:
        """The periods where each pump pipeline has a rate, in any setting of the scenario of the period."""
        running_periods: dict[ProcessPipelineId, set[Period]] = defaultdict(set)
        for scenario in scenarios:
            for pump_pipeline_id, rates in PumpSimulation._get_rates(scenario.stream_distribution):
                running_periods[pump_pipeline_id].update(period for period in scenario.periods if rates[period] > 0)
        return running_periods

    @staticmethod
    def _get_rates(
        stream_distribution: PumpStreamDistributionConfig | None,
    ) -> list[tuple[ProcessPipelineId, dict[Period, float]]]:
        """The rate by period of each pump pipeline, once for each setting where it is active."""
        match stream_distribution:
            case PumpCommonStreamDistributionConfig(inlet_stream=inlet_stream, settings=settings):
                inlet_rates = inlet_stream.get_stream_day_rates()
                return [
                    (
                        pump_pipeline_id,
                        {
                            period: inlet_rates[period] * fraction
                            for period, fraction in rate_fraction.get_masked_items().items()
                        },
                    )
                    for setting in settings
                    for pump_pipeline_id, rate_fraction in setting.rate_fractions.items()
                ]
            case PumpIndividualStreamDistributionConfig(inlet_streams=inlet_streams):
                return [
                    (pump_pipeline_id, inlet_stream.get_stream_day_rates())
                    for pump_pipeline_id, inlet_stream in inlet_streams.items()
                ]
            case None:
                return []
            case _:
                assert_never(stream_distribution)

    def get_id(self) -> PumpSimulationId:
        return self._id

    @classmethod
    def _create_id(cls: type[Self]) -> PumpSimulationId:
        return PumpSimulationId(ecalc_id_generator())

    def get_name(self) -> str:
        return self._name

    def get_scenarios(self) -> list[PumpScenario]:
        return list(self._scenarios)

    def get_pump_pipeline_ids(self) -> list[ProcessPipelineId]:
        return list(self._pump_problems)

    def get_pump_problems(self) -> dict[ProcessPipelineId, list[PumpProblem]]:
        return {pipeline_id: list(problems) for pipeline_id, problems in self._pump_problems.items()}

    def get_process_periods(self) -> list[Period]:
        return list(self._process_periods)

    def get_process_configurations(
        self,
    ) -> dict[ProcessPipelineId, dict[ProcessUnitId, TimeSeriesPressureDropperConfiguration]]:
        return {
            pipeline_id: dict(configurations) for pipeline_id, configurations in self._process_configurations.items()
        }
