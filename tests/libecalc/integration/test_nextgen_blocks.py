import pytest

from libecalc.fixtures.cases.nextgen.reference_model.blocks import compose
from libecalc.fixtures.cases.nextgen.reference_model.compressor_trains import compressor_train
from libecalc.fixtures.cases.nextgen.reference_model.electrical_power_supply import MAIN_BUS, electrical_power_supply
from libecalc.fixtures.cases.nextgen.reference_model.equipment import electrical_motor
from libecalc.fixtures.cases.nextgen.reference_model.sources import fuel_gas_source


def test_compose_fails_on_a_name_defined_twice():
    supply = electrical_power_supply("fuel", "diesel")

    with pytest.raises(ValueError, match="offshore_wind"):
        compose([supply, supply])


def test_compose_fails_on_a_source_and_a_unit_with_the_same_name():
    with pytest.raises(ValueError, match="fuel"):
        compose([fuel_gas_source("fuel"), electrical_motor("fuel", MAIN_BUS)])


def test_compose_fails_on_two_drive_trains_on_one_shaft():
    trains = [
        compressor_train(name, driver=f"{name}_driver", shaft="shaft", compressor_models=["model"])
        for name in ("train_a", "train_b")
    ]

    with pytest.raises(ValueError, match="shaft"):
        compose(trains)
