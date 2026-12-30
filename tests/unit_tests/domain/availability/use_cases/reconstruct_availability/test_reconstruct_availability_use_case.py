from itertools import permutations
from unittest.mock import Mock

import pytest

from availability.domain.availability.use_cases.reconstruct_availability.exceptions import (
    SlotCountMismatchException,
    UnknownUnitCapacityException,
)
from availability.domain.availability.use_cases.reconstruct_availability.filters.list_outage_message_filter import (
    ListOutageMessageFilter,
)
from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues
from availability.domain.availability.use_cases.reconstruct_availability.model.unit_capacity import UnitCapacity
from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_request import (
    ReconstructAvailabilityRequest,
)
from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_use_case import (
    ReconstructAvailabilityUseCase,
)
from availability.domain.availability.use_cases.reconstruct_availability.rules.latest_publication_unavailability_resolver import (
    LatestPublicationUnavailabilityResolver,
)
from availability.domain.availability.use_cases.reconstruct_availability.rules.latest_version_message_selector import (
    LatestVersionMessageSelector,
)
from availability.domain.availability.use_cases.reconstruct_availability.rules.slot_count_validator import (
    SlotCountValidator,
)
from availability.domain.availability.use_cases.reconstruct_availability.services.capacity_repository import (
    CapacityRepository,
)
from availability.domain.availability.use_cases.reconstruct_availability.services.outage_message_repository import (
    OutageMessageRepository,
)

REQUEST = ReconstructAvailabilityRequest(provider="edf", unit="prod_a", known_at=9)


def outage(message_id: str, version: int, published_at: int, unavailable_by_slot: SlotValues) -> OutageMessage:
    return OutageMessage(
        provider="edf",
        unit="prod_a",
        message_id=message_id,
        version=version,
        published_at=published_at,
        unavailable_by_slot=unavailable_by_slot,
    )


def reconstruct(capacity_by_slot: SlotValues | None, messages: list[OutageMessage]) -> SlotValues:
    capacity_repository = Mock(spec=CapacityRepository)
    capacity_repository.retrieve.return_value = (
        None if capacity_by_slot is None else UnitCapacity(unit="prod_a", capacity_by_slot=capacity_by_slot)
    )
    outage_message_repository = Mock(spec=OutageMessageRepository)
    outage_message_repository.list.return_value = messages
    sut = ReconstructAvailabilityUseCase(
        capacity_repository=capacity_repository,
        outage_message_repository=outage_message_repository,
        active_message_selector=LatestVersionMessageSelector(),
        slot_count_validator=SlotCountValidator(),
        unavailability_resolver=LatestPublicationUnavailabilityResolver(),
    )

    availability_by_slot = sut.execute(REQUEST).availability_by_slot

    capacity_repository.retrieve.assert_called_once_with("prod_a")
    outage_message_repository.list.assert_called_once_with(
        ListOutageMessageFilter(provider="edf", unit="prod_a", max_published_at=9)
    )
    return availability_by_slot


@pytest.mark.parametrize(
    ("capacity_by_slot", "messages", "expected"),
    [
        pytest.param((9, 7), [], (9, 7), id="no_outage"),
        pytest.param((), [], (), id="no_slot"),
        pytest.param((None, 9), [outage("foo", 1, 0, (1, 1))], (None, 8), id="unknown_capacity"),
        pytest.param((3,), [outage("foo", 1, 0, (5,))], (0,), id="outage_above_capacity"),
        pytest.param(
            (9, 9, 9),
            [outage("foo", 1, 0, (1, None, None)), outage("bar", 1, 1, (None, None, 2))],
            (8, 9, 7),
            id="non_overlapping_messages",
        ),
        pytest.param((900,), [outage("foo", 1, 0, (535,))], (365,), id="megawatt_values"),
    ],
)
def test_that_reconstruct_availability_use_case_execute_with_simple_input_successful(
    capacity_by_slot: SlotValues, messages: list[OutageMessage], expected: SlotValues
) -> None:
    assert reconstruct(capacity_by_slot, messages) == expected


@pytest.mark.parametrize(
    ("messages", "expected"),
    [
        pytest.param([outage("foo", 1, 0, (5,)), outage("bar", 1, 1, (2,))], (7,), id="later_publication_wins"),
        pytest.param([outage("foo", 1, 0, (5,)), outage("bar", 1, 1, (0,))], (9,), id="later_zero_wins"),
        pytest.param([outage("foo", 1, 0, (5,)), outage("bar", 1, 1, (None,))], (4,), id="later_empty_slot_ignored"),
        pytest.param([outage("foo", 1, 1, (2,)), outage("bar", 1, 1, (5,))], (4,), id="same_time_is_pessimistic"),
        pytest.param([outage("foo", 1, 0, (5,)), outage("foo", 2, 1, (2,))], (7,), id="newer_version_wins"),
        pytest.param([outage("foo", 1, 0, (5,)), outage("foo", 2, 1, (None,))], (9,), id="newer_version_clears_slot"),
        pytest.param([outage("foo", 2, 0, (2,)), outage("foo", 1, 1, (5,))], (7,), id="late_older_version_ignored"),
        pytest.param([outage("foo", 9, 1, (5,)), outage("foo", 10, 1, (2,))], (7,), id="same_time_newer_version_wins"),
        pytest.param([outage("foo", 1, 0, (5,)), outage("foo", 1, 1, (2,))], (7,), id="republished_version"),
        pytest.param([outage("foo", 1, 0, (5,)), outage("foo", 1, 0, (2,))], (4,), id="conflicting_duplicates"),
        pytest.param(
            [outage("foo", 1, 0, (5,)), outage("bar", 1, 1, (3,)), outage("foo", 2, 2, (1,))],
            (8,),
            id="update_uses_its_own_publication_time",
        ),
        pytest.param(
            [outage("foo", 1, 0, (5,)), outage("bar", 1, 1, (3,)), outage("bar", 2, 2, (None,))],
            (4,),
            id="cleared_slot_uncovers_other_message",
        ),
    ],
)
def test_that_reconstruct_availability_use_case_execute_with_competing_messages_in_any_order_successful(
    messages: list[OutageMessage], expected: SlotValues
) -> None:
    for ordered_messages in permutations(messages):
        assert reconstruct((9,), list(ordered_messages)) == expected


def test_that_reconstruct_availability_use_case_execute_with_unknown_unit_failed() -> None:
    with pytest.raises(UnknownUnitCapacityException, match="prod_a"):
        reconstruct(None, [])


def test_that_reconstruct_availability_use_case_execute_with_slot_count_mismatch_failed() -> None:
    with pytest.raises(SlotCountMismatchException, match=r"foo#1 has 1 slots.*has 2"):
        reconstruct((9, 9), [outage("foo", 1, 0, (1,))])
