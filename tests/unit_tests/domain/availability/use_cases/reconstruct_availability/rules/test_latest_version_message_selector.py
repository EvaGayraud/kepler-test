from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues
from availability.domain.availability.use_cases.reconstruct_availability.rules.latest_version_message_selector import (
    LatestVersionMessageSelector,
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


def test_that_latest_version_message_selector_select_with_several_versions_successful() -> None:
    old, new, other = outage("foo", 9, 2, (1,)), outage("foo", 10, 1, (2,)), outage("bar", 1, 0, (3,))

    assert LatestVersionMessageSelector().select([old, new, other]) == [new, other]


def test_that_latest_version_message_selector_select_with_republished_version_successful() -> None:
    first, second = outage("foo", 1, 0, (1,)), outage("foo", 1, 1, (2,))

    assert LatestVersionMessageSelector().select([second, first]) == [second]


def test_that_latest_version_message_selector_select_without_message_successful() -> None:
    assert LatestVersionMessageSelector().select([]) == []
