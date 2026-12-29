from abc import ABC, abstractmethod
from collections.abc import Sequence

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage


class UnavailabilityResolution(ABC):
    @abstractmethod
    def resolve(self, messages: Sequence[OutageMessage], slot: int) -> int: ...
