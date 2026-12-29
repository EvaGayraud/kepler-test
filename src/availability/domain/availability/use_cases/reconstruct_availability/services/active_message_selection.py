from abc import ABC, abstractmethod
from collections.abc import Sequence

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage


class ActiveMessageSelection(ABC):
    @abstractmethod
    def select(self, messages: Sequence[OutageMessage]) -> list[OutageMessage]: ...
