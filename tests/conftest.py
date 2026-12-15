import json
from datetime import datetime
from io import StringIO
from pathlib import Path
from typing import Literal, assert_never, cast
from unittest.mock import patch
from uuid import UUID, uuid5

import pytest
import yaml

from ecalc_neqsim_wrapper import CacheService, NeqsimService
from ecalc_neqsim_wrapper.java_service import NeqsimPy4JService
from ecalc_neqsim_wrapper.thermo import STANDARD_PRESSURE_BARA, STANDARD_TEMPERATURE_KELVIN
from libecalc.common.math.numbers import Numbers
from libecalc.common.time_utils import Period, Periods
from libecalc.common.utils.rates import RateType
from libecalc.common.variables import ExpressionEvaluator, VariablesMap
from libecalc.domain.regularity import Regularity
from libecalc.domain.resource import Resource
from libecalc.ecalc_model.equipment.compressor_equipment import CompressorEquipment
from libecalc.ecalc_model.equipment.shaft_equipment import ShaftEquipment
from libecalc.ecalc_model.timeline_event import TimelineEventService
from libecalc.ecalc_model.timeline_phase import TimelinePhaseService
from libecalc.examples import advanced, drogon, simple
from libecalc.expression.expression import ExpressionType
from libecalc.fixtures import YamlCase
from libecalc.fixtures.cases import all_energy_usage_models, ltp_export
from libecalc.presentation.yaml.configuration_service import ConfigurationService
from libecalc.presentation.yaml.domain.expression_time_series_flow_rate import ExpressionTimeSeriesFlowRate
from libecalc.presentation.yaml.domain.expression_time_series_fluid_density import ExpressionTimeSeriesFluidDensity
from libecalc.presentation.yaml.domain.expression_time_series_power import ExpressionTimeSeriesPower
from libecalc.presentation.yaml.domain.expression_time_series_pressure import ExpressionTimeSeriesPressure
from libecalc.presentation.yaml.domain.time_series_expression import TimeSeriesExpression
from libecalc.presentation.yaml.domain.time_series_resource import TimeSeriesResource
from libecalc.presentation.yaml.mappers.energy_network_mapper import EnergyNetworkMapper
from libecalc.presentation.yaml.mappers.fluid_mapper import (
    DRY_MW_18P3,
    MEDIUM_MW_19P4,
    RICH_MW_21P4,
    ULTRA_RICH_MW_24P6,
)
from libecalc.presentation.yaml.mappers.process_simulation_mapper import ProcessSimulationMapper
from libecalc.presentation.yaml.model import YamlModel
from libecalc.presentation.yaml.resource_service import ResourceService, TupleWithError
from libecalc.presentation.yaml.yaml_entities import MemoryResource, ResourceStream
from libecalc.presentation.yaml.yaml_models.yaml_model import ReaderType, YamlConfiguration, YamlValidator
from libecalc.presentation.yaml.yaml_types.components.yaml_asset import YamlLegacyAsset, YamlNextgenAsset
from libecalc.presentation.yaml.yaml_types.process.yaml_process_pipeline import (
    YamlCompressorProcessUnitInstance,
    YamlProcessPipeline,
)
from libecalc.process.fluid_stream.fluid_model import EoSModel, FluidComposition, FluidModel
from libecalc.process.fluid_stream.fluid_service import FluidService
from libecalc.testing.energy_builders import YamlEnergyNetworkBuilder
from libecalc.testing.process_builders import YamlProcessPipelineBuilder
from libecalc.testing.yaml_builder import (
    YamlAssetBuilder,
    YamlElectricityConsumerBuilder,
    YamlEnergyUsageModelDirectFuelBuilder,
    YamlFuelConsumerBuilder,
    YamlFuelTypeBuilder,
    YamlGeneratorSetBuilder,
    YamlInstallationBuilder,
    YamlLegacyAssetBuilder,
    YamlTimeSeriesBuilder,
)

# Attribute name for storing cache stats in pytest config
_CACHE_STATS_ATTR = "ecalc_cache_stats"


@pytest.fixture(scope="session", autouse=True)
def disable_fault_handler():
    """
    Hack to make it work with JPype
    Returns:

    """
    try:
        import faulthandler

        faulthandler.enable()
        faulthandler.disable()
    except:  # noqa: E722, S110
        pass  # noqa: S110


def _round_floats(obj):
    if isinstance(obj, float):
        return float(Numbers.format_to_precision(obj, precision=7))
    elif isinstance(obj, dict):
        return {k: _round_floats(v) for k, v in obj.items()}
    elif isinstance(obj, list | tuple):
        return [_round_floats(v) for v in obj]
    return obj


@pytest.fixture
def rounded_snapshot(snapshot):
    def rounded_snapshot(data: dict, snapshot_name: str):
        snapshot.assert_match(
            json.dumps(_round_floats(data), sort_keys=True, indent=4, default=str), snapshot_name=snapshot_name
        )

    return rounded_snapshot


valid_example_cases = {
    "simple": (Path(simple.__file__).parent / "model.yaml").absolute(),
    "simple_temporal": (Path(simple.__file__).parent / "model_temporal.yaml").absolute(),
    "advanced": (Path(advanced.__file__).parent / "model.yaml").absolute(),
    "drogon": (Path(drogon.__file__).parent / "model.yaml").absolute(),
    "ltp": (Path(ltp_export.__file__).parent / "data" / "ltp_export.yaml").absolute(),
    "all_energy_usage_models": (
        Path(all_energy_usage_models.__file__).parent / "data" / "all_energy_usage_models.yaml"
    ).absolute(),
}

# The value should be the name of a fixture returning the YamlCase for the example
valid_example_yaml_case_fixture_names = {
    "simple": "simple_yaml",
    "simple_temporal": "simple_temporal_yaml",
    "advanced": "advanced_yaml",
    "drogon": "drogon_yaml",
    "ltp": "ltp_export_yaml",
    "all_energy_usage_models": "all_energy_usage_models_yaml",
}

invalid_example_cases = {
    "simple_multiple_energy_models_one_consumer": (
        Path(simple.__file__).parent / "model_multiple_energy_models_one_consumer.yaml"
    ).absolute(),
}


@pytest.fixture(scope="session")
def simple_yaml_path():
    return valid_example_cases["simple"]


@pytest.fixture(scope="session")
def simple_temporal_yaml_path():
    return valid_example_cases["simple_temporal"]


@pytest.fixture(scope="session")
def simple_multiple_energy_models_yaml_path():
    return invalid_example_cases["simple_multiple_energy_models_one_consumer"]


@pytest.fixture(scope="session")
def advanced_yaml_path():
    return valid_example_cases["advanced"]


@pytest.fixture(scope="session")
def advanced_yaml_sampled_path(tmp_path_factory):
    """Create advanced example with sampled timesteps for faster testing.

    Reduces test time by ~75% (from ~40s to ~10s per test) by sampling 5 key timesteps
    that preserve numerical range, temporal model periods, and edge cases from the
    original 21-year model:
    - 2020: Stable baseline + high flare period (flare_a=5000, flare_b=10000)
    - 2023: First production change (OIL_PROD: 1000 → 2500)
    - 2030: Peak production (OIL_PROD: 9000) + low flare period (flare_a=2000, flare_b=7000)
    - 2040: Late decline phase
    - 2041: Final timestep (all zeros)

    Returns:
        Path: Temporary directory containing the advanced model with sampled base_profile.csv

    Note:
        This fixture uses session scope for efficiency - the directory is created once and
        shared across all tests (read-only). The fixture copies the advanced example directory
        to avoid modifying original files used by documentation. Temporal variables (flare rates)
        have changes at 2020-06-01 and 2030-01-01, so we keep at least one timestep per period.
    """
    import csv
    import shutil

    # Configuration: Sampled years covering key phases and temporal model periods
    SAMPLED_YEARS = {2020, 2023, 2030, 2040, 2041}

    # Copy the entire advanced directory to preserve all resources and relative paths
    original_path = valid_example_cases["advanced"]
    advanced_dir = original_path.parent

    tmp_dir = tmp_path_factory.mktemp("yaml_configs")
    temp_advanced_dir = tmp_dir / "advanced"
    # Session-scoped: Copy happens once per test session, not per test
    shutil.copytree(advanced_dir, temp_advanced_dir)

    # Sample base_profile.csv to reduce computation while preserving numerical range
    base_profile_path = temp_advanced_dir / "base_profile.csv"
    if not base_profile_path.exists():
        raise FileNotFoundError(f"Expected base_profile.csv not found at {base_profile_path}")

    with open(base_profile_path) as f:
        reader = csv.DictReader(f)
        rows = list(reader)

    if not rows:
        raise ValueError("base_profile.csv is empty")

    # Filter rows to sampled years
    sampled_rows = [row for row in rows if any(str(year) in row["DATE"] for year in SAMPLED_YEARS)]

    if not sampled_rows:
        raise ValueError(f"No rows matched sampled years {SAMPLED_YEARS} in base_profile.csv")

    # Write sampled CSV back
    with open(base_profile_path, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(sampled_rows)

    return temp_advanced_dir


@pytest.fixture(scope="session")
def advanced_yaml_sampled(advanced_yaml_sampled_path):
    """Create YamlCase for advanced example with sampled timesteps.

    This fixture wraps the sampled advanced directory in a YamlCase object for use
    in integration tests that call model.evaluate_energy_usage() directly.

    For CLI tests, use advanced_yaml_sampled_path directly to get the file path.

    Session-scoped for efficiency since tests only read from the model.

    Returns:
        YamlCase: Loaded model with all resources and sampled timesteps
    """
    from libecalc.fixtures.case_utils import YamlCaseLoader

    # All resource files needed by the advanced model
    resource_names = [
        "base_profile.csv",
        "compressor_chart.csv",
        "compressor_sampled.csv",
        "genset.csv",
        "pump_chart.csv",
    ]
    return YamlCaseLoader.load(advanced_yaml_sampled_path, "model.yaml", resource_names)


@pytest.fixture(scope="session")
def drogon_yaml_path():
    return valid_example_cases["drogon"]


@pytest.fixture
def ltp_yaml_path():
    return valid_example_cases["ltp"]


@pytest.fixture(
    scope="function", params=list(valid_example_yaml_case_fixture_names.items()), ids=lambda param: param[0]
)
def valid_example_case_yaml_case(request) -> YamlCase:
    """
    Parametrized fixture returning each YamlCase for all valid examples
    """
    yaml_case = request.getfixturevalue(request.param[1])
    return yaml_case


class OverridableStreamConfigurationService(ConfigurationService):
    def __init__(self, stream: ResourceStream, overrides: dict | None = None):
        self._overrides = overrides
        self._stream = stream

    def get_configuration(self) -> YamlValidator:
        main_yaml_model = YamlConfiguration.Builder.get_yaml_reader(ReaderType.PYYAML).read(
            main_yaml=self._stream,
            enable_include=True,
        )

        if self._overrides is not None:
            main_yaml_model._internal_datamodel.update(self._overrides)
        return cast(YamlValidator, main_yaml_model)


@pytest.fixture
def configuration_service_factory():
    def create_configuration_service(
        resource_stream: ResourceStream, overrides: dict | None = None
    ) -> ConfigurationService:
        return OverridableStreamConfigurationService(
            stream=resource_stream,
            overrides=overrides,
        )

    return create_configuration_service


@pytest.fixture
def yaml_asset_configuration_service_factory(configuration_service_factory):
    def yaml_asset_configuration_service(model: YamlLegacyAsset | YamlNextgenAsset, name: str):
        data = model.model_dump(by_alias=True, exclude_unset=True, mode="json")
        source = yaml.dump(data)
        return configuration_service_factory(ResourceStream(stream=StringIO(source), name=name))

    return yaml_asset_configuration_service


@pytest.fixture
def yaml_asset_builder_factory():
    return lambda: YamlAssetBuilder()


@pytest.fixture
def yaml_legacy_asset_builder_factory():
    return lambda: YamlLegacyAssetBuilder()


@pytest.fixture
def yaml_time_series_factory():
    return YamlTimeSeriesBuilder


class DirectResourceService(ResourceService):
    def __init__(self, resources: dict[str, MemoryResource | TimeSeriesResource]):
        self._resources = resources

        self._times_series_resources = {}
        self._facility_resources = {}
        for resource_name, resource in resources.items():
            if isinstance(resource, TimeSeriesResource):
                self._resources[resource_name] = resource
            elif "date" in resource.get_headers() or "DATE" in resource.get_headers():
                self._times_series_resources[resource_name] = TimeSeriesResource(resource)
            else:
                self._facility_resources[resource_name] = resource

    def get_facility_resources(self) -> TupleWithError[dict[str, Resource]]:
        return self._facility_resources, []

    def get_time_series_resources(self) -> TupleWithError[dict[str, TimeSeriesResource]]:
        return self._times_series_resources, []


@pytest.fixture
def resource_service_factory():
    def create_resource_service(resources: dict[str, MemoryResource], configuration: YamlValidator) -> ResourceService:
        return DirectResourceService(resources=resources)

    return create_resource_service


@pytest.fixture
def yaml_process_pipeline_builder_factory():
    return lambda: YamlProcessPipelineBuilder()


@pytest.fixture
def energy_network_builder_factory():
    return lambda: YamlEnergyNetworkBuilder()


@pytest.fixture
def yaml_installation_builder_factory():
    return lambda: YamlInstallationBuilder()


@pytest.fixture
def yaml_fuel_type_builder_factory():
    return lambda: YamlFuelTypeBuilder()


@pytest.fixture
def yaml_generator_set_builder_factory():
    return lambda: YamlGeneratorSetBuilder()


@pytest.fixture
def yaml_fuel_consumer_builder_factory():
    return lambda: YamlFuelConsumerBuilder()


@pytest.fixture
def yaml_electricity_consumer_builder_factory():
    return lambda: YamlElectricityConsumerBuilder()


@pytest.fixture
def yaml_direct_energy_usage_model_builder_factory():
    return YamlEnergyUsageModelDirectFuelBuilder


@pytest.fixture
def minimal_installation_yaml_factory(
    yaml_installation_builder_factory, yaml_direct_energy_usage_model_builder_factory
):
    def minimal_installation_yaml(
        name: str = "DefaultInstallation",
        consumer_name: str = "flare",
        fuel_name: str = "fuel",
        fuel_rate: int | str = 50,
    ):
        return (
            yaml_installation_builder_factory()
            .with_test_data()
            .with_name(name)
            .with_fuel_consumers(
                [
                    YamlFuelConsumerBuilder()
                    .with_test_data()
                    .with_name(consumer_name)
                    .with_fuel(fuel_name)
                    .with_energy_usage_model(
                        yaml_direct_energy_usage_model_builder_factory()
                        .with_test_data()
                        .with_fuel_rate(fuel_rate)
                        .validate()
                    )
                    .validate()
                ]
            )
            .validate()
        )

    return minimal_installation_yaml


@pytest.fixture
def minimal_model_yaml_factory(
    yaml_legacy_asset_builder_factory,
    minimal_installation_yaml_factory,
    yaml_fuel_type_builder_factory,
    yaml_asset_configuration_service_factory,
):
    def minimal_model_yaml(fuel_rate: int | str = 50, models: list = None) -> ConfigurationService:
        fuel_name = "fuel"
        installation = minimal_installation_yaml_factory(fuel_name="fuel", fuel_rate=fuel_rate)
        model = (
            yaml_legacy_asset_builder_factory()
            .with_test_data()
            .with_fuel_types([yaml_fuel_type_builder_factory().with_test_data().with_name(fuel_name).validate()])
            .with_installations([installation])
            .with_start("2020-01-01")
            .with_end("2023-01-01")
        )
        if models:
            model.with_models(models)

        model = model.validate()

        return yaml_asset_configuration_service_factory(model, name="minimal_model")

    return minimal_model_yaml


@pytest.fixture
def yaml_model_factory(configuration_service_factory, resource_service_factory):
    def create_yaml_model(
        configuration: ResourceStream | YamlValidator,
        resources: dict[str, MemoryResource],
        nextgen: bool = False,
    ) -> YamlModel:
        if isinstance(configuration, ResourceStream):
            configuration = configuration_service_factory(configuration).get_configuration()

        return YamlModel(
            configuration=configuration,
            resource_service=resource_service_factory(resources, configuration),
            nextgen=nextgen,
        )

    return create_yaml_model


class ExpressionEvaluatorBuilder:
    def from_periods_obj(self, periods: Periods, variables: dict[str, list[float]] = None):
        return VariablesMap(periods=periods, variables=variables)

    def from_periods(self, periods: list[Period], variables: dict[str, list[float]] = None) -> VariablesMap:
        return VariablesMap(periods=Periods(periods), variables=variables)

    def from_time_vector(self, time_vector: list[datetime], variables: dict[str, list[float]] = None) -> VariablesMap:
        return VariablesMap(
            periods=Periods.create_periods(time_vector, include_before=False, include_after=False), variables=variables
        )


@pytest.fixture
def expression_evaluator_factory() -> ExpressionEvaluatorBuilder:
    return ExpressionEvaluatorBuilder()


@pytest.fixture(scope="session", autouse=True)
def with_neqsim_service(request):
    # Ensure that the Neqsim service is started once per test session and stopped at the end
    # We patch the __exit__ method to avoid shutting down the service, until we are all done
    # Then we call shutdown() explicitly when we are done with all tests - to shutdown the service

    with patch.object(NeqsimPy4JService, "__exit__") as mock_exit:
        mock_exit.return_value = False
        with NeqsimService.factory(use_jpype=False).initialize() as neqsim_service:
            yield neqsim_service
            # Capture cache stats before shutdown clears them (regardless of fixture scope)
            # Store in session config so pytest_sessionfinish can access them
            try:
                stats = CacheService.get_all_stats()
                setattr(request.config, _CACHE_STATS_ATTR, stats)
            except Exception as e:
                # Don't fail tests if cache stats collection fails
                setattr(request.config, _CACHE_STATS_ATTR, None)
                if request.config.option.verbose > 0:
                    print(f"\nWarning: Failed to capture cache statistics: {e}")
            neqsim_service.shutdown()


@pytest.fixture
def make_time_series_flow_rate():
    def _make_time_series_flow_rate(
        value: float,
        evaluator: ExpressionEvaluator,
        regularity: Regularity,
        rate_type: RateType | None = None,
        condition_expression: ExpressionType | None = None,
    ) -> ExpressionTimeSeriesFlowRate:
        if rate_type is None:
            rate_type = RateType.CALENDAR_DAY

        return ExpressionTimeSeriesFlowRate(
            time_series_expression=TimeSeriesExpression(
                expression=value, expression_evaluator=evaluator, condition=condition_expression
            ),
            regularity=regularity,
            consumption_rate_type=rate_type,
        )

    return _make_time_series_flow_rate


@pytest.fixture
def make_time_series_power():
    def _make_time_series_power(
        value: float,
        evaluator: ExpressionEvaluator,
        regularity: Regularity,
        rate_type: RateType | None = None,
        condition_expression: ExpressionType | None = None,
    ) -> ExpressionTimeSeriesPower:
        if rate_type is None:
            rate_type = RateType.CALENDAR_DAY

        return ExpressionTimeSeriesPower(
            time_series_expression=TimeSeriesExpression(
                expression=value, expression_evaluator=evaluator, condition=condition_expression
            ),
            regularity=regularity,
            consumption_rate_type=rate_type,
        )

    return _make_time_series_power


@pytest.fixture
def make_time_series_pressure():
    def _make_time_series_pressure(value: float, evaluator: ExpressionEvaluator) -> ExpressionTimeSeriesPressure:
        return ExpressionTimeSeriesPressure(
            time_series_expression=TimeSeriesExpression(expression=value, expression_evaluator=evaluator),
        )

    return _make_time_series_pressure


@pytest.fixture
def make_time_series_fluid_density():
    def _make_time_series_fluid_density(
        value: float, evaluator: ExpressionEvaluator
    ) -> ExpressionTimeSeriesFluidDensity:
        return ExpressionTimeSeriesFluidDensity(
            time_series_expression=TimeSeriesExpression(expression=value, expression_evaluator=evaluator),
        )

    return _make_time_series_fluid_density


@pytest.fixture(scope="session")
def fluid_composition_factory():
    def create_fluid_composition(composition_type: Literal["dry", "medium", "rich", "ultra_rich"] = "medium"):
        if composition_type == "dry":
            return DRY_MW_18P3
        elif composition_type == "medium":
            return MEDIUM_MW_19P4
        elif composition_type == "rich":
            return RICH_MW_21P4
        elif composition_type == "ultra_rich":
            return ULTRA_RICH_MW_24P6

        assert_never(composition_type)

    return create_fluid_composition


@pytest.fixture(scope="session")
def fluid_model_factory(fluid_composition_factory):
    def create_fluid_model(fluid_composition: FluidComposition | None = None, eos_model: EoSModel | None = None):
        return FluidModel(
            composition=fluid_composition or fluid_composition_factory(),
            eos_model=eos_model or EoSModel.SRK,
        )

    return create_fluid_model


@pytest.fixture(scope="session")
def fluid_model_medium(fluid_model_factory, fluid_composition_factory) -> FluidModel:
    return fluid_model_factory(fluid_composition=fluid_composition_factory(composition_type="medium"))


@pytest.fixture(scope="session")
def fluid_model_rich(fluid_model_factory, fluid_composition_factory) -> FluidModel:
    return fluid_model_factory(fluid_composition=fluid_composition_factory(composition_type="rich"))


@pytest.fixture(scope="session")
def fluid_model_ultra_rich(fluid_model_factory, fluid_composition_factory) -> FluidModel:
    return fluid_model_factory(fluid_composition=fluid_composition_factory(composition_type="ultra_rich"))


@pytest.fixture(scope="session")
def fluid_model_dry(fluid_model_factory, fluid_composition_factory) -> FluidModel:
    return fluid_model_factory(fluid_composition=fluid_composition_factory(composition_type="dry"))


@pytest.fixture(scope="session")
def pure_methane_fluid_model(fluid_model_factory) -> FluidModel:
    return fluid_model_factory(
        fluid_composition=FluidComposition(
            water=0.0,
            nitrogen=0.0,
            CO2=0.0,
            methane=1.0,
            ethane=0.0,
            propane=0.0,
            i_butane=0.0,
            n_butane=0.0,
            i_pentane=0.0,
            n_pentane=0.0,
            n_hexane=0.0,
        ),
        eos_model=EoSModel.SRK,
    )


@pytest.fixture(scope="session")
def fluid_service():
    """Session-scoped fluid service singleton for all tests.

    This fixture provides the same NeqSimFluidService.instance() singleton
    that is used in production, ensuring tests benefit from the same caching.
    """
    from ecalc_neqsim_wrapper.fluid_service import NeqSimFluidService

    return NeqSimFluidService.instance()


@pytest.fixture(scope="session")
def stream_factory(fluid_model_factory, fluid_service: FluidService):
    def create_stream(
        standard_rate_m3_per_day: float,
        pressure_bara: float = None,
        temperature_kelvin: float = None,
        fluid_model: FluidModel | None = None,
    ):
        return fluid_service.create_stream_from_standard_rate(
            standard_rate_m3_per_day=standard_rate_m3_per_day,
            fluid_model=fluid_model or fluid_model_factory(),
            pressure_bara=pressure_bara if pressure_bara is not None else STANDARD_PRESSURE_BARA,
            temperature_kelvin=temperature_kelvin if temperature_kelvin is not None else STANDARD_TEMPERATURE_KELVIN,
        )

    return create_stream


def pytest_sessionfinish(session):
    """Print cache statistics at end of test session.

    Stats are captured in the with_neqsim_service fixture teardown before
    CacheService.clear_all() is called, making this work regardless of fixture scope.
    Only prints when pytest is run with verbose output (-v or -vv).
    """
    # Only proceed if verbose mode is enabled
    if session.config.option.verbose == 0:
        return

    # Retrieve stats captured before shutdown
    stats = getattr(session.config, _CACHE_STATS_ATTR, None)

    if stats:
        print("\n=== Cache Statistics ===")
        for name, s in stats.items():
            print(
                f"  {name}: {s['hit_rate_percent']}% hit rate, "
                f"{s['hits']} hits, {s['misses']} misses, "
                f"{s['size']}/{s['max_size']} entries"
            )


TEST_NAMESPACE = UUID("7b39773d-f0ae-49b7-b9c6-909b15a112e8")


@pytest.fixture
def patch_uuid():
    fixed_uuids = [uuid5(TEST_NAMESPACE, str(number)) for number in range(1000)]

    # Patch the uuid.uuid4 function to return values from the list sequentially
    with patch("uuid.uuid4", side_effect=fixed_uuids):
        yield


@pytest.fixture
def period():
    return Period(start=datetime(2020, 1, 1), end=datetime(2030, 1, 1))


@pytest.fixture
def process_simulation_mapper_factory(
    expression_evaluator_factory,
    period,
):
    """
    Factory fixture that returns a ProcessSimulationMapper.
    Call with references dict to register pipelines/units for reference resolution.
    Call without arguments for backward compatibility (empty references).
    """
    default_expression_evaluator = expression_evaluator_factory.from_periods(periods=[period])

    def _create(
        references: dict | None = None,
        compressor_equipment_ids: dict | None = None,
        shafts: dict[str, ShaftEquipment] | None = None,
        timeline_event_service: TimelineEventService | None = None,
        timeline_phase_service: TimelinePhaseService | None = None,
        expression_evaluator: ExpressionEvaluator | None = None,
    ):
        if compressor_equipment_ids is None:
            compressor_equipment_ids = _compressor_equipment_ids_for_pipelines(references or {})
        return ProcessSimulationMapper(
            expression_evaluator=expression_evaluator or default_expression_evaluator,
            references=references or {},
            resources={},
            shafts=shafts or _shafts_for_pipelines(references or {}, compressor_equipment_ids),
            compressor_equipment_ids=compressor_equipment_ids,
            timeline_event_service=timeline_event_service or TimelineEventService(timeline_events=[]),
            timeline_phase_service=timeline_phase_service or TimelinePhaseService(timeline_phases=[]),
        )

    return _create


def _shafts_for_pipelines(references: dict, compressor_equipment_ids: dict) -> dict:
    """One shaft per referenced pipeline, with all its compressors on it, as a valid model would give."""
    return {
        f"{reference.name} shaft": ShaftEquipment(
            name=f"{reference.name} shaft",
            compressor_equipment_ids=[
                compressor_equipment_ids[process_unit.compressor]
                for process_unit in reference.process_units
                if isinstance(process_unit, YamlCompressorProcessUnitInstance)
            ],
        )
        for reference in references.values()
        if isinstance(reference, YamlProcessPipeline)
    }


def _compressor_equipment_ids_for_pipelines(references: dict) -> dict:
    """Generate a compressor equipment id for every compressor placed in the referenced pipelines, as YamlModel would."""
    return {
        process_unit.compressor: CompressorEquipment(name=process_unit.compressor).get_id()
        for reference in references.values()
        if isinstance(reference, YamlProcessPipeline)
        for process_unit in reference.process_units
        if isinstance(process_unit, YamlCompressorProcessUnitInstance)
    }


@pytest.fixture
def energy_network_mapper_factory():
    """
    Factory fixture that returns an EnergyNetworkMapper.
    Call with shafts (name to ShaftEquipment) to give drive trains their compressors or pump. Default is no shafts.
    """

    def _create(
        shafts: dict | None = None,
        compressor_equipment_ids: dict | None = None,
        pump_equipment_ids: dict | None = None,
        definitions=None,
        timeline_event_service=None,
    ):
        return EnergyNetworkMapper(
            shafts=shafts or {},
            compressor_equipment_ids=compressor_equipment_ids or {},
            pump_equipment_ids=pump_equipment_ids or {},
            definitions=definitions,
            timeline_event_service=timeline_event_service or TimelineEventService(timeline_events=[]),
        )

    return _create
