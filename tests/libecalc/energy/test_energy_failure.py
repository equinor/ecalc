from libecalc.energy.energy_failure import capacity_failures, minimum_load_failures
from libecalc.energy.energy_types import ElectricalPower


def test_limits_ignore_rounding_noise():
    limit = ElectricalPower(1.1 * 0.9)  # 0.9900000000000001

    assert not minimum_load_failures(ElectricalPower(0.99), limit)
    assert minimum_load_failures(ElectricalPower(0.98), limit)
    assert not capacity_failures(limit, ElectricalPower(0.99))
