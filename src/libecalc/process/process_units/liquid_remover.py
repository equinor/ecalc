from typing import Final

from libecalc.process.fluid_stream.constants import ThermodynamicConstants
from libecalc.process.fluid_stream.exceptions import FluidFlashCalculationError
from libecalc.process.fluid_stream.fluid_service import FluidService
from libecalc.process.fluid_stream.fluid_stream import FluidStream
from libecalc.process.process_pipeline.process_error import ProcessUnitThermodynamicCalculationError
from libecalc.process.process_pipeline.process_unit import ProcessUnit, ProcessUnitId


class LiquidRemover(ProcessUnit):
    def __init__(self, fluid_service: FluidService, process_unit_id: ProcessUnitId | None = None):
        self._id: Final[ProcessUnitId] = process_unit_id or ProcessUnit._create_id()
        self._fluid_service = fluid_service

    def get_id(self) -> ProcessUnitId:
        return self._id

    def propagate_stream(self, inlet_stream: FluidStream) -> FluidStream:
        """
        Removes liquid from the fluid stream. The new stream's mass rate is scaled
        down by the gas mass fraction so the dropped-out liquid isn't re-injected
        into the gas phase.

        The removed liquid (mass = inlet.mass_rate * (1 - gas_mass_fraction),
        composition = inlet - new_fluid) is currently discarded. It could later
        be exposed as a separate outlet stream — e.g. routed to an oil pump,
        accounted for in emissions, or reported back to the user.

        Args:
            inlet_stream: The fluid stream to be scrubbed.

        Returns:
            FluidStream: A new FluidStream with liquid removed.
        """
        inlet_molar_mass = inlet_stream.fluid.molar_mass
        assert inlet_molar_mass > 0.0, (
            f"Degenerate stream with non-positive molar mass ({inlet_molar_mass}) reached LiquidRemover — "
            "this should have been caught at stream construction."
        )
        try:
            gas_phase = self._fluid_service.remove_liquid(inlet_stream.fluid)
        except FluidFlashCalculationError as e:
            raise ProcessUnitThermodynamicCalculationError(
                process_unit_id=self._id, operation="liquid removal", reason=str(e)
            ) from e
        if gas_phase.molar_fraction >= ThermodynamicConstants.PURE_VAPOR_THRESHOLD:
            return inlet_stream

        new_fluid = gas_phase.fluid
        gas_mass_fraction = gas_phase.molar_fraction * new_fluid.molar_mass / inlet_molar_mass
        new_mass_rate = inlet_stream.mass_rate_kg_per_h * gas_mass_fraction
        return inlet_stream.with_new_fluid(new_fluid).with_mass_rate(new_mass_rate)
