from collections import defaultdict
from collections.abc import Iterable
from string import Template
from typing import Annotated, Any, Self

from pydantic import (
    ConfigDict,
    Field,
    ValidationError,
    field_validator,
    model_validator,
)
from pydantic_core import InitErrorDetails, PydanticCustomError
from pydantic_core.core_schema import ValidationInfo

from libecalc.common.string.string_utils import get_duplicates
from libecalc.presentation.yaml.yaml_types import YamlBase
from libecalc.presentation.yaml.yaml_types.components.yaml_installation import YamlInstallation
from libecalc.presentation.yaml.yaml_types.energy.yaml_energy_network import (
    YamlCompressorSampled,
    YamlDriveTrain,
    YamlEnergyNetwork,
)
from libecalc.presentation.yaml.yaml_types.energy.yaml_generator_definition import YamlGeneratorDefinition
from libecalc.presentation.yaml.yaml_types.energy.yaml_turbine_definition import YamlTurbineDefinition
from libecalc.presentation.yaml.yaml_types.facility_model.yaml_facility_model import YamlFacilityModel
from libecalc.presentation.yaml.yaml_types.fuel_type.yaml_fuel_type import YamlFuelType
from libecalc.presentation.yaml.yaml_types.models import YamlConsumerModel, YamlFluidModel
from libecalc.presentation.yaml.yaml_types.process.yaml_fluid_definitions import YamlFluidDefinition
from libecalc.presentation.yaml.yaml_types.process.yaml_process_pipeline import (
    YamlProcessPipeline,
)
from libecalc.presentation.yaml.yaml_types.process.yaml_process_simulation import YamlProcessSimulation
from libecalc.presentation.yaml.yaml_types.process.yaml_process_units import YamlCompressorModelChart
from libecalc.presentation.yaml.yaml_types.pump.yaml_pump_model import YamlPumpModel
from libecalc.presentation.yaml.yaml_types.pump.yaml_pump_pipeline import YamlPumpPipeline
from libecalc.presentation.yaml.yaml_types.pump.yaml_pump_simulation import YamlPumpSimulation
from libecalc.presentation.yaml.yaml_types.streams.yaml_inlet_stream import YamlInletStream
from libecalc.presentation.yaml.yaml_types.time_series.yaml_time_series import YamlTimeSeriesCollection
from libecalc.presentation.yaml.yaml_types.yaml_compressor import CompressorReference, YamlCompressor
from libecalc.presentation.yaml.yaml_types.yaml_default_datetime import YamlDefaultDatetime
from libecalc.presentation.yaml.yaml_types.yaml_pump import PumpReference, YamlPump
from libecalc.presentation.yaml.yaml_types.yaml_shaft import ShaftReference, YamlShaft
from libecalc.presentation.yaml.yaml_types.yaml_timeline import YamlTimeline
from libecalc.presentation.yaml.yaml_types.yaml_variable import YamlVariables
from libecalc.presentation.yaml.yaml_validation_context import YamlModelValidationContextNames

YamlPerformanceCurveDefinition = Annotated[
    YamlTurbineDefinition | YamlGeneratorDefinition,
    Field(discriminator="type"),
]


class YamlDefinitions(YamlBase):
    """Definitions section of an eCalc™ yaml file, containing reusable definitions."""

    model_config = ConfigDict(
        title="Definitions",
    )

    compressor_models: dict[str, YamlCompressorModelChart] = Field(
        default_factory=dict,
        title="COMPRESSOR_MODELS",
        description="Defines compressor models that can be referenced by name from MODEL of a compressor process unit "
        "in PROCESS_PIPELINES, and from CHANGE_TO of a REBUNDLE change.",
    )

    fluids: dict[str, YamlFluidDefinition] = Field(
        default_factory=dict,
        title="FLUIDS",
        description="Defines fluids that can be referenced in inlet streams.",
    )

    performance_curves: dict[str, YamlPerformanceCurveDefinition] = Field(
        default_factory=dict,
        title="PERFORMANCE_CURVES",
        description="Defines performance curves that can be referenced from GAS_TURBINE, DIESEL_ENGINE, and "
        "GENERATOR_SET units in the ENERGY_NETWORK. TYPE: LOAD_TO_EFFICIENCY (referenced by GAS_TURBINE and "
        "DIESEL_ENGINE) interpolates fuel from a load/efficiency curve: demand below the first LOAD burns the fuel "
        "of the first LOAD, and the last efficiency is used above the last LOAD. TYPE: POWER_TO_FUEL (referenced "
        "by GENERATOR_SET) interpolates fuel directly from a power/fuel curve: below the first POWER the lowest "
        "FUEL is used, and above the last POWER the highest FUEL is used. In both cases the last point is the "
        "maximum power, which is the unit's capacity.",
    )

    pump_models: dict[str, YamlPumpModel] = Field(
        default_factory=dict,
        title="PUMP_MODELS",
        description="Defines pump models that can be referenced by name from MODEL of a pump process unit in "
        "PUMP_PIPELINES.",
    )


def _describe_duplicate(name: str, sections: list[str]) -> str:
    unique_sections = sorted(set(sections))
    if len(unique_sections) == 1:
        return f"'{name}' is defined {len(sections)} times in {unique_sections[0]}."
    return f"'{name}' is used in more than one place: {', '.join(unique_sections)}."


def validate_unique_references(model_name: str, sections: Iterable[tuple[str, Iterable[str]]]) -> None:
    """
    Raise a ValidationError if a name is used more than once across sections.

    Each section is (dotted yaml path, names), so a duplicate can be reported with a precise location.
    """
    sections_by_name: dict[str, list[str]] = defaultdict(list)
    for section, names in sections:
        for name in names:
            sections_by_name[name].append(section)

    line_errors = [
        InitErrorDetails(
            type=PydanticCustomError("duplicate_reference", "{message}", {"message": message}),
            loc=(*section.split("."), name),
            input=name,
        )
        for name, found_sections in sections_by_name.items()
        if len(found_sections) > 1
        for message in (_describe_duplicate(name, found_sections),)
        # Same-section repeats share an identical yaml path (the path is the name itself); keep one.
        for section in dict.fromkeys(found_sections)
    ]
    if line_errors:
        raise ValidationError.from_exception_data(model_name, line_errors)


class YamlAssetCommon(YamlBase):
    model_config = ConfigDict(
        title="Asset",
    )

    time_series: list[YamlTimeSeriesCollection] = Field(
        default_factory=list,
        title="TIME_SERIES",
        description="Defines the inputs for time dependent variables, or 'reservoir variables'."
        "\n\n$ECALC_DOCS_KEYWORDS_URL/TIME_SERIES",
    )
    variables: YamlVariables = Field(
        default_factory=dict,
        title="VARIABLES",
        description="Defines variables used in an energy usage model by means of expressions or constants."
        "\n\n$ECALC_DOCS_KEYWORDS_URL/VARIABLES",
    )
    start: YamlDefaultDatetime | None = Field(
        None,
        title="START",
        description="Global start date for eCalc calculations in <YYYY-MM-DD> format."
        "\n\n$ECALC_DOCS_KEYWORDS_URL/START",
    )
    end: YamlDefaultDatetime = Field(
        ...,
        title="END",
        description="Global end date for eCalc calculations in <YYYY-MM-DD> format.\n\n$ECALC_DOCS_KEYWORDS_URL/END",
    )

    @field_validator("time_series", mode="after")
    @classmethod
    def validate_unique_time_series_names(cls, collection, info: ValidationInfo):
        duplicated_names = get_duplicates(item.name for item in collection)
        if len(duplicated_names) > 0:
            raise ValueError(
                f"{cls.model_fields[info.field_name].alias if info.field_name is not None else 'Unknown field'} names must be unique."
                f" Duplicated names are: {', '.join(duplicated_names)}"
            )
        return collection


class YamlLegacyAsset(YamlAssetCommon):
    """A legacy eCalc™ yaml file"""

    facility_inputs: list[YamlFacilityModel] = Field(
        default_factory=list,
        title="FACILITY_INPUTS",
        description="Defines input files which characterize various facility elements."
        "\n\n$ECALC_DOCS_KEYWORDS_URL/FACILITY_INPUTS",
    )
    fluid_models: dict[str, YamlFluidModel] = Field(
        default_factory=dict,
        title="FLUID_MODELS",
        description="Defines fluid models that can be referenced by FLUID_MODEL in compressor models in MODELS.",
    )
    models: list[YamlConsumerModel] = Field(
        default_factory=list,
        title="MODELS",
        description="Defines input files which characterize various facility elements."
        "\n\n$ECALC_DOCS_KEYWORDS_URL/MODELS",
    )
    fuel_types: list[YamlFuelType] = Field(
        ...,
        title="FUEL_TYPES",
        description="Specifies the various fuel types and associated emissions used in the model."
        "\n\n$ECALC_DOCS_KEYWORDS_URL/FUEL_TYPES",
    )
    installations: list[YamlInstallation] = Field(
        ...,
        title="INSTALLATIONS",
        description="Description of the system of energy consumers.\n\n$ECALC_DOCS_KEYWORDS_URL/INSTALLATIONS",
    )

    @model_validator(mode="after")
    def validate_unique_references(self) -> Self:
        validate_unique_references(
            self.__class__.__name__,
            (
                ("FACILITY_INPUTS", (facility_input.name for facility_input in self.facility_inputs)),
                ("MODELS", (model.name for model in self.models)),
                ("FUEL_TYPES", (fuel_type.name for fuel_type in self.fuel_types)),
                ("FLUID_MODELS", self.fluid_models.keys()),
            ),
        )
        return self

    @model_validator(mode="after")
    def validate_unique_component_names(self, info: ValidationInfo):
        """Ensure unique component names in model."""

        context = info.context
        if not context:
            return self

        if not context.get(YamlModelValidationContextNames.model_name):
            return self

        names = [context.get(YamlModelValidationContextNames.model_name)]

        for installation in self.installations:
            names.append(installation.name)
            for fuel_consumer in installation.fuel_consumers or []:
                names.append(fuel_consumer.name)

            for generator_set in installation.generator_sets or []:
                names.append(generator_set.name)
                for electricity_consumer in generator_set.consumers:
                    names.append(electricity_consumer.name)

            for venting_emitter in installation.venting_emitters or []:
                names.append(venting_emitter.name)

        duplicated_names = get_duplicates(names)

        if len(duplicated_names) > 0:
            raise ValueError(
                "Component names must be unique. Components include the main model, installations,"
                " generator sets, electricity consumers, fuel consumers, systems and its consumers and direct emitters."
                f" Duplicated names are: {', '.join(duplicated_names)}"
            )

        return self


class YamlNextgenAsset(YamlAssetCommon):
    """A NextGen eCalc™ yaml file"""

    definitions: YamlDefinitions = Field(
        default_factory=YamlDefinitions,
        title="DEFINITIONS",
        description="Contains reusable definitions.",
    )
    inlet_streams: list[YamlInletStream] = Field(
        default_factory=list,
        title="INLET_STREAMS",
        description="Defines inlet streams, each identified by NAME, that a STREAM_DISTRIBUTION can refer to by name.",
    )
    shafts: list[YamlShaft] = Field(
        default_factory=list,
        title="SHAFTS",
        description="Defines named shafts representing mechanical connections between drivers and driven equipment. "
        "A shaft holds compressors or one pump.",
    )
    compressors: list[YamlCompressor] = Field(
        default_factory=list,
        title="COMPRESSORS",
        description="Defines the physical compressors in the model. Compressor process units in PROCESS_PIPELINES and "
        "COMPRESSOR_SAMPLED units in ENERGY_NETWORK refer to a compressor by name with COMPRESSOR.",
    )
    process_pipelines: list[YamlProcessPipeline] = Field(
        default_factory=list,
        title="PROCESS_PIPELINES",
        description="Defines process pipelines, each identified by NAME, to use in process simulations.",
    )
    process_simulations: list[YamlProcessSimulation] = Field(
        default_factory=list,
        title="PROCESS_SIMULATIONS",
        description="Defines one or more process simulations to be run.",
    )
    energy_network: YamlEnergyNetwork | None = Field(
        None,
        title="ENERGY_NETWORK",
        description="Defines the energy network configuration.",
    )
    timeline: YamlTimeline | None = Field(
        None,
        title="TIMELINE",
        description="Defines dated events and operating phases in the model. Event dates are added to the time "
        "steps of process simulations and the energy network. Replaces ECALC_EVENTS and PROCESS_EVENTS",
    )
    pumps: list[YamlPump] = Field(
        default_factory=list,
        title="PUMPS",
        description="Defines the physical pumps in the model. Pump process units in PUMP_PIPELINES and shafts in "
        "SHAFTS refer to a pump by name with PUMP and PUMPS.",
    )
    pump_pipelines: list[YamlPumpPipeline] = Field(
        default_factory=list,
        title="PUMP_PIPELINES",
        description="Defines pump pipelines to use in pump simulations.",
    )
    pump_simulations: list[YamlPumpSimulation] = Field(
        default_factory=list,
        title="PUMP_SIMULATIONS",
        description="Defines one or more pump simulations to be run. A pump simulation distributes a liquid inlet "
        "rate over its target pump pipelines.",
    )

    @model_validator(mode="after")
    def validate_unique_references(self) -> Self:
        validate_unique_references(
            self.__class__.__name__,
            (
                ("PROCESS_PIPELINES", (pipeline.name for pipeline in self.process_pipelines)),
                ("DEFINITIONS.COMPRESSOR_MODELS", self.definitions.compressor_models.keys()),
                ("DEFINITIONS.FLUIDS", self.definitions.fluids.keys()),
                ("DEFINITIONS.PERFORMANCE_CURVES", self.definitions.performance_curves.keys()),
                ("PROCESS_SIMULATIONS", (simulation.name for simulation in self.process_simulations)),
                ("DEFINITIONS.PUMP_MODELS", self.definitions.pump_models.keys()),
                ("PUMP_PIPELINES", (pump_pipeline.name for pump_pipeline in self.pump_pipelines)),
                ("PUMP_SIMULATIONS", (pump_simulation.name for pump_simulation in self.pump_simulations)),
                ("INLET_STREAMS", (inlet_stream.name for inlet_stream in self.inlet_streams)),
                ("TIMELINE.EVENTS", self.timeline.events.keys() if self.timeline is not None else ()),
                ("TIMELINE.PHASES", self.timeline.phases.keys() if self.timeline is not None else ()),
            ),
        )
        return self

    @model_validator(mode="after")
    def validate_pipeline_targeted_by_single_simulation(self):
        """A process pipeline can currently only be solved by a single process simulation."""
        conflicts = _simulations_by_shared_target(self.process_simulations)
        if conflicts:
            raise ValueError(
                "A process pipeline can currently only be targeted by one process simulation. "
                f"Conflicts found: {_describe_shared_targets(conflicts)}."
            )
        return self

    @model_validator(mode="after")
    def validate_pump_pipeline_targeted_by_single_simulation(self):
        """Each pump simulation gives its pumps a shaft power, so a pump pipeline is solved by one of them."""
        conflicts = _simulations_by_shared_target(self.pump_simulations)
        if conflicts:
            raise ValueError(
                "A pump pipeline can only be targeted by one pump simulation. "
                f"Conflicts found: {_describe_shared_targets(conflicts)}."
            )
        return self

    @field_validator("shafts", mode="after")
    @classmethod
    def validate_unique_shaft_names(cls, shafts: list[YamlShaft], info: ValidationInfo) -> list[YamlShaft]:
        duplicated_names = get_duplicates(shaft.name for shaft in shafts)
        if duplicated_names:
            field_name = info.field_name
            alias = cls.model_fields[field_name].alias if field_name is not None else "SHAFTS"
            raise ValueError(
                f"{alias} names must be unique. Duplicated names are: {', '.join(sorted(duplicated_names))}"
            )
        return shafts

    @field_validator("compressors", mode="after")
    @classmethod
    def validate_unique_compressor_names(
        cls, compressors: list[YamlCompressor], info: ValidationInfo
    ) -> list[YamlCompressor]:
        duplicated_names = get_duplicates(compressor.name for compressor in compressors)
        if duplicated_names:
            field_name = info.field_name
            alias = cls.model_fields[field_name].alias if field_name is not None else "COMPRESSORS"
            raise ValueError(
                f"{alias} names must be unique. Duplicated names are: {', '.join(sorted(duplicated_names))}"
            )
        return compressors

    @field_validator("pumps", mode="after")
    @classmethod
    def validate_unique_pump_names(cls, pumps: list[YamlPump], info: ValidationInfo) -> list[YamlPump]:
        duplicated_names = get_duplicates(pump.name for pump in pumps)
        if duplicated_names:
            field_name = info.field_name
            alias = cls.model_fields[field_name].alias if field_name is not None else "PUMPS"
            raise ValueError(
                f"{alias} names must be unique. Duplicated names are: {', '.join(sorted(duplicated_names))}"
            )
        return pumps

    @field_validator("inlet_streams", "process_pipelines", mode="before")
    @classmethod
    def validate_named_list_is_not_mapping(cls, value: Any, info: ValidationInfo) -> Any:
        if isinstance(value, dict):
            field_name = info.field_name
            alias = cls.model_fields[field_name].alias if field_name is not None else "This section"
            raise ValueError(
                f"{alias} is a list of items identified by NAME. "
                "Give each item as a list item with NAME, not as a key in a mapping."
            )
        return value

    def _process_compressor_models(self) -> list[tuple[CompressorReference, str]]:
        """Every model of a compressor in the process domain, as (compressor, human-readable location)."""
        return [
            (compressor, f"process pipeline '{pipeline.name}'")
            for pipeline in self.process_pipelines
            for compressor in pipeline.compressors
        ]

    def _sampled_compressor_models(self) -> list[tuple[CompressorReference, str]]:
        """Every COMPRESSOR_SAMPLED unit, as (compressor, human-readable location)."""
        if self.energy_network is None:
            return []
        return [
            (unit.compressor, "a COMPRESSOR_SAMPLED unit")
            for unit in self.energy_network.units
            if isinstance(unit, YamlCompressorSampled)
        ]

    def _energy_compressor_models(self) -> list[tuple[CompressorReference, str]]:
        """
        Every model of a compressor in the energy domain, as (compressor, human-readable location).

        A DRIVE_TRAIN models each compressor on its shaft; a COMPRESSOR_SAMPLED unit models its compressor.
        """
        if self.energy_network is None:
            return []
        compressors_by_shaft = {shaft.name: shaft.compressors for shaft in self.shafts}
        drive_train_models = [
            (compressor, f"the DRIVE_TRAIN for shaft '{unit.shaft}'")
            for unit in self.energy_network.units
            if isinstance(unit, YamlDriveTrain)
            for compressor in compressors_by_shaft.get(unit.shaft, [])
        ]
        return drive_train_models + self._sampled_compressor_models()

    def _shaft_compressor_references(self) -> list[tuple[CompressorReference, str]]:
        """Every compressor listed in SHAFTS, as (compressor, human-readable location)."""
        return [(compressor, f"shaft '{shaft.name}'") for shaft in self.shafts for compressor in shaft.compressors]

    def _pipeline_pump_references(self) -> list[tuple[PumpReference, str]]:
        """Every pump placed in PUMP_PIPELINES, as (pump, human-readable location)."""
        return [
            (pump, f"pump pipeline '{pump_pipeline.name}'")
            for pump_pipeline in self.pump_pipelines
            for pump in pump_pipeline.pumps
        ]

    def _shaft_pump_references(self) -> list[tuple[PumpReference, str]]:
        """Every pump listed in SHAFTS, as (pump, human-readable location)."""
        return [(pump, f"shaft '{shaft.name}'") for shaft in self.shafts for pump in shaft.pumps]

    def _shaft_by_compressor(self) -> dict[CompressorReference, ShaftReference]:
        return {compressor: shaft.name for shaft in self.shafts for compressor in shaft.compressors}

    def _shafts_by_pipeline(self) -> dict[str, set[ShaftReference]]:
        """The shafts of the compressors in each process pipeline. A compressor on no shaft is reported elsewhere."""
        shaft_by_compressor = self._shaft_by_compressor()
        return {
            pipeline.name: {
                shaft_by_compressor[compressor]
                for compressor in pipeline.compressors
                if compressor in shaft_by_compressor
            }
            for pipeline in self.process_pipelines
        }

    @model_validator(mode="after")
    def validate_compressor_references(self):
        available_compressor_names = {compressor.name for compressor in self.compressors}
        locations_by_unknown_compressor: dict[CompressorReference, list[str]] = defaultdict(list)
        for compressor_reference, location in (
            self._process_compressor_models() + self._sampled_compressor_models() + self._shaft_compressor_references()
        ):
            if compressor_reference not in available_compressor_names:
                locations_by_unknown_compressor[compressor_reference].append(location)

        if locations_by_unknown_compressor:
            available = ", ".join(sorted(available_compressor_names)) or "none"
            violations = [
                f"Compressor '{compressor_name}' referenced in {', '.join(locations)} is not defined."
                for compressor_name, locations in locations_by_unknown_compressor.items()
            ]
            raise ValueError("\n".join([*violations, f"Available compressors in COMPRESSORS: {available}."]))
        return self

    @model_validator(mode="after")
    def validate_compressor_on_single_shaft(self):
        shafts_by_compressor: dict[CompressorReference, list[ShaftReference]] = defaultdict(list)
        for shaft in self.shafts:
            for compressor in shaft.compressors:
                shafts_by_compressor[compressor].append(shaft.name)

        violations = [
            f"Compressor '{compressor_name}' is listed more than once in SHAFTS, on shafts: {', '.join(shaft_names)}."
            for compressor_name, shaft_names in shafts_by_compressor.items()
            if len(shaft_names) > 1
        ]
        if violations:
            raise ValueError("\n".join([*violations, "A compressor can be listed on one shaft only."]))
        return self

    @model_validator(mode="after")
    def validate_compressor_modelled_once_per_domain(self):
        """The compressor id is used as process unit id and as energy unit id, so each domain can model it once."""
        violations: list[str] = []
        for domain, models in (
            ("process", self._process_compressor_models()),
            ("energy", self._energy_compressor_models()),
        ):
            locations_by_compressor: dict[CompressorReference, list[str]] = defaultdict(list)
            for compressor_reference, location in models:
                locations_by_compressor[compressor_reference].append(location)

            violations.extend(
                f"Compressor '{compressor_name}' is modelled more than once in the {domain} domain: "
                f"{', '.join(locations)}."
                for compressor_name, locations in locations_by_compressor.items()
                if len(locations) > 1
            )

        if violations:
            raise ValueError("\n".join([*violations, "Each domain can model a compressor at most once."]))
        return self

    @model_validator(mode="after")
    def validate_constraint_process_units(self):
        """A constraint splits its pipeline after a compressor, so PROCESS_UNIT names a compressor in that pipeline."""
        compressors_by_pipeline = {pipeline.name: pipeline.compressors for pipeline in self.process_pipelines}
        violations: list[str] = []
        for simulation in self.process_simulations:
            for pipeline_name, constraints in simulation.constraints.items():
                compressors = compressors_by_pipeline.get(pipeline_name)
                if compressors is None:
                    continue
                violations.extend(
                    f"CONSTRAINTS PROCESS_UNIT '{constraint.process_unit}' of process simulation '{simulation.name}' is "
                    f"not a compressor in process pipeline '{pipeline_name}'. "
                    f"Compressors in this pipeline: {', '.join(compressors) or 'none'}."
                    for constraint in constraints
                    if constraint.process_unit is not None and constraint.process_unit not in compressors
                )
        if violations:
            raise ValueError("\n".join(violations))
        return self

    @model_validator(mode="after")
    def validate_process_compressors_on_shaft(self):
        """The process simulation finds a compressor's speed through its shaft."""
        shaft_by_compressor = self._shaft_by_compressor()
        violations = [
            f"Compressor '{compressor_name}' in {location} is not on a shaft."
            for compressor_name, location in self._process_compressor_models()
            if compressor_name not in shaft_by_compressor
        ]
        if violations:
            raise ValueError(
                "\n".join(
                    [
                        *violations,
                        "Add each compressor placed in a process pipeline to COMPRESSORS of a shaft in SHAFTS.",
                    ]
                )
            )
        return self

    @model_validator(mode="after")
    def validate_pipeline_on_single_shaft(self):
        violations = [
            f"Process pipeline '{pipeline_name}' has compressors on multiple shafts: {', '.join(sorted(shaft_names))}."
            for pipeline_name, shaft_names in self._shafts_by_pipeline().items()
            if len(shaft_names) > 1
        ]
        if violations:
            raise ValueError("\n".join([*violations, "Multiple shafts in one process pipeline are not supported yet."]))
        return self

    @model_validator(mode="after")
    def validate_shaft_used_by_single_pipeline(self):
        pipelines_by_shaft: dict[ShaftReference, set[str]] = defaultdict(set)
        for pipeline_name, shaft_names in self._shafts_by_pipeline().items():
            for shaft_name in shaft_names:
                pipelines_by_shaft[shaft_name].add(pipeline_name)

        violations = [
            f"Shaft '{shaft_name}' has compressors in multiple process pipelines: {', '.join(sorted(pipeline_names))}."
            for shaft_name, pipeline_names in pipelines_by_shaft.items()
            if len(pipeline_names) > 1
        ]
        if violations:
            raise ValueError("\n".join([*violations, "A shaft can only be used in one process pipeline."]))
        return self

    @model_validator(mode="after")
    def validate_pump_references(self):
        available_pump_names = {pump.name for pump in self.pumps}
        locations_by_unknown_pump: dict[PumpReference, list[str]] = defaultdict(list)
        for pump_reference, location in self._pipeline_pump_references() + self._shaft_pump_references():
            if pump_reference not in available_pump_names:
                locations_by_unknown_pump[pump_reference].append(location)

        if locations_by_unknown_pump:
            available = ", ".join(sorted(available_pump_names)) or "none"
            violations = [
                f"Pump '{pump_name}' referenced in {', '.join(locations)} is not defined."
                for pump_name, locations in locations_by_unknown_pump.items()
            ]
            raise ValueError("\n".join([*violations, f"Available pumps in PUMPS: {available}."]))
        return self

    @model_validator(mode="after")
    def validate_pump_on_single_shaft(self):
        shafts_by_pump: dict[PumpReference, list[ShaftReference]] = defaultdict(list)
        for shaft in self.shafts:
            for pump in shaft.pumps:
                shafts_by_pump[pump].append(shaft.name)

        violations = [
            f"Pump '{pump_name}' is listed more than once in SHAFTS, on shafts: {', '.join(shaft_names)}."
            for pump_name, shaft_names in shafts_by_pump.items()
            if len(shaft_names) > 1
        ]
        if violations:
            raise ValueError("\n".join([*violations, "A pump can be listed on one shaft only."]))
        return self

    @model_validator(mode="after")
    def validate_pump_placed_once(self):
        """The pump simulation gives a pump one shaft power, so a pump is placed in one place."""
        locations_by_pump: dict[PumpReference, list[str]] = defaultdict(list)
        for pump_reference, location in self._pipeline_pump_references():
            locations_by_pump[pump_reference].append(location)

        violations = [
            f"Pump '{pump_name}' is placed more than once in PUMP_PIPELINES: {', '.join(locations)}."
            for pump_name, locations in locations_by_pump.items()
            if len(locations) > 1
        ]
        if violations:
            raise ValueError("\n".join([*violations, "A pump can be placed once."]))
        return self

    @model_validator(mode="after")
    def validate_pump_alone_on_shaft(self):
        """Each pump sets its own speed, and nothing solves a speed shared with other equipment on its shaft."""
        violations: list[str] = []
        for shaft in self.shafts:
            if len(shaft.pumps) > 1:
                violations.append(f"Shaft '{shaft.name}' has more than one pump: {', '.join(shaft.pumps)}.")
            if shaft.pumps and shaft.compressors:
                violations.append(f"Shaft '{shaft.name}' has both compressors and pumps.")
        if violations:
            raise ValueError("\n".join([*violations, "A shaft with a pump holds that pump only."]))
        return self

    @model_validator(mode="after")
    def validate_pipeline_pumps_on_shaft(self):
        """A drive train reaches a pump through its shaft."""
        pumps_on_shafts = {pump for pump, _ in self._shaft_pump_references()}
        violations = [
            f"Pump '{pump_name}' in {location} is not on a shaft."
            for pump_name, location in self._pipeline_pump_references()
            if pump_name not in pumps_on_shafts
        ]
        if violations:
            raise ValueError(
                "\n".join([*violations, "Add each pump placed in a pump pipeline to PUMPS of a shaft in SHAFTS."])
            )
        return self

    @model_validator(mode="after")
    def validate_drive_train_shaft_references(self):
        if self.energy_network is None:
            return self

        available_shaft_names = {shaft.name for shaft in self.shafts}
        for unit in self.energy_network.units:
            if isinstance(unit, YamlDriveTrain):
                if unit.shaft not in available_shaft_names:
                    available = ", ".join(sorted(available_shaft_names)) or "none"
                    raise ValueError(
                        f"A drive train references unknown shaft '{unit.shaft}'. "
                        f"Available shafts in SHAFTS: {available}."
                    )
        return self

    @model_validator(mode="after")
    def validate_drive_train_mechanical_efficiency_compressors(self):
        if self.energy_network is None:
            return self

        compressors_by_shaft = {shaft.name: shaft.compressors for shaft in self.shafts}
        violations = [
            f"The drive train for shaft '{unit.shaft}' gives a mechanical efficiency for compressor "
            f"'{entry.compressor}', which is not on that shaft. "
            f"Compressors on this shaft: {', '.join(compressors_by_shaft[unit.shaft]) or 'none'}."
            for unit in self.energy_network.units
            if isinstance(unit, YamlDriveTrain) and unit.shaft in compressors_by_shaft
            for entry in unit.mechanical_efficiencies
            if entry.compressor not in compressors_by_shaft[unit.shaft]
        ]
        if violations:
            raise ValueError(
                "\n".join(
                    [*violations, "MECHANICAL_EFFICIENCIES can only list compressors on the drive train's shaft."]
                )
            )
        return self

    @model_validator(mode="after")
    def validate_shaft_used_by_single_drive_train(self):
        if self.energy_network is None:
            return self

        drive_train_count_by_shaft: dict[ShaftReference, int] = defaultdict(int)
        for unit in self.energy_network.units:
            if isinstance(unit, YamlDriveTrain):
                drive_train_count_by_shaft[unit.shaft] += 1

        for shaft_name, drive_train_count in drive_train_count_by_shaft.items():
            if drive_train_count > 1:
                raise ValueError(
                    f"Shaft '{shaft_name}' is referenced by {drive_train_count} drive trains. "
                    f"A shaft can only be used in one drive train."
                )
        return self

    @model_validator(mode="after")
    def validate_one_shaft_per_driver(self):
        if self.energy_network is None:
            return self

        shafts_by_driver: dict[str, list[ShaftReference]] = defaultdict(list)
        for unit in self.energy_network.units:
            if isinstance(unit, YamlDriveTrain):
                shafts_by_driver[unit.input].append(unit.shaft)

        for driver, shafts in shafts_by_driver.items():
            if len(shafts) > 1:
                raise ValueError(
                    f"'{driver}' drives several shafts: {', '.join(shafts)}. A driver can only drive one shaft."
                )
        return self

    @model_validator(mode="after")
    def validate_driven_shafts(self):
        """
        A DRIVE_TRAIN's demand is the shaft power of the compressors or the pump on its shaft, taken from their
        simulation. A driven shaft with neither, or with a compressor or pump no simulation solves, would silently lose
        demand.
        """
        if self.energy_network is None:
            return self

        shaft_by_name = {shaft.name: shaft for shaft in self.shafts}
        targeted_pipelines = {target for simulation in self.process_simulations for target in simulation.targets}
        pipeline_by_compressor = {
            compressor: pipeline.name for pipeline in self.process_pipelines for compressor in pipeline.compressors
        }
        targeted_pump_pipelines = {target for simulation in self.pump_simulations for target in simulation.targets}
        pump_pipeline_by_pump = {
            pump: pump_pipeline.name for pump_pipeline in self.pump_pipelines for pump in pump_pipeline.pumps
        }

        violations: list[str] = []
        for unit in self.energy_network.units:
            if not isinstance(unit, YamlDriveTrain):
                continue
            shaft = shaft_by_name[unit.shaft]
            if not shaft.compressors and not shaft.pumps:
                violations.append(
                    f"A drive train drives shaft '{unit.shaft}', which has no compressors or pumps. "
                    f"List the compressors or the pump on the shaft in COMPRESSORS or PUMPS of the shaft in SHAFTS."
                )
            for compressor_name in shaft.compressors:
                pipeline_name = pipeline_by_compressor.get(compressor_name)
                if pipeline_name in targeted_pipelines:
                    continue
                placement = (
                    "is not placed in any process pipeline"
                    if pipeline_name is None
                    else f"is placed in process pipeline '{pipeline_name}', which no process simulation targets"
                )
                violations.append(
                    f"Compressor '{compressor_name}' on shaft '{unit.shaft}', driven by a drive train, {placement}."
                )
            for pump_name in shaft.pumps:
                pump_pipeline_name = pump_pipeline_by_pump.get(pump_name)
                if pump_pipeline_name in targeted_pump_pipelines:
                    continue
                placement = (
                    "is not placed in any pump pipeline"
                    if pump_pipeline_name is None
                    else f"is placed in pump pipeline '{pump_pipeline_name}', which no pump simulation targets"
                )
                violations.append(f"Pump '{pump_name}' on shaft '{unit.shaft}', driven by a drive train, {placement}.")
        if violations:
            raise ValueError(
                "\n".join(
                    [
                        *violations,
                        "A drive train gets its demand from the simulation of each compressor or pump on its shaft.",
                    ]
                )
            )
        return self


def _simulations_by_shared_target(
    simulations: Iterable[YamlProcessSimulation | YamlPumpSimulation],
) -> dict[str, list[str]]:
    """The pipelines that more than one simulation targets, with the names of those simulations."""
    simulations_by_target: dict[str, list[str]] = defaultdict(list)
    for simulation in simulations:
        for target in simulation.targets:
            simulations_by_target[target].append(simulation.name)
    return {
        target: simulation_names
        for target, simulation_names in simulations_by_target.items()
        if len(simulation_names) > 1
    }


def _describe_shared_targets(simulations_by_target: dict[str, list[str]]) -> str:
    return ", ".join(
        f"'{target}' is targeted by {simulation_names}" for target, simulation_names in simulations_by_target.items()
    )


def _substitute_descriptions(node: Any, substitutions: dict[str, str]) -> Any:
    if isinstance(node, dict):
        return {
            key: Template(value).safe_substitute(substitutions)
            if key == "description" and isinstance(value, str)
            else _substitute_descriptions(value, substitutions)
            for key, value in node.items()
        }
    if isinstance(node, list):
        return [_substitute_descriptions(item, substitutions) for item in node]
    return node


class YamlAssetSchemaGenerator:
    @staticmethod
    def get_schema(nextgen: bool, docs_keywords_url: str | None = None) -> dict:
        asset_type = YamlNextgenAsset if nextgen else YamlLegacyAsset
        yaml_schema = asset_type.model_json_schema(by_alias=True)
        if docs_keywords_url is not None:
            yaml_schema = _substitute_descriptions(yaml_schema, {"ECALC_DOCS_KEYWORDS_URL": docs_keywords_url})
        return yaml_schema
