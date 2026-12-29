from collections.abc import Iterable

from availability.domain.availability.use_cases.reconstruct_availability.model.unit_capacity import UnitCapacity
from availability.domain.availability.use_cases.reconstruct_availability.services.capacity_repository import (
    CapacityRepository,
)


class InMemoryCapacityRepository(CapacityRepository):
    def __init__(self, capacities: Iterable[UnitCapacity]) -> None:
        self._capacities = {capacity.unit: capacity for capacity in capacities}

    def retrieve(self, unit: str) -> UnitCapacity | None:
        return self._capacities.get(unit)
