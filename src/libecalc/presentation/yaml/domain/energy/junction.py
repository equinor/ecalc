from __future__ import annotations

from collections.abc import Sequence
from typing import Any

from libecalc.energy.dispatch import DispatchStrategy
from libecalc.energy.energy_network_topology import EnergyConnection
from libecalc.energy.energy_types import Energy
from libecalc.energy.energy_unit import EnergyUnitId
from libecalc.energy.energy_units import Junction
from libecalc.presentation.yaml.domain.energy.base import TimeSeriesEnergyUnitFactory
from libecalc.presentation.yaml.domain.energy.expressions import resolve_energy
from libecalc.presentation.yaml.domain.time_series_expression import TimeSeriesExpression


class TimeSeriesJunctionFactory(TimeSeriesEnergyUnitFactory):
    """Creates junctions with per-period input limits measured after upstream conversion and losses."""

    def __init__(
        self,
        *,
        name: str,
        energy_unit_id: EnergyUnitId | None = None,
        energy_type: type[Energy],
        dispatch_strategy: DispatchStrategy,
        input_capacities: dict[EnergyUnitId, TimeSeriesExpression] | None = None,
        input_minimums: dict[EnergyUnitId, TimeSeriesExpression] | None = None,
    ) -> None:
        super().__init__(name=name, energy_unit_id=energy_unit_id)
        self.energy_type = energy_type
        self.dispatch_strategy = dispatch_strategy
        self.input_capacities = input_capacities or {}
        self.input_minimums = input_minimums or {}

    def create(self, demand: Energy, *, incoming_connections: Sequence[EnergyConnection], **extra: Any) -> Junction:
        return Junction(
            name=self.get_name(),
            output_energy=demand,
            energy_type=self.energy_type,
            input_connection_ids={connection.source_id: connection.id for connection in incoming_connections},
            dispatch_strategy=self.dispatch_strategy,
            input_capacities={
                candidate_id: resolve_energy(
                    expression,
                    self.energy_type,
                    period=extra.get("period"),
                    description=f"Input capacity from {candidate_id} for '{self.get_name()}'",
                )
                for candidate_id, expression in self.input_capacities.items()
            },
            input_minimums={
                candidate_id: resolve_energy(
                    expression,
                    self.energy_type,
                    period=extra.get("period"),
                    description=f"Input minimum load from {candidate_id} for '{self.get_name()}'",
                )
                for candidate_id, expression in self.input_minimums.items()
            },
            energy_unit_id=self.get_id(),
        )
