import pytest

from libecalc.common.errors.exceptions import ProgrammingError
from libecalc.process.process_units.mixer import Mixer
from libecalc.process.process_units.pressure_dropper import PressureDropper
from libecalc.process.process_units.process_unit_configuration import apply_configurations
from libecalc.process.process_units.splitter import Splitter
from libecalc.process.process_units.temperature_setter import TemperatureSetter


def test_sets_each_configuration_on_its_process_unit(fluid_service, stream_factory):
    temperature_setter = TemperatureSetter(fluid_service=fluid_service)
    pressure_dropper = PressureDropper(fluid_service=fluid_service)
    splitter = Splitter(fluid_service=fluid_service)
    mixer = Mixer(fluid_service=fluid_service)
    sidestream = stream_factory(standard_rate_m3_per_day=100_000.0)

    apply_configurations(
        process_units=[temperature_setter, pressure_dropper, splitter, mixer],
        configurations={
            temperature_setter.get_id(): 303.15,
            pressure_dropper.get_id(): 2.0,
            splitter.get_id(): 50_000.0,
            mixer.get_id(): sidestream,
        },
    )

    assert temperature_setter.required_temperature_kelvin == 303.15
    assert pressure_dropper.pressure_drop == 2.0
    assert splitter.get_rate() == 50_000.0
    mixed_stream = mixer.propagate_stream(stream_factory(standard_rate_m3_per_day=500_000.0))
    assert mixed_stream.standard_rate_sm3_per_day == pytest.approx(600_000.0, rel=1e-3)


def test_raises_when_configured_unit_is_not_among_process_units(fluid_service):
    splitter = Splitter(fluid_service=fluid_service)
    unknown_splitter = Splitter(fluid_service=fluid_service)

    with pytest.raises(ProgrammingError, match="not one of the process units"):
        apply_configurations(
            process_units=[splitter],
            configurations={unknown_splitter.get_id(): 1.0},
        )


def test_raises_when_configuration_does_not_match_unit_type(fluid_service):
    mixer = Mixer(fluid_service=fluid_service)

    with pytest.raises(ProgrammingError, match="float cannot be applied to Mixer"):
        apply_configurations(
            process_units=[mixer],
            configurations={mixer.get_id(): 1.0},
        )
