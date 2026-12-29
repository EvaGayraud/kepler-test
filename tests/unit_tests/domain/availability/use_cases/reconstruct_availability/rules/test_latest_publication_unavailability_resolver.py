import pytest

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues
from availability.domain.availability.use_cases.reconstruct_availability.rules.latest_publication_unavailability_resolver import (
    LatestPublicationUnavailabilityResolver,
)


def outage(message_id: str, version: int, published_at: int, unavailable_by_slot: SlotValues) -> OutageMessage:
    return OutageMessage(
        provider="edf",
        unit="prod_a",
        message_id=message_id,
        version=version,
        published_at=published_at,
        unavailable_by_slot=unavailable_by_slot,
    )


@pytest.mark.parametrize(
    ("messages", "expected"),
    [
        pytest.param([], 0, id="no_message"),
        pytest.param([outage("foo", 1, 0, (None,))], 0, id="empty_slot"),
        pytest.param([outage("foo", 1, 0, (5,)), outage("bar", 1, 1, (2,))], 2, id="later_publication"),
        pytest.param([outage("foo", 1, 0, (5,)), outage("bar", 1, 1, (0,))], 0, id="later_zero"),
        pytest.param([outage("foo", 1, 0, (5,)), outage("bar", 1, 1, (None,))], 5, id="later_empty_slot"),
        pytest.param([outage("foo", 1, 1, (5,)), outage("bar", 1, 1, (2,))], 5, id="same_time_is_pessimistic"),
    ],
)
def test_that_latest_publication_unavailability_resolver_resolve_with_messages_successful(
    messages: list[OutageMessage], expected: int
) -> None:
    assert LatestPublicationUnavailabilityResolver().resolve(messages, slot=0) == expected
