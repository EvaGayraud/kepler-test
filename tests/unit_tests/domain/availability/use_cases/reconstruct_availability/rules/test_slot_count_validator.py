import pytest

from availability.domain.availability.use_cases.reconstruct_availability.exceptions import SlotCountMismatchException
from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues
from availability.domain.availability.use_cases.reconstruct_availability.model.unit_capacity import UnitCapacity
from availability.domain.availability.use_cases.reconstruct_availability.rules.slot_count_validator import (
    SlotCountValidator,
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


def test_that_slot_count_validator_validate_with_same_slot_count_successful() -> None:
    SlotCountValidator().validate(
        UnitCapacity(unit="prod_a", capacity_by_slot=(9, None)), [outage("foo", 1, 0, (1, None))]
    )


def test_that_slot_count_validator_validate_with_other_slot_count_failed() -> None:
    with pytest.raises(SlotCountMismatchException, match=r"foo#1 has 1 slots.*has 2"):
        SlotCountValidator().validate(UnitCapacity(unit="prod_a", capacity_by_slot=(9, 9)), [outage("foo", 1, 0, (1,))])
