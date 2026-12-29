from availability.domain.availability.use_cases.reconstruct_availability.model.unit_capacity import UnitCapacity
from availability.infrastructure.persistence.in_memory.in_memory_capacity_repository import InMemoryCapacityRepository

CAPACITY = UnitCapacity(unit="prod_a", capacity_by_slot=(9, None))


def test_that_in_memory_capacity_repository_retrieve_with_known_unit_successful() -> None:
    assert InMemoryCapacityRepository([CAPACITY]).retrieve("prod_a") == CAPACITY


def test_that_in_memory_capacity_repository_retrieve_with_unknown_unit_successful() -> None:
    assert InMemoryCapacityRepository([CAPACITY]).retrieve("prod_b") is None
