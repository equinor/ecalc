from pathlib import Path

import pytest

from libecalc.ecalc_model.process.pump.pump_simulation_evaluation import evaluate_pump_simulation
from libecalc.fixtures import YamlCase
from libecalc.fixtures.case_utils import YamlCaseLoader
from libecalc.fixtures.cases.nextgen.minimal_pump_model import MODEL_FILE_NAME, export_minimal_pump_model


@pytest.fixture
def minimal_pump_yaml(tmp_path: Path) -> YamlCase:
    exported = export_minimal_pump_model(tmp_path)
    return YamlCaseLoader.load(
        case_path=tmp_path,
        main_file=MODEL_FILE_NAME,
        resource_names=[path.name for path in exported if path.name != MODEL_FILE_NAME],
    )


@pytest.fixture
def minimal_pump_model(minimal_pump_yaml: YamlCase):
    model = minimal_pump_yaml.get_yaml_model(nextgen=True)
    model.validate_for_run()
    return model


def test_minimal_pump_example_is_valid(minimal_pump_yaml: YamlCase):
    model = minimal_pump_yaml.get_yaml_model(nextgen=True)

    assert model.validate_nextgen() is model


def test_minimal_pump_example_fails_only_when_the_rate_is_above_the_chart(minimal_pump_model):
    pump_pipelines, [pump_simulation] = minimal_pump_model.get_pump_simulations()

    result = evaluate_pump_simulation(pump_simulation, pump_pipelines)

    assert [period_result.is_valid for period_result in result.period_results] == [True, True, True, False, True]
