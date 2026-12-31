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
from availability.domain.availability.use_cases.reconstruct_availability.services.capacity_repository import (
    CapacityRepository,
)
from availability.domain.availability.use_cases.reconstruct_availability.services.outage_message_repository import (
    OutageMessageRepository,
)

REQUEST = ReconstructAvailabilityRequest(provider="edf", unit="prod_a", logical_time=9)


def outage(message_id: str, version: int, published_at: int, unavailable_by_slot: SlotValues) -> OutageMessage:
    return OutageMessage(
        provider="edf",
        unit="prod_a",
        message_id=message_id,
        version=version,
        published_at=published_at,
        unavailable_by_slot=unavailable_by_slot,
    )


def capacity(*capacity_by_slot: int | None) -> UnitCapacity:
    return UnitCapacity(unit="prod_a", capacity_by_slot=capacity_by_slot)


@pytest.fixture
def sut() -> ReconstructAvailabilityUseCase:
    return ReconstructAvailabilityUseCase(
        capacity_repository=Mock(spec=CapacityRepository),
        outage_message_repository=Mock(spec=OutageMessageRepository),
    )


def test_that_reconstruct_availability_use_case_execute_with_request_successful(
    sut: ReconstructAvailabilityUseCase,
) -> None:
    # Given
    sut._capacity_repository.retrieve.return_value = capacity(9)
    sut._outage_message_repository.list.return_value = []

    # When
    sut.execute(REQUEST)

    # Then
    sut._capacity_repository.retrieve.assert_called_once_with("prod_a")
    sut._outage_message_repository.list.assert_called_once_with(
        ListOutageMessageFilter(provider="edf", unit="prod_a", max_published_at=9)
    )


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
    sut: ReconstructAvailabilityUseCase,
    capacity_by_slot: SlotValues,
    messages: list[OutageMessage],
    expected: SlotValues,
) -> None:
    # Given
    sut._capacity_repository.retrieve.return_value = capacity(*capacity_by_slot)
    sut._outage_message_repository.list.return_value = messages

    # When
    response = sut.execute(REQUEST)

    # Then
    assert response.availability_by_slot == expected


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
    sut: ReconstructAvailabilityUseCase, messages: list[OutageMessage], expected: SlotValues
) -> None:
    # Given
    orders = list(permutations(messages))
    sut._capacity_repository.retrieve.return_value = capacity(9)
    sut._outage_message_repository.list.side_effect = orders

    # When
    responses = [sut.execute(REQUEST) for _ in orders]

    # Then
    assert [response.availability_by_slot for response in responses] == [expected] * len(orders)


def test_that_reconstruct_availability_use_case_execute_with_unknown_unit_failed(
    sut: ReconstructAvailabilityUseCase,
) -> None:
    # Given
    sut._capacity_repository.retrieve.return_value = None

    # When
    with pytest.raises(UnknownUnitCapacityException) as error:
        sut.execute(REQUEST)

    # Then
    assert str(error.value) == "No capacity known for unit prod_a"


def test_that_reconstruct_availability_use_case_execute_with_slot_count_mismatch_failed(
    sut: ReconstructAvailabilityUseCase,
) -> None:
    # Given
    sut._capacity_repository.retrieve.return_value = capacity(9, 9)
    sut._outage_message_repository.list.return_value = [outage("foo", 1, 0, (1,))]

    # When
    with pytest.raises(SlotCountMismatchException) as error:
        sut.execute(REQUEST)

    # Then
    assert str(error.value) == "Message foo#1 has 1 slots, but the capacity of unit prod_a has 2"
