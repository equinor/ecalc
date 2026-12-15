from uuid import UUID

import pytest

from libecalc.energy.dispatch import Candidate, PriorityDispatch
from libecalc.energy.energy_types import ElectricalPower
from libecalc.energy.energy_unit import EnergyUnitId
from libecalc.energy.errors import InvalidDispatchError

FIRST_CANDIDATE = EnergyUnitId(UUID(int=1))
SECOND_CANDIDATE = EnergyUnitId(UUID(int=2))
THIRD_CANDIDATE = EnergyUnitId(UUID(int=3))


def test_exact_fit():
    strategy = PriorityDispatch(order=(FIRST_CANDIDATE, SECOND_CANDIDATE))
    candidates = (
        Candidate(candidate_id=FIRST_CANDIDATE, available=ElectricalPower(5)),
        Candidate(candidate_id=SECOND_CANDIDATE, available=ElectricalPower(5)),
    )

    assert strategy.allocate(ElectricalPower(10), candidates) == {
        FIRST_CANDIDATE: ElectricalPower(5),
        SECOND_CANDIDATE: ElectricalPower(5),
    }


def test_spills_to_second_and_third_candidate():
    strategy = PriorityDispatch(order=(FIRST_CANDIDATE, SECOND_CANDIDATE, THIRD_CANDIDATE))
    candidates = (
        Candidate(candidate_id=FIRST_CANDIDATE, available=ElectricalPower(5)),
        Candidate(candidate_id=SECOND_CANDIDATE, available=ElectricalPower(4)),
        Candidate(candidate_id=THIRD_CANDIDATE, available=ElectricalPower(10)),
    )

    assert strategy.allocate(ElectricalPower(12), candidates) == {
        FIRST_CANDIDATE: ElectricalPower(5),
        SECOND_CANDIDATE: ElectricalPower(4),
        THIRD_CANDIDATE: ElectricalPower(3),
    }


def test_reversing_order_changes_allocation():
    candidates = (
        Candidate(candidate_id=FIRST_CANDIDATE, available=ElectricalPower(10)),
        Candidate(candidate_id=SECOND_CANDIDATE, available=ElectricalPower(10)),
    )

    first_priority = PriorityDispatch(order=(FIRST_CANDIDATE, SECOND_CANDIDATE)).allocate(
        ElectricalPower(6), candidates
    )
    second_priority = PriorityDispatch(order=(SECOND_CANDIDATE, FIRST_CANDIDATE)).allocate(
        ElectricalPower(6), candidates
    )

    assert first_priority == {
        FIRST_CANDIDATE: ElectricalPower(6),
        SECOND_CANDIDATE: ElectricalPower(0),
    }
    assert second_priority == {
        FIRST_CANDIDATE: ElectricalPower(0),
        SECOND_CANDIDATE: ElectricalPower(6),
    }


def test_unlimited_first_candidate_starves_remaining_candidates():
    strategy = PriorityDispatch(order=(FIRST_CANDIDATE, SECOND_CANDIDATE, THIRD_CANDIDATE))
    candidates = (
        Candidate(candidate_id=FIRST_CANDIDATE, available=None),
        Candidate(candidate_id=SECOND_CANDIDATE, available=ElectricalPower(5)),
        Candidate(candidate_id=THIRD_CANDIDATE, available=ElectricalPower(5)),
    )

    assert strategy.allocate(ElectricalPower(12), candidates) == {
        FIRST_CANDIDATE: ElectricalPower(12),
        SECOND_CANDIDATE: ElectricalPower(0),
        THIRD_CANDIDATE: ElectricalPower(0),
    }


def test_insufficient_capacity_overflows_on_last_candidate():
    strategy = PriorityDispatch(order=(FIRST_CANDIDATE, SECOND_CANDIDATE))
    candidates = (
        Candidate(candidate_id=FIRST_CANDIDATE, available=ElectricalPower(5)),
        Candidate(candidate_id=SECOND_CANDIDATE, available=ElectricalPower(5)),
    )

    assert strategy.allocate(ElectricalPower(12), candidates) == {
        FIRST_CANDIDATE: ElectricalPower(5),
        SECOND_CANDIDATE: ElectricalPower(7),
    }


def test_zero_demand_allocates_zero_to_every_candidate():
    strategy = PriorityDispatch(order=(FIRST_CANDIDATE, SECOND_CANDIDATE))
    candidates = (
        Candidate(candidate_id=FIRST_CANDIDATE, available=None),
        Candidate(candidate_id=SECOND_CANDIDATE, available=ElectricalPower(5)),
    )

    assert strategy.allocate(ElectricalPower(0), candidates) == {
        FIRST_CANDIDATE: ElectricalPower(0),
        SECOND_CANDIDATE: ElectricalPower(0),
    }


def test_rejects_order_referencing_candidate_missing_from_allocation_input():
    strategy = PriorityDispatch(order=(FIRST_CANDIDATE, SECOND_CANDIDATE))
    candidates = (Candidate(candidate_id=FIRST_CANDIDATE, available=ElectricalPower(5)),)

    with pytest.raises(InvalidDispatchError, match="missing from the allocation input"):
        strategy.allocate(ElectricalPower(3), candidates)


def test_rejects_empty_order():
    strategy = PriorityDispatch(order=())
    candidates = (Candidate(candidate_id=FIRST_CANDIDATE, available=ElectricalPower(5)),)

    with pytest.raises(InvalidDispatchError, match="at least one candidate"):
        strategy.allocate(ElectricalPower(3), candidates)


def test_rejects_candidate_with_minimum_above_available():
    strategy = PriorityDispatch(order=(FIRST_CANDIDATE, SECOND_CANDIDATE))
    candidates = (
        Candidate(candidate_id=FIRST_CANDIDATE, available=ElectricalPower(10)),
        Candidate(candidate_id=SECOND_CANDIDATE, available=ElectricalPower(3), minimum=ElectricalPower(5)),
    )

    with pytest.raises(InvalidDispatchError, match="minimum .* above its available"):
        strategy.allocate(ElectricalPower(8), candidates)


def test_ignores_candidates_that_are_not_in_the_order():
    strategy = PriorityDispatch(order=(FIRST_CANDIDATE,))
    candidates = (
        Candidate(candidate_id=FIRST_CANDIDATE, available=ElectricalPower(10)),
        Candidate(candidate_id=SECOND_CANDIDATE, available=ElectricalPower(10)),
    )

    assert strategy.allocate(ElectricalPower(4), candidates) == {
        FIRST_CANDIDATE: ElectricalPower(4),
        SECOND_CANDIDATE: ElectricalPower(0),
    }


def test_later_candidate_below_its_minimum_is_excluded_by_default():
    # A[min=5,max=10], B[min=8,max=10], C[min=0,max=10], demand=12.
    # B's natural share (2) is below its minimum (8) and A has no spare headroom above its own
    # minimum (5) to lend, so B is excluded and C takes the remainder.
    strategy = PriorityDispatch(order=(FIRST_CANDIDATE, SECOND_CANDIDATE, THIRD_CANDIDATE))
    candidates = (
        Candidate(candidate_id=FIRST_CANDIDATE, available=ElectricalPower(10), minimum=ElectricalPower(5)),
        Candidate(candidate_id=SECOND_CANDIDATE, available=ElectricalPower(10), minimum=ElectricalPower(8)),
        Candidate(candidate_id=THIRD_CANDIDATE, available=ElectricalPower(10), minimum=ElectricalPower(0)),
    )

    assert strategy.allocate(ElectricalPower(12), candidates) == {
        FIRST_CANDIDATE: ElectricalPower(10),
        SECOND_CANDIDATE: ElectricalPower(0),
        THIRD_CANDIDATE: ElectricalPower(2),
    }


def test_earlier_candidate_backs_off_to_let_later_candidate_reach_its_minimum():
    # A[min=5,max=10], B[min=8,max=10], demand=15.
    # B's natural share (5) is below its minimum (8), but A has 5 units of headroom above its own
    # minimum (10 - 5), enough to cover B's shortfall (3), so A backs off to free up the room.
    strategy = PriorityDispatch(order=(FIRST_CANDIDATE, SECOND_CANDIDATE))
    candidates = (
        Candidate(candidate_id=FIRST_CANDIDATE, available=ElectricalPower(10), minimum=ElectricalPower(5)),
        Candidate(candidate_id=SECOND_CANDIDATE, available=ElectricalPower(10), minimum=ElectricalPower(8)),
    )

    assert strategy.allocate(ElectricalPower(15), candidates) == {
        FIRST_CANDIDATE: ElectricalPower(7),
        SECOND_CANDIDATE: ElectricalPower(8),
    }


def test_multiple_earlier_candidates_combine_headroom_to_cover_shortfall():
    # A[min=5,max=10], B[min=5,max=10], C[min=9,max=10], demand=21.
    # A and B fill to their max (10 each), leaving C only 1 -- below its minimum (9, shortfall 8).
    # Neither A nor B alone has enough headroom above its own minimum (5 each) to cover 8, but
    # combined they have 10, so both back off (B fully, A partially) to free up the room.
    strategy = PriorityDispatch(order=(FIRST_CANDIDATE, SECOND_CANDIDATE, THIRD_CANDIDATE))
    candidates = (
        Candidate(candidate_id=FIRST_CANDIDATE, available=ElectricalPower(10), minimum=ElectricalPower(5)),
        Candidate(candidate_id=SECOND_CANDIDATE, available=ElectricalPower(10), minimum=ElectricalPower(5)),
        Candidate(candidate_id=THIRD_CANDIDATE, available=ElectricalPower(10), minimum=ElectricalPower(9)),
    )

    assert strategy.allocate(ElectricalPower(21), candidates) == {
        FIRST_CANDIDATE: ElectricalPower(7),
        SECOND_CANDIDATE: ElectricalPower(5),
        THIRD_CANDIDATE: ElectricalPower(9),
    }


def test_unlimited_candidate_with_minimum_is_unaffected_by_backoff():
    # First candidate has no capacity cap, so it always fully covers demand on its own and the
    # second candidate (with a minimum) never gets anything to begin with.
    strategy = PriorityDispatch(order=(FIRST_CANDIDATE, SECOND_CANDIDATE))
    candidates = (
        Candidate(candidate_id=FIRST_CANDIDATE, available=None, minimum=ElectricalPower(5)),
        Candidate(candidate_id=SECOND_CANDIDATE, available=ElectricalPower(10), minimum=ElectricalPower(8)),
    )

    assert strategy.allocate(ElectricalPower(12), candidates) == {
        FIRST_CANDIDATE: ElectricalPower(12),
        SECOND_CANDIDATE: ElectricalPower(0),
    }


def test_demand_below_every_minimum_excludes_all_but_overflows_onto_last_candidate():
    # Demand (3) can't satisfy either candidate's minimum (5, 8) and neither opts in to running
    # below it, so both are excluded; the last candidate in priority order still absorbs the
    # otherwise-unmet demand, same as the existing "insufficient total capacity" fallback.
    strategy = PriorityDispatch(order=(FIRST_CANDIDATE, SECOND_CANDIDATE))
    candidates = (
        Candidate(candidate_id=FIRST_CANDIDATE, available=ElectricalPower(10), minimum=ElectricalPower(5)),
        Candidate(candidate_id=SECOND_CANDIDATE, available=ElectricalPower(10), minimum=ElectricalPower(8)),
    )

    assert strategy.allocate(ElectricalPower(3), candidates) == {
        FIRST_CANDIDATE: ElectricalPower(0),
        SECOND_CANDIDATE: ElectricalPower(3),
    }
