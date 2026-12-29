from collections.abc import Mapping

from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues
from availability.domain.availability.use_cases.reconstruct_availability.services.capacity_repository import (
    CapacityRepository,
)


class InMemoryCapacityRepository(CapacityRepository):
    def __init__(self, capacities: Mapping[str, SlotValues]) -> None:
        self._capacities = dict(capacities)

    def retrieve(self, unit: str) -> SlotValues | None:
        return self._capacities.get(unit)
