from libecalc.testing.energy_builders import YamlTurbineCurveBuilder, YamlTurbineDefinitionBuilder

from .blocks import Contribution
from .equipment import TURBINE_PERFORMANCE_CURVE

UPGRADED_TURBINE_PERFORMANCE_CURVE = "upgraded_turbine_performance_curve"


def gas_turbine_curves(upgraded: bool = False) -> Contribution:
    """The performance curve the gas turbines use, and optionally a better curve for a turbine upgrade."""
    curves = {TURBINE_PERFORMANCE_CURVE: YamlTurbineDefinitionBuilder().with_test_data().validate()}
    if upgraded:
        curves[UPGRADED_TURBINE_PERFORMANCE_CURVE] = (
            YamlTurbineDefinitionBuilder()
            .with_curve(
                YamlTurbineCurveBuilder()
                .with_load([2.352, 4.589, 6.853])
                .with_efficiency([0.142, 0.216, 0.263])
                .validate()
            )
            .validate()
        )
    return Contribution(performance_curves=curves)
