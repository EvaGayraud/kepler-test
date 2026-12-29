from abc import ABC, abstractmethod

from availability.domain.availability.use_cases.reconstruct_availability.model.unit_capacity import UnitCapacity


class CapacityRepository(ABC):
    @abstractmethod
    def retrieve(self, unit: str) -> UnitCapacity | None: ...
