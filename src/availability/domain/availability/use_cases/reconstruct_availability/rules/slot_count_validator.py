from collections.abc import Sequence

from availability.domain.availability.use_cases.reconstruct_availability.exceptions import SlotCountMismatchException
from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues
from availability.domain.availability.use_cases.reconstruct_availability.services.slot_count_validation import (
    SlotCountValidation,
)


class SlotCountValidator(SlotCountValidation):
    def validate(self, capacity_by_slot: SlotValues, messages: Sequence[OutageMessage]) -> None:
        expected = len(capacity_by_slot)
        for message in messages:
            actual = len(message.unavailable_by_slot)
            if actual != expected:
                raise SlotCountMismatchException(
                    f"Message {message.message_id}#{message.version} has {actual} slots, "
                    f"but the capacity of unit {message.unit} has {expected}"
                )
