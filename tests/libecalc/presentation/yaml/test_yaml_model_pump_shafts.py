from collections import defaultdict
from io import StringIO

import pytest

from libecalc.ecalc_model.equipment.equipment_id import EquipmentId
from libecalc.ecalc_model.process.pump.pump_simulation_evaluation import evaluate_pump_simulation
from libecalc.energy.energy_network_simulation import EnergyNetworkSimulation
from libecalc.energy.energy_types import MechanicalPower
from libecalc.presentation.yaml.domain.energy.pump import TimeSeriesProcessPump
from libecalc.presentation.yaml.model import YamlModel
from libecalc.presentation.yaml.yaml_entities import ResourceStream
from libecalc.presentation.yaml.yaml_models.pyyaml_yaml_model import PyYamlYamlModel
from libecalc.presentation.yaml.yaml_types.components.yaml_expression_type import YamlExpressionType
from libecalc.presentation.yaml.yaml_types.energy.yaml_energy_network import YamlComponent
from libecalc.presentation.yaml.yaml_types.pump.yaml_pump_simulation import YamlPumpPressureControl
from libecalc.presentation.yaml.yaml_types.yaml_pump import YamlPump
from libecalc.testing.energy_builders import (
    YamlDriveTrainBuilder,
    YamlElectricalMotorBuilder,
    YamlElectricalSourceBuilder,
    YamlEnergyNetworkBuilder,
)
from libecalc.testing.pump_builders import (
    YamlLiquidInletStreamBuilder,
    YamlPumpCommonStreamDistributionBuilder,
    YamlPumpPipelineBuilder,
    YamlPumpSimulationBuilder,
    shafts_for_pumps,
)
from libecalc.testing.yaml_builder import YamlAssetBuilder

# The inlet stream is 12000 m3/day, 500 m3/h, at 10 bara. The single-speed test pump gives 90 to 60 bar of head
# between 200 and 1000 m3/h, so a downstream choke drops the pressure to 50 bara at any rate fraction used here.
PUMP_A = "pump_a"
PUMP_B = "pump_b"
MOTOR_EFFICIENCY = 0.9


def _motor(name: str) -> YamlComponent:
    return (
        YamlElectricalMotorBuilder()
        .with_name(name)
        .with_input("grid")
        .with_efficiency(MOTOR_EFFICIENCY)
        .with_capacity(100)
        .validate()
    )


def _drive_train(motor: str, pump: str) -> YamlComponent:
    return YamlDriveTrainBuilder().with_input(motor).with_shaft(f"{pump}_shaft").validate()


def _model(yaml_model_factory, rate_fractions: list[YamlExpressionType], motor_by_pump: dict[str, str]) -> YamlModel:
    pump_pipelines = [
        YamlPumpPipelineBuilder().with_name(f"{pump}_line").with_pump_item(pump).validate() for pump in (PUMP_A, PUMP_B)
    ]
    simulation_builder = YamlPumpSimulationBuilder().with_name("injection")
    for pump_pipeline in pump_pipelines:
        simulation_builder.with_pipeline(
            pump_pipeline, outlet_pressure=50, pressure_control=YamlPumpPressureControl.DOWNSTREAM_CHOKE
        )
    simulation = simulation_builder.with_stream_distribution(
        YamlPumpCommonStreamDistributionBuilder()
        .with_inlet_stream(YamlLiquidInletStreamBuilder().with_test_data().validate())
        .with_rate_fractions(
            [
                {
                    pump_pipeline.name: rate_fraction
                    for pump_pipeline, rate_fraction in zip(pump_pipelines, rate_fractions, strict=True)
                }
            ]
        )
        .validate()
    ).validate()
    energy_network = (
        YamlEnergyNetworkBuilder()
        .with_sources([YamlElectricalSourceBuilder().with_name("grid").validate()])
        .with_units(
            [
                *(_motor(motor) for motor in dict.fromkeys(motor_by_pump.values())),
                *(_drive_train(motor, pump) for pump, motor in motor_by_pump.items()),
            ]
        )
        .validate()
    )
    asset = (
        YamlAssetBuilder()
        .with_start("2020-01-01")
        .with_end("2021-01-01")
        .with_pumps([YamlPump(name=PUMP_A), YamlPump(name=PUMP_B)])
        .with_shafts(shafts_for_pumps(*pump_pipelines))
        .with_pump_pipelines(pump_pipelines)
        .with_pump_simulations([simulation])
        .with_energy_network(energy_network)
        .validate()
    )
    asset_dict = asset.model_dump(serialize_as_any=True, mode="json", exclude_unset=True, by_alias=True)
    stream = ResourceStream(name="test_model", stream=StringIO(PyYamlYamlModel.dump_yaml(yaml_dict=asset_dict)))
    return yaml_model_factory(configuration=stream, resources={}, nextgen=True)


def _shaft_power_mw_by_pump(model: YamlModel) -> dict[EquipmentId, float]:
    pump_pipelines, [pump_simulation] = model.get_pump_simulations()
    [period_result] = evaluate_pump_simulation(pump_simulation, pump_pipelines).period_results
    return {
        problem_result.pump_equipment_id: problem_result.solution.pump_result.shaft_power_mw
        for pipeline_result in period_result.pipeline_results
        for problem_result in pipeline_result.problem_results
    }


def _electrical_power_mw_by_motor(model: YamlModel, shaft_power_mw: dict[EquipmentId, float]) -> dict[str, float]:
    """Runs the energy network with each pump's shaft power as its demand, as the caller of libecalc does."""
    topology, energy_unit_factories, consumers, [period] = model.get_energy_network()
    assert topology is not None
    demands = {}
    for pump in consumers:
        assert isinstance(pump, TimeSeriesProcessPump)
        (connection,) = topology.get_incoming_connections(pump.get_id())
        demands[connection.id] = MechanicalPower(shaft_power_mw[pump.pump_equipment_id])

    network = EnergyNetworkSimulation(topology=topology, energy_unit_factories=energy_unit_factories).run(
        demands, period=period
    )

    factories_by_name = {factory.get_name(): factory for factory in energy_unit_factories}
    grid_id = factories_by_name["grid"].get_id()
    return {
        name: network.get_energy()[topology.get_connection(grid_id, factory.get_id()).id].value
        for name, factory in factories_by_name.items()
        if name != "grid"
    }


@pytest.mark.parametrize(
    "rate_fractions, motor_by_pump",
    [
        pytest.param([1, 0], {PUMP_A: "motor_a", PUMP_B: "motor_b"}, id="running and stopped pump"),
        pytest.param([0.5, 0.5], {PUMP_A: "motor_a", PUMP_B: "motor_b"}, id="two pumps sharing the flow"),
    ],
)
def test_motor_delivers_the_shaft_power_of_its_pumps(yaml_model_factory, rate_fractions, motor_by_pump):
    model = _model(yaml_model_factory, rate_fractions, motor_by_pump)
    pump_ids = {pump.name: pump.get_id() for pump in model.get_pumps()}
    shaft_power_mw = _shaft_power_mw_by_pump(model)
    expected: dict[str, float] = defaultdict(float)
    for pump, motor in motor_by_pump.items():
        expected[motor] += shaft_power_mw[pump_ids[pump]] / MOTOR_EFFICIENCY

    assert _electrical_power_mw_by_motor(model, shaft_power_mw) == pytest.approx(expected)
