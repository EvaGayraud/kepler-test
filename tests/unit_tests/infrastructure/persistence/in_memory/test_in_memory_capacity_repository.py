import pytest

from availability.domain.availability.use_cases.reconstruct_availability.model.unit_capacity import UnitCapacity
from availability.infrastructure.persistence.in_memory.in_memory_capacity_repository import InMemoryCapacityRepository

CAPACITY = UnitCapacity(unit="prod_a", capacity_by_slot=(9, None))


@pytest.fixture
def sut() -> InMemoryCapacityRepository:
    return InMemoryCapacityRepository([CAPACITY])


def test_that_in_memory_capacity_repository_retrieve_with_known_unit_successful(
    sut: InMemoryCapacityRepository,
) -> None:
    # Given
    unit = "prod_a"

    # When
    capacity = sut.retrieve(unit)

    # Then
    assert capacity == CAPACITY


def test_that_in_memory_capacity_repository_retrieve_with_unknown_unit_successful(
    sut: InMemoryCapacityRepository,
) -> None:
    # Given
    unit = "prod_b"

    # When
    capacity = sut.retrieve(unit)

    # Then
    assert capacity is None
