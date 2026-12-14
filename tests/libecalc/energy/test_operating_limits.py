from libecalc.energy.energy_types import ElectricalPower
from libecalc.energy.operating_limits import OperatingLimits


def test_limits_ignore_rounding_noise():
    limit = ElectricalPower(1.1 * 0.9)  # 0.9900000000000001

    assert not OperatingLimits.from_energy(minimum_load=limit).failures_for(ElectricalPower(0.99))
    assert OperatingLimits.from_energy(minimum_load=limit).failures_for(ElectricalPower(0.98))
    assert not OperatingLimits.from_energy(minimum_load=limit).failures_for(ElectricalPower(1e-16))
    assert not OperatingLimits.from_energy(capacity=ElectricalPower(0.99)).failures_for(limit)
    assert not OperatingLimits.from_energy(capacity=ElectricalPower(0)).failures_for(ElectricalPower(1e-16))
    assert OperatingLimits.from_energy(capacity=ElectricalPower(0)).failures_for(ElectricalPower(1e-3))
