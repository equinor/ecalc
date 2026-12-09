import abc
from collections.abc import Sequence

from libecalc.common.ddd import value_object
from libecalc.energy.energy_types import Energy
from libecalc.energy.energy_unit import EnergyUnitId
from libecalc.energy.errors import InvalidDispatchError


@value_object
class Candidate:
    candidate_id: EnergyUnitId
    available: Energy | None  # None means unlimited.
    minimum: Energy | None = None  # None means no minimum (zero).


class DispatchStrategy(abc.ABC):
    """How a junction splits its demand across the candidates feeding it."""

    @abc.abstractmethod
    def get_candidate_ids(self) -> frozenset[EnergyUnitId]: ...

    @abc.abstractmethod
    def allocate(
        self,
        demand: Energy,
        candidates: Sequence[Candidate],
    ) -> dict[EnergyUnitId, Energy]:
        """Split demand across candidates. Include zero energy candidates and preserve the total demand."""
        ...


@value_object
class PriorityDispatch(DispatchStrategy):
    """Fill candidates in order up to availability; the last candidate absorbs any remainder."""

    order: tuple[EnergyUnitId, ...]

    def get_candidate_ids(self) -> frozenset[EnergyUnitId]:
        return frozenset(self.order)

    def allocate(
        self,
        demand: Energy,
        candidates: Sequence[Candidate],
    ) -> dict[EnergyUnitId, Energy]:
        """Fill candidates in priority order, honoring each candidate's minimum load.

        When a candidate's share would land strictly between zero and its own minimum, earlier
        (already committed) candidates first back off down to (not below) their own minimums to
        make room. If that borrowed headroom is still not enough, the candidate is excluded
        (allocated zero) and dispatch moves on to the next candidate in priority order.
        """
        candidates_by_id = {candidate.candidate_id: candidate for candidate in candidates}

        if not self.order:
            raise InvalidDispatchError("Priority dispatch requires at least one candidate in its order")

        missing_candidates = [candidate_id for candidate_id in self.order if candidate_id not in candidates_by_id]
        if missing_candidates:
            raise InvalidDispatchError(
                f"Priority dispatch order references candidates missing from the allocation input: {missing_candidates}"
            )

        for candidate_id in self.order:
            candidate = candidates_by_id[candidate_id]
            if (
                candidate.minimum is not None
                and candidate.available is not None
                and candidate.minimum > candidate.available
            ):
                raise InvalidDispatchError(
                    f"Candidate {candidate_id} has minimum {candidate.minimum} above its available "
                    f"{candidate.available}"
                )

        nothing = type(demand)(value=0)
        allocations: dict[EnergyUnitId, Energy] = {candidate.candidate_id: nothing for candidate in candidates}
        remaining = demand
        committed: list[EnergyUnitId] = []

        for candidate_id in self.order:
            if remaining <= nothing:
                break

            candidate = candidates_by_id[candidate_id]
            minimum = candidate.minimum if candidate.minimum is not None else nothing
            available = remaining if candidate.available is None else min(remaining, candidate.available)

            if available <= nothing:
                continue

            if available >= minimum:
                allocations[candidate_id] = available
                remaining -= available
                committed.append(candidate_id)
                continue

            shortfall = minimum - available
            headroom = nothing
            for committed_id in committed:
                committed_candidate = candidates_by_id[committed_id]
                committed_minimum = committed_candidate.minimum if committed_candidate.minimum is not None else nothing
                headroom += allocations[committed_id] - committed_minimum

            if headroom >= shortfall:
                to_borrow = shortfall
                for committed_id in reversed(committed):
                    if to_borrow <= nothing:
                        break
                    committed_candidate = candidates_by_id[committed_id]
                    committed_minimum = (
                        committed_candidate.minimum if committed_candidate.minimum is not None else nothing
                    )
                    give = min(to_borrow, allocations[committed_id] - committed_minimum)
                    allocations[committed_id] -= give
                    to_borrow -= give
                allocations[candidate_id] = minimum
                remaining -= available
                committed.append(candidate_id)
            # else: exclude this candidate (leave its allocation at zero) and move on.

        # Remaining demand given to the last candidate (capacity exceeded)
        if remaining > nothing:
            allocations[self.order[-1]] += remaining

        return allocations
