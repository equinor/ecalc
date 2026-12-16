import argparse
from pathlib import Path

from libecalc.fixtures.cases.nextgen import minimal_pump_model, reference_model

DEFAULT_DOCS_DIRECTORY = Path(__file__).parent.parent / "docs" / "docs" / "about" / "nextgen" / "examples"
DEFAULT_ARCHIVE_DIRECTORY = Path(__file__).parent.parent / "docs" / "static" / "examples" / "nextgen"


def main(
    docs_directory: Path = DEFAULT_DOCS_DIRECTORY,
    archive_directory: Path = DEFAULT_ARCHIVE_DIRECTORY,
) -> None:
    model = reference_model.build_reference_model()
    files = reference_model.example_files(model)
    minimal_pump = minimal_pump_model.build_minimal_pump_model()
    minimal_pump_files = minimal_pump_model.example_files(minimal_pump)
    generated_paths = [
        reference_model.export_example_archive(archive_directory, files),
        reference_model.export_example_page(docs_directory, model, files),
        minimal_pump_model.export_example_archive(archive_directory, minimal_pump_files),
        minimal_pump_model.export_example_page(docs_directory, minimal_pump, minimal_pump_files),
        reference_model.export_walkthrough_page(docs_directory),
        *reference_model.export_walkthrough_archives(archive_directory),
    ]
    for path in generated_paths:
        print(f"Generated: {path}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(
        description="Generate the nextgen example documentation pages and archives for the latest YAML version."
    )
    parser.add_argument("--docs-directory", type=Path, default=DEFAULT_DOCS_DIRECTORY)
    parser.add_argument("--archive-directory", type=Path, default=DEFAULT_ARCHIVE_DIRECTORY)
    arguments = parser.parse_args()
    main(arguments.docs_directory, arguments.archive_directory)
