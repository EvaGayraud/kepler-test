from abc import ABC, abstractmethod
from collections.abc import Sequence

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.model.unit_capacity import UnitCapacity


class SlotCountValidation(ABC):
    @abstractmethod
    def validate(self, unit_capacity: UnitCapacity, messages: Sequence[OutageMessage]) -> None: ...
