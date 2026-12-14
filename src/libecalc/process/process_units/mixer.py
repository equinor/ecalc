from typing import Final

from libecalc.process.fluid_stream.exceptions import FluidFlashCalculationError
from libecalc.process.fluid_stream.fluid_service import FluidService
from libecalc.process.fluid_stream.fluid_stream import FluidStream
from libecalc.process.fluid_stream.stream_mixer import StreamMixer
from libecalc.process.process_pipeline.process_error import ProcessUnitThermodynamicCalculationError
from libecalc.process.process_pipeline.process_unit import ProcessUnit, ProcessUnitId


class Mixer(ProcessUnit):
    """Mixes one external stream into the through-stream.

    The external stream is set via `set_stream` before propagation. This models
    a sidestream injection point in an interstage manifold.
    """

    def __init__(
        self,
        fluid_service: FluidService,
        process_unit_id: ProcessUnitId | None = None,
    ):
        self._id: Final[ProcessUnitId] = process_unit_id or ProcessUnit._create_id()
        self._mixer = StreamMixer(fluid_service)
        self._external_stream: FluidStream | None = None

    def get_id(self) -> ProcessUnitId:
        return self._id

    def set_stream(self, stream: FluidStream) -> None:
        self._external_stream = stream

    def propagate_stream(self, inlet_stream: FluidStream) -> FluidStream:
        if self._external_stream is None:
            raise ValueError("Mixer has no external stream set; call set_stream() before propagating.")
        if self._external_stream.mass_rate_kg_per_h == 0.0:
            return inlet_stream
        try:
            return self._mixer.mix_streams([inlet_stream, self._external_stream])
        except FluidFlashCalculationError as e:
            raise ProcessUnitThermodynamicCalculationError(
                process_unit_id=self._id, operation="stream mixing", reason=str(e)
            ) from e
