from pathlib import Path

import pytest

from libecalc.fixtures.case_utils import YamlCaseLoader
from libecalc.fixtures.cases.nextgen.reference_model import MODEL_FILE_NAME, build_reference_model, render_model_yaml
from libecalc.fixtures.cases.nextgen.reference_model.export import example_files
from libecalc.fixtures.cases.nextgen.reference_model.steps import STEP_COUNT, build_step


@pytest.mark.parametrize("step", range(1, STEP_COUNT + 1))
def test_every_step_is_a_valid_model(step: int, tmp_path: Path):
    files = example_files(build_step(step))
    for name, content in files.items():
        (tmp_path / name).write_text(content)
    case = YamlCaseLoader.load(
        case_path=tmp_path,
        main_file=MODEL_FILE_NAME,
        resource_names=[name for name in files if name != MODEL_FILE_NAME],
    )

    model = case.get_yaml_model(nextgen=True)

    assert model.validate_nextgen() is model
    model.validate_for_run()


def test_last_step_is_the_reference_model():
    assert render_model_yaml(build_step(STEP_COUNT)) == render_model_yaml(build_reference_model())
