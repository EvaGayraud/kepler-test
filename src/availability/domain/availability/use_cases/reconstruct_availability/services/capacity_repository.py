from abc import ABC, abstractmethod

from availability.domain.availability.use_cases.reconstruct_availability.model import SlotValues


class CapacityRepository(ABC):
    @abstractmethod
    def retrieve(self, unit: str) -> SlotValues | None: ...
