from abc import ABC, abstractmethod
from collections.abc import Sequence

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues


class SlotCountValidation(ABC):
    @abstractmethod
    def validate(self, capacity_by_slot: SlotValues, messages: Sequence[OutageMessage]) -> None: ...
