from collections.abc import Sequence

from availability.domain.availability.use_cases.reconstruct_availability.exceptions import SlotCountMismatchException
from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.model.unit_capacity import UnitCapacity
from availability.domain.availability.use_cases.reconstruct_availability.services.slot_count_validation import (
    SlotCountValidation,
)


class SlotCountValidator(SlotCountValidation):
    def validate(self, unit_capacity: UnitCapacity, messages: Sequence[OutageMessage]) -> None:
        expected = len(unit_capacity.capacity_by_slot)
        for message in messages:
            actual = len(message.unavailable_by_slot)
            if actual != expected:
                raise SlotCountMismatchException(
                    f"Message {message.message_id}#{message.version} has {actual} slots, "
                    f"but the capacity of unit {unit_capacity.unit} has {expected}"
                )
