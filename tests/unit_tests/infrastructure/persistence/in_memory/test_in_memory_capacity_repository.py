from availability.infrastructure.persistence.in_memory.in_memory_capacity_repository import InMemoryCapacityRepository


def test_that_in_memory_capacity_repository_retrieve_with_known_unit_successful() -> None:
    assert InMemoryCapacityRepository({"prod_a": (9, None)}).retrieve("prod_a") == (9, None)


def test_that_in_memory_capacity_repository_retrieve_with_unknown_unit_successful() -> None:
    assert InMemoryCapacityRepository({"prod_a": (9,)}).retrieve("prod_b") is None
