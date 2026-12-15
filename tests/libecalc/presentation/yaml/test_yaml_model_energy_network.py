from datetime import datetime
from io import StringIO

import pytest
import yaml

from libecalc.energy.energy_network_simulation import EnergyNetworkSimulation
from libecalc.presentation.yaml.model_validation_exception import ModelValidationException
from libecalc.presentation.yaml.yaml_entities import MemoryResource, ResourceStream
from libecalc.testing.yaml_builder import YamlAssetBuilder, YamlTimeSeriesBuilder


def test_returns_nothing_without_an_energy_network(minimal_model_yaml_factory, yaml_model_factory):
    model = yaml_model_factory(configuration=minimal_model_yaml_factory().get_configuration(), resources={})

    assert model.get_energy_network() == (None, (), (), [])


def test_input_capacity_reads_a_time_series_referenced_only_by_the_junction(yaml_model_factory):
    """The evaluator only loads referenced time series, so a reference nested in INPUT must be found and used."""
    asset = (
        YamlAssetBuilder()
        .with_time_series([YamlTimeSeriesBuilder().with_name("SIM1").with_type("DEFAULT").with_file("SIM1").validate()])
        .with_start("2020-01-01")
        .with_end("2022-01-01")
        .validate()
    )
    data = asset.model_dump(by_alias=True, exclude_unset=True, mode="json")
    data["ENERGY_NETWORK"] = {
        "SOURCES": [{"NAME": "grid", "TYPE": "ELECTRICAL_SOURCE"}, {"NAME": "wind", "TYPE": "ELECTRICAL_SOURCE"}],
        "UNITS": [
            {
                "NAME": "bus",
                "TYPE": "ELECTRICAL_BUS",
                "INPUT": [{"NAME": "grid", "CAPACITY": "SIM1;GRID_LIMIT"}, "wind"],
                "DISPATCH_STRATEGY": "PRIORITY",
            },
            {"NAME": "load", "TYPE": "ELECTRICAL_CONSUMER", "INPUT": "bus", "LOAD": 10},
        ],
    }
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="energy_network_model"),
        resources={
            "SIM1": MemoryResource(
                data=[["2020-01-01", "2021-01-01"], [6, 8]],
                headers=["DATE", "GRID_LIMIT"],
            )
        },
        nextgen=True,
    )

    topology, energy_unit_factories, consumers, _periods = model.get_energy_network()

    assert topology is not None
    simulation = EnergyNetworkSimulation(topology=topology, energy_unit_factories=energy_unit_factories)
    (load,) = consumers
    assert load.demand.expression is not None
    (load_connection,) = topology.get_incoming_connections(load.get_id())
    factories_by_name = {factory.get_name(): factory for factory in energy_unit_factories}
    grid_to_bus = topology.get_connection(factories_by_name["grid"].get_id(), factories_by_name["bus"].get_id())

    grid_shares = [
        simulation.run(
            {load_connection.id: load.get_demand(period)},
            period=period,
        )
        .get_energy()[grid_to_bus.id]
        .value
        for period in load.demand.expression.get_periods()
    ]

    assert grid_shares == pytest.approx([6, 8])


CURVE = {"LOAD": [2, 4, 8], "EFFICIENCY": [0.1, 0.2, 0.3]}
TURBINE_LHV = 38
# 5 MW sits between the points: efficiency 0.225, so fuel = 5 * 86400 / 38 / 0.225
EXPECTED_FUEL = 5 * 86400 / TURBINE_LHV / 0.225


def _turbine_model_data(model, definitions, base_data_factory, load=5, changes=None):
    data = base_data_factory()
    data["DEFINITIONS"] = definitions
    turbine = {"NAME": "turbine", "TYPE": "GAS_TURBINE", "INPUT": "fuel", "MODEL": model}
    if changes is not None:
        turbine["CHANGES"] = changes
    data["ENERGY_NETWORK"] = {
        "SOURCES": [{"NAME": "fuel", "TYPE": "FUEL_GAS_SOURCE", "LOWER_HEATING_VALUE": TURBINE_LHV}],
        "UNITS": [
            turbine,
            {"NAME": "load", "TYPE": "MECHANICAL_CONSUMER", "INPUT": "turbine", "LOAD": load},
        ],
    }
    return data


@pytest.fixture
def turbine_network_data_factory(yaml_asset_builder_factory):
    def create():
        asset = yaml_asset_builder_factory().with_test_data().with_start("2020-01-01").with_end("2021-01-01").validate()
        return asset.model_dump(by_alias=True, exclude_unset=True, mode="json")

    return create


@pytest.fixture
def latest_network_data_factory(yaml_asset_builder_factory):
    def create():
        asset = yaml_asset_builder_factory().with_start("2020-01-01").with_end("2022-01-01").validate()
        return asset.model_dump(by_alias=True, exclude_unset=True, mode="json")

    return create


def _run_turbine_per_period(model):
    topology, factories, consumers, _ = model.get_energy_network()
    simulation = EnergyNetworkSimulation(topology=topology, energy_unit_factories=factories)
    (load,) = consumers
    (load_connection,) = topology.get_incoming_connections(load.get_id())
    factories_by_name = {factory.get_name(): factory for factory in factories}
    fuel_connection = topology.get_connection(factories_by_name["fuel"].get_id(), factories_by_name["turbine"].get_id())
    results_by_period_start = {}
    for period in load.demand.expression.get_periods():
        result = simulation.run({load_connection.id: load.get_demand(period)}, period=period)
        results_by_period_start[period.start] = (
            result.get_energy()[fuel_connection.id].value,
            result.get_capacity_failures(),
        )
    return results_by_period_start


def _run_turbine(model):
    (fuel_and_capacity_failures,) = _run_turbine_per_period(model).values()
    return fuel_and_capacity_failures


@pytest.mark.parametrize("source", ["inline", "file"])
def test_gas_turbine_fuel_follows_its_model(source, turbine_network_data_factory, yaml_model_factory):
    resources = {}
    curve = CURVE
    if source == "file":
        curve = {"FILE": "curve.csv"}
        resources["curve.csv"] = MemoryResource(data=[[2, 4, 8], [0.1, 0.2, 0.3]], headers=["LOAD", "EFFICIENCY"])
    turbine = {"TYPE": "LOAD_TO_EFFICIENCY", "CURVE": curve}
    data = _turbine_model_data(turbine, {}, turbine_network_data_factory)

    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="turbine_model"),
        resources=resources,
        nextgen=True,
    )

    fuel, _ = _run_turbine(model)
    assert fuel == pytest.approx(EXPECTED_FUEL)


@pytest.mark.parametrize(("load", "exceeds_curve"), [(6, False), (10, True)])
def test_gas_turbine_curve_limit_reaches_the_simulation(
    load, exceeds_curve, turbine_network_data_factory, yaml_model_factory
):
    turbine = {"TYPE": "LOAD_TO_EFFICIENCY", "CURVE": CURVE}
    data = _turbine_model_data(turbine, {}, turbine_network_data_factory, load=load)
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="turbine_model"),
        resources={},
        nextgen=True,
    )

    fuel, capacity_failures = _run_turbine(model)

    # Max power is the last curve load, 8 MW
    efficiency = 0.2 + 0.1 * (min(load, 8) - 4) / 4
    assert fuel == pytest.approx(load * 86400 / TURBINE_LHV / efficiency)
    assert bool(capacity_failures) is exceeds_curve


@pytest.mark.parametrize("file_key", ["FILE", "file"])
def test_turbine_file_is_listed_as_facility_resource(
    file_key, turbine_network_data_factory, configuration_service_factory
):
    turbine = {"TYPE": "LOAD_TO_EFFICIENCY", "CURVE": {file_key: "curve.csv"}}
    data = _turbine_model_data(turbine, {}, turbine_network_data_factory)

    configuration = configuration_service_factory(
        ResourceStream(stream=StringIO(yaml.dump(data)), name="turbine_model")
    ).get_configuration()

    assert "curve.csv" in configuration.facility_resource_names


@pytest.mark.parametrize(
    ("resources", "message"),
    [
        ({"curve.csv": MemoryResource(data=[[2, 4, 8], [0.1, 0.2, 0.3]], headers=["LOAD", "EFF"])}, "EFFICIENCY"),
        (
            {"curve.csv": MemoryResource(data=[[2, 4, "x"], [0.1, 0.2, 0.3]], headers=["LOAD", "EFFICIENCY"])},
            "non-numeric",
        ),
        (
            {"curve.csv": MemoryResource(data=[[8, 4, 0], [0.3, 0.2, 0]], headers=["LOAD", "EFFICIENCY"])},
            "FILE 'curve.csv'.*strictly increasing",
        ),
    ],
)
def test_gas_turbine_file_errors_are_reported(resources, message, turbine_network_data_factory, yaml_model_factory):
    turbine = {"TYPE": "LOAD_TO_EFFICIENCY", "CURVE": {"FILE": "curve.csv"}}
    data = _turbine_model_data(turbine, {}, turbine_network_data_factory)
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="turbine_model"),
        resources=resources,
        nextgen=True,
    )

    with pytest.raises(ModelValidationException, match=message):
        model.get_energy_network()


def test_invalid_inline_turbine_model_is_reported_at_the_model(turbine_network_data_factory, yaml_model_factory):
    turbine = {"TYPE": "LOAD_TO_EFFICIENCY", "CURVE": {"LOAD": [2, 4, 8], "EFFICIENCY": [0.1, 0.2, 1.5]}}
    data = _turbine_model_data(turbine, {}, turbine_network_data_factory)
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="turbine_model"),
        resources={},
        nextgen=True,
    )

    with pytest.raises(ModelValidationException) as exc_info:
        model.get_energy_network()

    (error,) = exc_info.value.errors()
    assert error.location.keys[:5] == ["ENERGY_NETWORK", "UNITS", 0, "GAS_TURBINE", "MODEL"]
    assert "Got 1.5 at load 8" in error.message


@pytest.mark.parametrize("headers", [["load", "efficiency"], ["Load", "EFFICIENCY"]])
def test_turbine_file_headers_are_case_insensitive(headers, turbine_network_data_factory, yaml_model_factory):
    turbine = {"TYPE": "LOAD_TO_EFFICIENCY", "CURVE": {"FILE": "curve.csv"}}
    data = _turbine_model_data(turbine, {}, turbine_network_data_factory)
    resources = {"curve.csv": MemoryResource(data=[[2, 4, 8], [0.1, 0.2, 0.3]], headers=headers)}
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="turbine_model"),
        resources=resources,
        nextgen=True,
    )

    fuel, _ = _run_turbine(model)

    assert fuel == pytest.approx(EXPECTED_FUEL)


def test_turbine_model_resolved_from_definitions_still_validates_file_existence(
    turbine_network_data_factory, yaml_model_factory
):
    turbine = {"TYPE": "LOAD_TO_EFFICIENCY", "CURVE": {"FILE": "missing.csv"}}
    data = _turbine_model_data(
        "my_turbine", {"PERFORMANCE_CURVES": {"my_turbine": turbine}}, turbine_network_data_factory
    )
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="turbine_model"),
        resources={},
        nextgen=True,
    )

    with pytest.raises(ModelValidationException, match="resource not found"):
        model.get_energy_network()


def test_invalid_inline_turbine_file_is_still_validated_for_existence(turbine_network_data_factory, yaml_model_factory):
    turbine = {"TYPE": "LOAD_TO_EFFICIENCY", "CURVE": {"FILE": "missing.csv"}}
    data = _turbine_model_data(turbine, {}, turbine_network_data_factory)
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="turbine_model"),
        resources={},
        nextgen=True,
    )

    with pytest.raises(ModelValidationException, match="resource not found"):
        model.get_energy_network()


def test_gas_turbine_model_is_resolved_from_definitions(turbine_network_data_factory, yaml_model_factory):
    turbine = {"TYPE": "LOAD_TO_EFFICIENCY", "CURVE": CURVE}
    data = _turbine_model_data(
        "my_turbine", {"PERFORMANCE_CURVES": {"my_turbine": turbine}}, turbine_network_data_factory
    )
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="turbine_model"),
        resources={},
        nextgen=True,
    )

    fuel, _ = _run_turbine(model)

    assert fuel == pytest.approx(EXPECTED_FUEL)


def test_turbine_definition_reference_not_found_is_reported(turbine_network_data_factory, yaml_model_factory):
    data = _turbine_model_data("missing_turbine", {}, turbine_network_data_factory)
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="turbine_model"),
        resources={},
        nextgen=True,
    )

    with pytest.raises(ModelValidationException, match="missing_turbine.*not found. Available definitions"):
        model.get_energy_network()


TURBINE_AFTER_UPGRADE = {"TYPE": "LOAD_TO_EFFICIENCY", "CURVE": {"LOAD": [2, 4, 8], "EFFICIENCY": [0.2, 0.4, 0.6]}}
# The upgraded curve doubles every efficiency, so the same load burns half the fuel.
EXPECTED_FUEL_AFTER_UPGRADE = EXPECTED_FUEL / 2


@pytest.mark.parametrize(
    ("change_to", "definitions"),
    [
        pytest.param(TURBINE_AFTER_UPGRADE, {}, id="inline"),
        pytest.param(
            "upgraded_turbine", {"PERFORMANCE_CURVES": {"upgraded_turbine": TURBINE_AFTER_UPGRADE}}, id="reference"
        ),
    ],
)
def test_gas_turbine_change_switches_fuel_model_at_the_timeline_date(
    change_to, definitions, latest_network_data_factory, yaml_model_factory
):
    data = _turbine_model_data(
        {"TYPE": "LOAD_TO_EFFICIENCY", "CURVE": CURVE},
        definitions,
        latest_network_data_factory,
        changes=[{"REF": "upgrade", "CHANGE_TO": change_to}],
    )
    data["TIMELINE"] = {"EVENTS": {"upgrade": {"TYPE": "ENERGY_EFFICIENCY_MEASURE", "FROM": "2021-01-01"}}}
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="turbine_model"),
        resources={},
        nextgen=True,
    )

    results_by_period_start = _run_turbine_per_period(model)

    assert results_by_period_start[datetime(2020, 1, 1)][0] == pytest.approx(EXPECTED_FUEL)
    assert results_by_period_start[datetime(2021, 1, 1)][0] == pytest.approx(EXPECTED_FUEL_AFTER_UPGRADE)


def test_gas_turbine_change_rejects_a_generator_curve(latest_network_data_factory, yaml_model_factory):
    data = _turbine_model_data(
        {"TYPE": "LOAD_TO_EFFICIENCY", "CURVE": CURVE},
        {"PERFORMANCE_CURVES": {"generator": {"TYPE": "POWER_TO_FUEL", "CURVE": {"POWER": [5, 10], "FUEL": [1, 2]}}}},
        latest_network_data_factory,
        changes=[{"REF": "upgrade", "CHANGE_TO": "generator"}],
    )
    data["TIMELINE"] = {"EVENTS": {"upgrade": {"TYPE": "ENERGY_EFFICIENCY_MEASURE", "FROM": "2021-01-01"}}}
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="turbine_model"),
        resources={},
        nextgen=True,
    )

    with pytest.raises(
        ModelValidationException,
        match="resolved to type .YamlGeneratorDefinition., but expected one of: YamlTurbineDefinition",
    ):
        model.get_energy_network()


GENERATOR_SET_MODEL = {"TYPE": "POWER_TO_FUEL", "CURVE": {"POWER": [5, 10], "FUEL": [20000, 35000]}}
# 7 MW sits between the points: fuel is interpolated linearly, so fuel = 20000 + (35000 - 20000) * (7 - 5) / (10 - 5)
EXPECTED_GENERATOR_SET_FUEL = 20000 + (35000 - 20000) * (7 - 5) / (10 - 5)


def _generator_set_model_data(model, definitions, base_data_factory, load=7.0, changes=None):
    data = base_data_factory()
    data["DEFINITIONS"] = definitions
    generator_set = {"NAME": "genset", "TYPE": "GENERATOR_SET", "INPUT": "fuel", "MODEL": model}
    if changes is not None:
        generator_set["CHANGES"] = changes
    data["ENERGY_NETWORK"] = {
        "SOURCES": [{"NAME": "fuel", "TYPE": "FUEL_GAS_SOURCE"}],
        "UNITS": [
            generator_set,
            {"NAME": "load", "TYPE": "ELECTRICAL_CONSUMER", "INPUT": "genset", "LOAD": load},
        ],
    }
    return data


def _run_generator_set_per_period(model):
    topology, factories, consumers, _ = model.get_energy_network()
    simulation = EnergyNetworkSimulation(topology=topology, energy_unit_factories=factories)
    (load,) = consumers
    (load_connection,) = topology.get_incoming_connections(load.get_id())
    factories_by_name = {factory.get_name(): factory for factory in factories}
    fuel_connection = topology.get_connection(factories_by_name["fuel"].get_id(), factories_by_name["genset"].get_id())
    results_by_period_start = {}
    for period in load.demand.expression.get_periods():
        result = simulation.run({load_connection.id: load.get_demand(period)}, period=period)
        results_by_period_start[period.start] = (
            result.get_energy()[fuel_connection.id].value,
            result.get_capacity_failures(),
        )
    return results_by_period_start


def _run_generator_set(model):
    (fuel_and_capacity_failures,) = _run_generator_set_per_period(model).values()
    return fuel_and_capacity_failures


def test_generator_set_fuel_follows_its_model(turbine_network_data_factory, yaml_model_factory):
    data = _generator_set_model_data(GENERATOR_SET_MODEL, {}, turbine_network_data_factory)
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="generator_set_model"),
        resources={},
        nextgen=True,
    )

    fuel, _ = _run_generator_set(model)
    assert fuel == pytest.approx(EXPECTED_GENERATOR_SET_FUEL)


def _run_energy_failures(model):
    topology, factories, consumers, _ = model.get_energy_network()
    names = {factory.get_id(): factory.get_name() for factory in factories}
    simulation = EnergyNetworkSimulation(topology=topology, energy_unit_factories=factories)
    (period,) = consumers[0].demand.expression.get_periods()
    demands = {}
    for consumer in consumers:
        (connection,) = topology.get_incoming_connections(consumer.get_id())
        demands[connection.id] = consumer.get_demand(period)
    result = simulation.run(demands, period=period)
    return (
        {names[id]: (f.required_energy.value, f.capacity.value) for id, f in result.get_capacity_failures().items()},
        {
            names[id]: (f.required_energy.value, f.minimum_load.value)
            for id, f in result.get_minimum_load_failures().items()
        },
    )


def test_two_generator_sets_report_both_kinds_of_failure(turbine_network_data_factory, yaml_model_factory):
    data = _generator_set_model_data(GENERATOR_SET_MODEL, {}, turbine_network_data_factory, load=12)
    data["ENERGY_NETWORK"]["UNITS"] += [
        {"NAME": "second_genset", "TYPE": "GENERATOR_SET", "INPUT": "fuel", "MODEL": GENERATOR_SET_MODEL},
        {"NAME": "second_load", "TYPE": "ELECTRICAL_CONSUMER", "INPUT": "second_genset", "LOAD": 2},
    ]
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="generator_set_model"),
        resources={},
        nextgen=True,
    )

    assert _run_energy_failures(model) == ({"genset": (12, 10)}, {"second_genset": (2, 5)})


def test_generator_set_model_is_resolved_from_definitions(turbine_network_data_factory, yaml_model_factory):
    generator_set_model = GENERATOR_SET_MODEL
    data = _generator_set_model_data(
        "my_generator", {"PERFORMANCE_CURVES": {"my_generator": generator_set_model}}, turbine_network_data_factory
    )
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="generator_set_model"),
        resources={},
        nextgen=True,
    )

    fuel, _ = _run_generator_set(model)
    assert fuel == pytest.approx(EXPECTED_GENERATOR_SET_FUEL)


def test_generator_set_definition_reference_not_found_is_reported(turbine_network_data_factory, yaml_model_factory):
    data = _generator_set_model_data("missing_generator", {}, turbine_network_data_factory)
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="generator_set_model"),
        resources={},
        nextgen=True,
    )

    with pytest.raises(ModelValidationException, match="missing_generator.*not found. Available definitions"):
        model.get_energy_network()


def test_invalid_inline_generator_set_model_is_reported_at_the_model(turbine_network_data_factory, yaml_model_factory):
    bad_model = {"TYPE": "POWER_TO_FUEL", "CURVE": {"POWER": [5, 10], "FUEL": [20000, -5]}}  # fuel must not be negative
    data = _generator_set_model_data(bad_model, {}, turbine_network_data_factory)
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="generator_set_model"),
        resources={},
        nextgen=True,
    )

    with pytest.raises(ModelValidationException) as exc_info:
        model.get_energy_network()

    (error,) = exc_info.value.errors()
    assert error.location.keys[:5] == ["ENERGY_NETWORK", "UNITS", 0, "GENERATOR_SET", "MODEL"]
    assert "must not be negative" in error.message


def test_generator_set_engine_is_resolved_from_definitions(turbine_network_data_factory, yaml_model_factory):
    """ENGINE on an engine-driven GENERATOR_SET.MODEL follows the same DEFINITIONS.PERFORMANCE_CURVES
    reference resolution as GAS_TURBINE/DIESEL_ENGINE's MODEL."""
    generator_efficiency = 0.9
    # power demand (4.5 MW) / generator_efficiency (0.9) = engine load 5, matching EXPECTED_FUEL's setup.
    engine_model = {"TYPE": "GAS_TURBINE_DRIVEN", "ENGINE": "my_turbine", "GENERATOR_EFFICIENCY": generator_efficiency}
    data = _generator_set_model_data(
        engine_model,
        {"PERFORMANCE_CURVES": {"my_turbine": {"TYPE": "LOAD_TO_EFFICIENCY", "CURVE": CURVE}}},
        turbine_network_data_factory,
        load=4.5,
    )
    data["ENERGY_NETWORK"]["SOURCES"][0]["LOWER_HEATING_VALUE"] = TURBINE_LHV
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="generator_set_engine_model"),
        resources={},
        nextgen=True,
    )

    fuel, _ = _run_generator_set(model)
    assert fuel == pytest.approx(EXPECTED_FUEL)


def test_generator_set_engine_rejects_a_generator_curve(turbine_network_data_factory, yaml_model_factory):
    engine_model = {"TYPE": "GAS_TURBINE_DRIVEN", "ENGINE": "my_generator", "GENERATOR_EFFICIENCY": 0.9}
    data = _generator_set_model_data(
        engine_model,
        {
            "PERFORMANCE_CURVES": {
                "my_generator": {"TYPE": "POWER_TO_FUEL", "CURVE": {"POWER": [5, 10], "FUEL": [1, 2]}}
            }
        },
        turbine_network_data_factory,
    )
    data["ENERGY_NETWORK"]["SOURCES"][0]["LOWER_HEATING_VALUE"] = TURBINE_LHV
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="generator_set_engine_model"),
        resources={},
        nextgen=True,
    )

    with pytest.raises(
        ModelValidationException,
        match="resolved to type .YamlGeneratorDefinition., but expected one of: YamlTurbineDefinition",
    ):
        model.get_energy_network()


GENERATOR_SET_MODEL_AFTER_UPGRADE = {"TYPE": "POWER_TO_FUEL", "CURVE": {"POWER": [5, 10], "FUEL": [10000, 20000]}}
EXPECTED_GENERATOR_SET_FUEL_AFTER_UPGRADE = 10000 + (20000 - 10000) * (7 - 5) / (10 - 5)


def test_generator_set_change_switches_fuel_model_at_the_timeline_date(latest_network_data_factory, yaml_model_factory):
    data = _generator_set_model_data(
        GENERATOR_SET_MODEL,
        {},
        latest_network_data_factory,
        changes=[{"REF": "upgrade", "CHANGE_TO": GENERATOR_SET_MODEL_AFTER_UPGRADE}],
    )
    data["TIMELINE"] = {"EVENTS": {"upgrade": {"TYPE": "ENERGY_EFFICIENCY_MEASURE", "FROM": "2021-01-01"}}}
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="generator_set_model"),
        resources={},
        nextgen=True,
    )

    results_by_period_start = _run_generator_set_per_period(model)

    assert results_by_period_start[datetime(2020, 1, 1)][0] == pytest.approx(EXPECTED_GENERATOR_SET_FUEL)
    assert results_by_period_start[datetime(2021, 1, 1)][0] == pytest.approx(EXPECTED_GENERATOR_SET_FUEL_AFTER_UPGRADE)


def test_generator_set_changes_on_the_same_date_are_reported(latest_network_data_factory, yaml_model_factory):
    data = _generator_set_model_data(
        GENERATOR_SET_MODEL,
        {},
        latest_network_data_factory,
        changes=[
            {"REF": "upgrade", "CHANGE_TO": GENERATOR_SET_MODEL_AFTER_UPGRADE},
            {"REF": "second_upgrade", "CHANGE_TO": GENERATOR_SET_MODEL},
        ],
    )
    data["TIMELINE"] = {
        "EVENTS": {
            "upgrade": {"TYPE": "ENERGY_EFFICIENCY_MEASURE", "FROM": "2021-01-01"},
            "second_upgrade": {"TYPE": "ENERGY_EFFICIENCY_MEASURE", "FROM": "2021-01-01"},
        }
    }
    model = yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="generator_set_model"),
        resources={},
        nextgen=True,
    )

    with pytest.raises(ModelValidationException, match="Only one model event is allowed per date.*2021-01-01"):
        model.get_energy_network()


_EFFICIENCY_UNITS = [("ELECTRICAL_MOTOR", "MECHANICAL_CONSUMER"), ("ELECTRICAL_CABLE", "ELECTRICAL_CONSUMER")]


def _efficiency_model(unit_type, consumer_type, efficiency_values, yaml_model_factory):
    asset = (
        YamlAssetBuilder()
        .with_time_series([YamlTimeSeriesBuilder().with_name("SIM1").with_type("DEFAULT").with_file("SIM1").validate()])
        .with_start("2020-01-01")
        .with_end("2022-01-01")
        .validate()
    )
    data = asset.model_dump(by_alias=True, exclude_unset=True, mode="json")
    data["ENERGY_NETWORK"] = {
        "SOURCES": [{"NAME": "grid", "TYPE": "ELECTRICAL_SOURCE"}],
        "UNITS": [
            {"NAME": "link", "TYPE": unit_type, "INPUT": "grid", "EFFICIENCY": "SIM1;EFF"},
            {"NAME": "load", "TYPE": consumer_type, "INPUT": "link", "LOAD": 1},
        ],
    }
    return yaml_model_factory(
        configuration=ResourceStream(stream=StringIO(yaml.dump(data)), name="efficiency_model"),
        resources={
            "SIM1": MemoryResource(
                data=[["2020-01-01", "2021-01-01"], efficiency_values],
                headers=["DATE", "EFF"],
            ),
        },
        nextgen=True,
    )


@pytest.mark.parametrize(("unit_type", "consumer_type"), _EFFICIENCY_UNITS)
def test_efficiency_from_a_time_series_outside_the_valid_range_is_reported(
    unit_type, consumer_type, yaml_model_factory
):
    model = _efficiency_model(unit_type, consumer_type, [0.9, 0], yaml_model_factory)

    with pytest.raises(ModelValidationException) as exc_info:
        model.get_energy_network()

    (error,) = exc_info.value.errors()
    assert error.location.keys == ("ENERGY_NETWORK", "UNITS", 0, "EFFICIENCY")
    assert error.file_context is not None
    assert "EFFICIENCY for 'link' must be in (0, 1], got 0.0 in period 2021-01-01" in error.message


def test_efficiency_from_a_time_series_within_the_valid_range_is_accepted(yaml_model_factory):
    model = _efficiency_model("ELECTRICAL_CABLE", "ELECTRICAL_CONSUMER", [0.9, 1], yaml_model_factory)

    topology, _, _, _ = model.get_energy_network()

    assert topology is not None
