from typing import Final

from libecalc.common.ddd import value_object
from libecalc.common.units import UnitConstants
from libecalc.process.chart.chart import ChartData
from libecalc.process.chart.compressor import CompressorChart
from libecalc.process.fluid_stream.constants import ThermodynamicConstants
from libecalc.process.fluid_stream.exceptions import FluidFlashCalculationError
from libecalc.process.fluid_stream.fluid_service import FluidService
from libecalc.process.fluid_stream.fluid_stream import FluidStream
from libecalc.process.process_pipeline.process_error import (
    CompressorStonewallError,
    CompressorSurgeError,
    LiquidAtInletError,
    ProcessUnitThermodynamicCalculationError,
)
from libecalc.process.process_pipeline.process_unit import ProcessUnit, ProcessUnitId
from libecalc.process.process_solver.boundary import Boundary
from libecalc.process.thermodynamics.exceptions import CompressorOutletCalculationError
from libecalc.process.thermodynamics.polytropic_outlet_stream import calculate_outlet_pressure_and_stream
from libecalc.process.tolerances import RECIRCULATION_BOUNDARY_TOLERANCE


@value_object
class OperationalPoint:
    actual_rate_am3_h: float
    polytropic_efficiency: float
    polytropic_head_joule_per_kg: float


class Compressor(ProcessUnit):
    def __init__(
        self,
        compressor_chart: ChartData,
        fluid_service: FluidService,
        process_unit_id: ProcessUnitId | None = None,
    ):
        self._id: Final[ProcessUnitId] = process_unit_id or ProcessUnit._create_id()
        self._compressor_chart = CompressorChart(compressor_chart)
        self._fluid_service = fluid_service
        self._speed: float | None = None

    def get_id(self) -> ProcessUnitId:
        return self._id

    def propagate_stream(self, inlet_stream: FluidStream) -> FluidStream:
        if inlet_stream.vapor_fraction_molar < ThermodynamicConstants.PURE_VAPOR_THRESHOLD:
            raise LiquidAtInletError(
                process_unit_id=self._id,
                vapor_fraction=inlet_stream.vapor_fraction_molar,
            )
        actual_rate = inlet_stream.volumetric_rate_m3_per_hour
        if actual_rate < self.minimum_flow_rate:
            raise CompressorSurgeError(
                actual_rate=actual_rate,
                boundary_rate=self.minimum_flow_rate,
                process_unit_id=self._id,
            )
        if actual_rate > self.maximum_flow_rate:
            raise CompressorStonewallError(
                actual_rate=actual_rate,
                boundary_rate=self.maximum_flow_rate,
                process_unit_id=self._id,
            )

        operational_point: OperationalPoint = self.get_operational_point(inlet_stream=inlet_stream)

        try:
            return calculate_outlet_pressure_and_stream(
                polytropic_efficiency=operational_point.polytropic_efficiency,
                polytropic_head_joule_per_kg=operational_point.polytropic_head_joule_per_kg,
                inlet_stream=inlet_stream,
                fluid_service=self._fluid_service,
            )
        except (FluidFlashCalculationError, CompressorOutletCalculationError) as e:
            raise ProcessUnitThermodynamicCalculationError(
                process_unit_id=self._id, operation="compressor outlet calculation", reason=str(e)
            ) from e

    def get_gas_power_mw(self, inlet_stream: FluidStream) -> float:
        """
        Power delivered to the gas [MW], i.e. mass rate * polytropic enthalpy change.
        Does not include mechanical losses (bearings, seals, gearbox) or driver efficiency.

        enthalpy_change [J/kg] = polytropic_head [J/kg] / polytropic_efficiency
        power [MW] = mass_rate [kg/h] * enthalpy_change / 3600 [s/h] * 1e-6 [MW/W]
        """
        operational_point = self.get_operational_point(inlet_stream=inlet_stream)
        enthalpy_change_joule_per_kg = (
            operational_point.polytropic_head_joule_per_kg / operational_point.polytropic_efficiency
        )
        return (
            enthalpy_change_joule_per_kg
            * inlet_stream.mass_rate_kg_per_h
            / UnitConstants.SECONDS_PER_HOUR
            * UnitConstants.WATT_TO_MEGAWATT
        )

    def get_operational_point(self, inlet_stream: FluidStream) -> OperationalPoint:
        """
        The compressor chart is set, and the shaft speed has been configured and is fixed on the compressor.
        We will then quickly calculate/look up in the chart to get polytropic efficiency and polytropic head,
        for the given inlet stream and speed.

        TODO: Might want to move this to CompressorChart, to avoid dependency to internal speed and chart,
        but can invoke it and test it statelessy :)

        Unless, we do not want to move stuff there because its legacy code ...?
        """
        actual_rate_am3_h = inlet_stream.volumetric_rate_m3_per_hour
        chart_curve_at_given_speed = self.compressor_chart.get_curve_by_speed(speed=self.speed)
        if chart_curve_at_given_speed is not None:
            polytropic_head = float(chart_curve_at_given_speed.head_as_function_of_rate(actual_rate_am3_h))
            polytropic_efficiency = float(chart_curve_at_given_speed.efficiency_as_function_of_rate(actual_rate_am3_h))
        else:
            (
                polytropic_head,
                polytropic_efficiency,
            ) = self.compressor_chart.calculate_head_and_efficiency_for_internal_point_between_given_speeds(
                speed=self.speed,
                rate=actual_rate_am3_h,
            )
        return OperationalPoint(
            actual_rate_am3_h=actual_rate_am3_h,
            polytropic_efficiency=polytropic_efficiency,
            polytropic_head_joule_per_kg=polytropic_head,
        )

    @property
    def compressor_chart(self) -> CompressorChart:
        return self._compressor_chart

    @property
    def speed(self) -> float:
        if self._speed is None:
            raise ValueError("Speed not set. Compressor must be registered on a Shaft.")
        return self._speed

    @property
    def minimum_flow_rate(self) -> float:
        """Minimum flow rate in m3/h, as a function of speed if speed is set, otherwise the minimum flow rate at minimum speed."""
        return self.compressor_chart.minimum_rate_as_function_of_speed(self.speed)

    @property
    def maximum_flow_rate(self) -> float:
        """Maximum flow rate in m3/h, as a function of speed if speed is set, otherwise the maximum flow rate at maximum speed."""
        return self.compressor_chart.maximum_rate_as_function_of_speed(self.speed)

    def set_speed(self, speed: float) -> None:
        """Set the rotational speed used for chart lookup."""
        self._speed = speed

    def reset_speed(self) -> None:
        self._speed = None

    def get_minimum_standard_rate(self, inlet_stream: FluidStream) -> float:
        """Minimum standard volumetric rate [sm³/day] at current speed.

        The inlet_stream should already be the stream entering the compressor
        (i.e., after any upstream conditioning units such as TemperatureSetter
        and LiquidRemover have processed it).

        Note: since there is conversion between actual and standard rate, and numerical accuracy issues may later provide
        a RateTooHigh or RateTooLow error when it should not be there, we give the minimum rate a slight nudge upwards
        to make sure we stay inside capacity when we are supposed to stay inside capacity
        """
        density = inlet_stream.density
        min_actual_rate = self.compressor_chart.minimum_rate_as_function_of_speed(self.speed)
        min_mass_rate_kg_per_h = min_actual_rate * density
        return (
            self._fluid_service.mass_rate_to_standard_rate(
                fluid_model=inlet_stream.fluid_model,
                mass_rate_kg_per_h=min_mass_rate_kg_per_h,
            )
            + RECIRCULATION_BOUNDARY_TOLERANCE
        )

    def get_maximum_standard_rate(self, inlet_stream: FluidStream) -> float:
        """Maximum standard volumetric rate [sm³/day] at current speed.

        Note: since there is conversion between actual and standard rate, and numerical accuracy issues may later provide
        a RateTooHigh or RateTooLow error when it should not be there, we give the maximum rate a slight nudge downwards
        to make sure we stay inside capacity when we are supposed to stay inside capacity
        """
        density = inlet_stream.density
        max_actual_rate = self.compressor_chart.maximum_rate_as_function_of_speed(self.speed)
        max_mass_rate_kg_per_h = max_actual_rate * density
        return (
            self._fluid_service.mass_rate_to_standard_rate(
                fluid_model=inlet_stream.fluid_model,
                mass_rate_kg_per_h=max_mass_rate_kg_per_h,
            )
            - RECIRCULATION_BOUNDARY_TOLERANCE
        )

    def get_recirculation_range(self, inlet_stream: FluidStream) -> Boundary:
        """How much recirculation (sm³/day) can be added while keeping the compressor within capacity.

        Returns:
            Boundary where:
                min = additional rate needed to reach the minimum operating point (surge limit)
                max = additional rate available before the maximum operating point is exceeded
        """
        min_rate = self.get_minimum_standard_rate(inlet_stream)
        max_rate = self.get_maximum_standard_rate(inlet_stream)
        return Boundary(
            min=max(0.0, min_rate - inlet_stream.standard_rate_sm3_per_day),
            max=max(0.0, max_rate - inlet_stream.standard_rate_sm3_per_day),
        )
