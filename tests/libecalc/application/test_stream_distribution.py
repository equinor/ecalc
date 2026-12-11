from collections.abc import Mapping, Sequence
from uuid import UUID, uuid4

import pytest
from inline_snapshot import snapshot

from libecalc.common.errors.ecalc_validation_error import EcalcValidationException
from libecalc.common.errors.exceptions import ProgrammingError
from libecalc.process.fluid_stream.fluid_stream import FluidStream
from libecalc.process.stream_distribution.common_stream_distribution import (
    CommonStreamDistribution,
    HasExcessRate,
    Overflow,
)
from libecalc.process.stream_distribution.priorities_stream_distribution import (
    HasValidity,
    PrioritiesStreamDistribution,
)
from libecalc.process.stream_distribution.stream_distribution import StreamDistribution


class Item(HasExcessRate):
    def __init__(self, capacity: float):
        self.id = uuid4()
        self._capacity = capacity

    def get_excess_rate(self, inlet_stream: FluidStream) -> float:
        return max(0.0, inlet_stream.standard_rate_sm3_per_day - self._capacity)


MAXIMUM_VALID_RATE = 100.0


class ValidUpToMaximumRate(HasValidity):
    def is_valid(self, inlet_stream: FluidStream) -> bool:
        return inlet_stream.standard_rate_sm3_per_day <= MAXIMUM_VALID_RATE


class FixedStreams(StreamDistribution[UUID]):
    """A stub setting with a fixed, pre-built stream per item."""

    def __init__(self, streams: Mapping[UUID, FluidStream]):
        self._streams = dict(streams)

    def get_streams(self) -> dict[UUID, FluidStream]:
        return dict(self._streams)


def _rate_fractions(items: Sequence[Item], fractions: Sequence[float]) -> dict[UUID, float]:
    return {item.id: fraction for item, fraction in zip(items, fractions, strict=True)}


def _rates(items: Sequence[Item], streams: Mapping[UUID, FluidStream]) -> list[float]:
    return [streams[item.id].standard_rate_sm3_per_day for item in items]


class TestCommonStreamDistribution:
    def test_common_stream_without_overflow(self, stream_factory, fluid_service):
        inlet_stream = stream_factory(standard_rate_m3_per_day=100)
        items = [
            Item(capacity=5),
            Item(capacity=5),
        ]
        stream_distribution = CommonStreamDistribution(
            inlet_stream=inlet_stream,
            items={item.id: item for item in items},
            rate_fractions=_rate_fractions(items, [0.5, 0.5]),
            overflows=[],
            fluid_service=fluid_service,
        )

        streams = stream_distribution.get_streams()

        rates = _rates(items, streams)
        assert rates == [50, 50]

    def test_common_stream_with_overflow(self, stream_factory, fluid_service):
        inlet_stream = stream_factory(standard_rate_m3_per_day=100)
        items = [
            Item(capacity=45),
            Item(capacity=55),
        ]
        stream_distribution = CommonStreamDistribution(
            inlet_stream=inlet_stream,
            items={item.id: item for item in items},
            rate_fractions=_rate_fractions(items, [0.5, 0.5]),
            overflows=[Overflow(from_id=items[0].id, to_id=items[1].id)],
            fluid_service=fluid_service,
        )

        streams = stream_distribution.get_streams()

        rates = _rates(items, streams)
        assert rates == pytest.approx([45, 55])

    def test_common_stream_with_overflow_out_of_capacity(self, stream_factory, fluid_service):
        inlet_stream = stream_factory(standard_rate_m3_per_day=110)
        items = [
            Item(capacity=45),
            Item(capacity=55),
        ]
        stream_distribution = CommonStreamDistribution(
            inlet_stream=inlet_stream,
            items={item.id: item for item in items},
            rate_fractions=_rate_fractions(items, [0.5, 0.5]),
            overflows=[Overflow(from_id=items[0].id, to_id=items[1].id)],
            fluid_service=fluid_service,
        )

        streams = stream_distribution.get_streams()

        rates = _rates(items, streams)
        assert rates == pytest.approx([45, 65])

    @pytest.mark.parametrize("from_index, to_index", [(0, 1), (2, 0)])
    def test_common_stream_overflow_keeps_rate_fraction_per_item(
        self, stream_factory, fluid_service, from_index, to_index
    ):
        inlet_stream = stream_factory(standard_rate_m3_per_day=100)
        items = [Item(capacity=100), Item(capacity=100), Item(capacity=100)]
        stream_distribution = CommonStreamDistribution(
            inlet_stream=inlet_stream,
            items={item.id: item for item in items},
            rate_fractions=_rate_fractions(items, [0.2, 0.3, 0.5]),
            overflows=[Overflow(from_id=items[from_index].id, to_id=items[to_index].id)],
            fluid_service=fluid_service,
        )

        streams = stream_distribution.get_streams()

        rates = _rates(items, streams)
        assert rates == pytest.approx([20, 30, 50])

    @pytest.mark.snapshot
    @pytest.mark.inlinesnapshot
    def test_common_stream_with_overflow_cycle(self, stream_factory, fluid_service):
        inlet_stream = stream_factory(standard_rate_m3_per_day=100)
        items = [
            Item(capacity=45),
            Item(capacity=55),
        ]
        with pytest.raises(EcalcValidationException) as exc_info:
            CommonStreamDistribution(
                inlet_stream=inlet_stream,
                items={item.id: item for item in items},
                rate_fractions=_rate_fractions(items, [0.5, 0.5]),
                overflows=[
                    Overflow(from_id=items[0].id, to_id=items[1].id),
                    Overflow(from_id=items[1].id, to_id=items[0].id),
                ],
                fluid_service=fluid_service,
            )

        assert str(exc_info.value) == snapshot("Overflow can not be cyclic")

    def test_common_stream_rejects_rate_fractions_for_unknown_items(self, stream_factory, fluid_service):
        items = [Item(capacity=100), Item(capacity=100)]
        with pytest.raises(ProgrammingError):
            CommonStreamDistribution(
                inlet_stream=stream_factory(standard_rate_m3_per_day=100),
                items={item.id: item for item in items},
                rate_fractions={items[0].id: 1.0, uuid4(): 0.0},
                overflows=[],
                fluid_service=fluid_service,
            )

    def test_common_stream_leaves_out_items_without_rate_fraction(self, stream_factory, fluid_service):
        active_item, inactive_item = Item(capacity=100), Item(capacity=100)
        stream_distribution = CommonStreamDistribution(
            inlet_stream=stream_factory(standard_rate_m3_per_day=100),
            items={active_item.id: active_item, inactive_item.id: inactive_item},
            rate_fractions={active_item.id: 1.0},
            overflows=[],
            fluid_service=fluid_service,
        )

        assert set(stream_distribution.get_streams()) == {active_item.id}
        assert stream_distribution.get_active_item_ids() == {active_item.id}

    @pytest.mark.parametrize("from_index, to_index", [(0, 2), (2, 0)])
    def test_common_stream_rejects_overflow_to_or_from_item_without_rate_fraction(
        self, stream_factory, fluid_service, from_index, to_index
    ):
        items = [Item(capacity=100), Item(capacity=100), Item(capacity=100)]
        with pytest.raises(EcalcValidationException):
            CommonStreamDistribution(
                inlet_stream=stream_factory(standard_rate_m3_per_day=100),
                items={item.id: item for item in items},
                rate_fractions=_rate_fractions(items[:2], [0.5, 0.5]),
                overflows=[Overflow(from_id=items[from_index].id, to_id=items[to_index].id)],
                fluid_service=fluid_service,
            )

    def test_get_active_item_ids_excludes_zero_fraction_without_overflow(self, stream_factory, fluid_service):
        inlet_stream = stream_factory(standard_rate_m3_per_day=100)
        items = [Item(capacity=100), Item(capacity=100)]
        stream_distribution = CommonStreamDistribution(
            inlet_stream=inlet_stream,
            items={item.id: item for item in items},
            rate_fractions=_rate_fractions(items, [1.0, 0.0]),
            overflows=[],
            fluid_service=fluid_service,
        )

        assert stream_distribution.get_active_item_ids() == {items[0].id}

    def test_get_active_item_ids_includes_zero_fraction_overflow_recipient(self, stream_factory, fluid_service):
        inlet_stream = stream_factory(standard_rate_m3_per_day=100)
        items = [Item(capacity=45), Item(capacity=100)]
        stream_distribution = CommonStreamDistribution(
            inlet_stream=inlet_stream,
            items={item.id: item for item in items},
            rate_fractions=_rate_fractions(items, [0.5, 0.0]),
            overflows=[Overflow(from_id=items[0].id, to_id=items[1].id)],
            fluid_service=fluid_service,
        )

        # items[1] has a zero rate fraction, but still receives the overflow items[0] could not handle.
        assert stream_distribution.get_active_item_ids() == {items[0].id, items[1].id}

    def test_get_active_item_ids_excludes_overflow_recipient_when_nothing_overflows(
        self, stream_factory, fluid_service
    ):
        inlet_stream = stream_factory(standard_rate_m3_per_day=100)
        items = [Item(capacity=100), Item(capacity=100)]
        stream_distribution = CommonStreamDistribution(
            inlet_stream=inlet_stream,
            items={item.id: item for item in items},
            rate_fractions=_rate_fractions(items, [1.0, 0.0]),
            overflows=[Overflow(from_id=items[0].id, to_id=items[1].id)],
            fluid_service=fluid_service,
        )

        # items[0] has capacity for the whole feed, so nothing actually overflows to items[1].
        assert stream_distribution.get_active_item_ids() == {items[0].id}

    def test_get_active_item_ids_excludes_source_that_overflows_away_everything(self, stream_factory, fluid_service):
        inlet_stream = stream_factory(standard_rate_m3_per_day=100)
        items = [Item(capacity=0), Item(capacity=100)]
        stream_distribution = CommonStreamDistribution(
            inlet_stream=inlet_stream,
            items={item.id: item for item in items},
            rate_fractions=_rate_fractions(items, [1.0, 0.0]),
            overflows=[Overflow(from_id=items[0].id, to_id=items[1].id)],
            fluid_service=fluid_service,
        )

        # items[0] has a nonzero rate fraction, but zero capacity: all of it overflows to items[1].
        assert stream_distribution.get_active_item_ids() == {items[1].id}

    def test_get_active_item_ids_is_empty_when_total_feed_is_zero(self, stream_factory, fluid_service):
        inlet_stream = stream_factory(standard_rate_m3_per_day=0)
        items = [Item(capacity=100), Item(capacity=100)]
        stream_distribution = CommonStreamDistribution(
            inlet_stream=inlet_stream,
            items={item.id: item for item in items},
            rate_fractions=_rate_fractions(items, [1.0, 0.0]),
            overflows=[],
            fluid_service=fluid_service,
        )

        # items[0] has a nonzero rate fraction, but there is nothing to feed it this period.
        assert stream_distribution.get_active_item_ids() == set()


class TestPrioritiesStreamDistribution:
    @staticmethod
    def _setting(item_ids: Sequence[UUID], rates: Sequence[float], stream_factory) -> FixedStreams:
        return FixedStreams(
            {
                item_id: stream_factory(standard_rate_m3_per_day=rate)
                for item_id, rate in zip(item_ids, rates, strict=True)
            }
        )

    @staticmethod
    def _items() -> dict[UUID, ValidUpToMaximumRate]:
        return {uuid4(): ValidUpToMaximumRate(), uuid4(): ValidUpToMaximumRate()}

    def test_select_picks_the_first_valid_setting(self, stream_factory):
        items = self._items()
        too_high = self._setting(list(items), [150.0, 150.0], stream_factory)
        first_valid = self._setting(list(items), [50.0, 30.0], stream_factory)
        also_valid = self._setting(list(items), [10.0, 10.0], stream_factory)
        stream_distribution = PrioritiesStreamDistribution(
            stream_distributions=[too_high, first_valid, also_valid], items=items
        )

        index, streams = stream_distribution.select()

        assert index == 1
        assert {item_id: stream.standard_rate_sm3_per_day for item_id, stream in streams.items()} == dict(
            zip(items, [50.0, 30.0], strict=True)
        )

    def test_select_falls_back_to_the_last_setting_when_none_is_valid(self, stream_factory):
        items = self._items()
        too_high_a = self._setting(list(items), [150.0, 150.0], stream_factory)
        too_high_b = self._setting(list(items), [200.0, 200.0], stream_factory)
        last = self._setting(list(items), [300.0, 300.0], stream_factory)
        stream_distribution = PrioritiesStreamDistribution(
            stream_distributions=[too_high_a, too_high_b, last], items=items
        )

        index, streams = stream_distribution.select()

        assert index == 2
        assert [stream.standard_rate_sm3_per_day for stream in streams.values()] == [300.0, 300.0]

    def test_get_streams_matches_select(self, stream_factory):
        items = self._items()
        first_valid = self._setting(list(items), [50.0, 50.0], stream_factory)
        stream_distribution = PrioritiesStreamDistribution(stream_distributions=[first_valid], items=items)

        _, selected_streams = stream_distribution.select()

        assert stream_distribution.get_streams() == selected_streams

    def test_select_accepts_a_setting_without_a_stream_for_every_item(self, stream_factory):
        items = self._items()
        first_item_only = self._setting(list(items)[:1], [50.0], stream_factory)
        last = self._setting(list(items), [50.0, 50.0], stream_factory)
        stream_distribution = PrioritiesStreamDistribution(stream_distributions=[first_item_only, last], items=items)

        index, _ = stream_distribution.select()

        assert index == 0

    def test_select_rejects_a_setting_with_a_stream_for_an_unknown_item(self, stream_factory):
        items = self._items()
        unknown_item = self._setting([uuid4()], [50.0], stream_factory)
        last = self._setting(list(items), [50.0, 50.0], stream_factory)
        stream_distribution = PrioritiesStreamDistribution(stream_distributions=[unknown_item, last], items=items)

        with pytest.raises(ProgrammingError):
            stream_distribution.select()
