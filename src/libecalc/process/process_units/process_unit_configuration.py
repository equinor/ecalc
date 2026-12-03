from collections.abc import Iterable, Mapping

from libecalc.common.errors.exceptions import ProgrammingError
from libecalc.process.fluid_stream.fluid_stream import FluidStream
from libecalc.process.process_pipeline.process_unit import ProcessUnit, ProcessUnitId
from libecalc.process.process_units.mixer import Mixer
from libecalc.process.process_units.pressure_dropper import PressureDropper
from libecalc.process.process_units.splitter import Splitter
from libecalc.process.process_units.temperature_setter import TemperatureSetter


def apply_configurations(
    process_units: Iterable[ProcessUnit],
    configurations: Mapping[ProcessUnitId, float | FluidStream],
) -> None:
    """
    Set one period's configuration on the process units, before the period is solved.

    The meaning of a value follows from the unit type: temperature [K] for a temperature setter,
    pressure drop [bara] for a pressure dropper, offtake rate [Sm3/day] for a splitter and sidestream for a mixer.

    Unlike values set through configuration handlers, these are not searched for or reset by the solver.
    """
    process_unit_by_id = {process_unit.get_id(): process_unit for process_unit in process_units}
    for process_unit_id, configuration in configurations.items():
        process_unit = process_unit_by_id.get(process_unit_id)
        if process_unit is None:
            raise ProgrammingError(
                f"Configuration given for '{process_unit_id}', which is not one of the process units."
            )

        match process_unit, configuration:
            case TemperatureSetter(), float():
                process_unit.set_temperature(configuration)
            case PressureDropper(), float():
                process_unit.set_pressure_drop(configuration)
            case Splitter(), float():
                process_unit.set_rate(configuration)
            case Mixer(), FluidStream():
                process_unit.set_stream(configuration)
            case _:
                raise ProgrammingError(
                    f"{type(configuration).__name__} cannot be applied to "
                    f"{type(process_unit).__name__} '{process_unit_id}'."
                )
