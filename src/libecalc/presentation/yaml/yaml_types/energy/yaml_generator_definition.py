from typing import Annotated, Literal

from pydantic import ConfigDict, Field, model_validator

from libecalc.common.errors.ecalc_validation_error import EcalcValidationException
from libecalc.energy.models.generator_set_fuel_model import validate_generator_curve
from libecalc.presentation.yaml.yaml_types import YamlBase
from libecalc.presentation.yaml.yaml_types.yaml_data_or_file import DataOrFile


class YamlGeneratorCurve(YamlBase):
    model_config = ConfigDict(title="GeneratorCurve")

    power: Annotated[
        list[float],
        Field(
            title="POWER",
            description="Electrical power [MW], strictly increasing. The first point is the minimum load and the last "
            "is the capacity. In a FILE, this is the POWER column.",
        ),
    ]
    fuel: Annotated[
        list[float],
        Field(
            title="FUEL",
            description="Fuel rate for each power. In a FILE, this is the FUEL column. Unit follows the "
            "connected source: Sm3/day for a FUEL_GAS_SOURCE, L/day for a DIESEL_SOURCE.",
        ),
    ]


class YamlGeneratorDefinition(YamlBase):
    model_config = ConfigDict(
        title="GeneratorDefinition",
        json_schema_extra={
            "examples": [
                {"TYPE": "POWER_TO_FUEL", "CURVE": {"POWER": [0, 5, 10, 15], "FUEL": [0, 25000, 48000, 70000]}},
                {"TYPE": "POWER_TO_FUEL", "CURVE": {"FILE": "generator_curve.csv"}},
            ],
        },
    )

    type: Literal["POWER_TO_FUEL"]

    curve: Annotated[
        DataOrFile[YamlGeneratorCurve],
        Field(
            title="CURVE",
            description="Power and fuel values, given directly or in a FILE with POWER and FUEL columns.",
        ),
    ]

    @model_validator(mode="after")
    def validate_inline_curve(self):
        if isinstance(self.curve, YamlGeneratorCurve):
            try:
                validate_generator_curve(self.curve.power, self.curve.fuel)
            except EcalcValidationException as e:
                raise ValueError(str(e)) from e
        return self
