from datetime import date
from pathlib import Path

from libecalc.fixtures.cases.nextgen.reference_model.export import _build_archive, render_model_yaml
from libecalc.presentation.yaml.yaml_types.components.yaml_asset import YamlNextgenAsset

from .model import RESOURCE_DIRECTORY, build_failing_pump_model

MODEL_FILE_NAME = "model.yaml"
ARCHIVE_FILE_NAME = "failing_pump_model.zip"
RESOURCE_SUFFIX = ".csv"


def example_files(model: YamlNextgenAsset | None = None) -> dict[str, str]:
    model = model if model is not None else build_failing_pump_model()
    return {
        MODEL_FILE_NAME: render_model_yaml(model).replace("nextgen.reference_model", "nextgen.failing_pump_model"),
        **{path.name: path.read_text() for path in sorted(RESOURCE_DIRECTORY.glob(f"*{RESOURCE_SUFFIX}"))},
    }


def export_failing_pump_model(output_directory: Path) -> list[Path]:
    output_directory.mkdir(parents=True, exist_ok=True)
    paths = []
    for name, content in example_files().items():
        path = output_directory / name
        path.write_text(content)
        paths.append(path)
    return paths


def export_example_archive(archive_directory: Path, files: dict[str, str] | None = None) -> Path:
    archive_directory.mkdir(parents=True, exist_ok=True)
    archive_path = archive_directory / ARCHIVE_FILE_NAME
    archive_path.write_bytes(_build_archive(files or example_files(), date.today().isoformat()))
    return archive_path
