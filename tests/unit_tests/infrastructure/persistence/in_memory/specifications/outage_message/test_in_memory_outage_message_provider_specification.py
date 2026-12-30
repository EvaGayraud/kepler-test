import pytest

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.infrastructure.persistence.in_memory.criteria.outage_message_criteria import OutageMessageCriteria
from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_provider_specification import (
    InMemoryOutageMessageProviderSpecification,
)

MESSAGE = OutageMessage(
    provider="edf", unit="prod_a", message_id="foo", version=1, published_at=2, unavailable_by_slot=(1,)
)


@pytest.fixture
def sut() -> InMemoryOutageMessageProviderSpecification:
    return InMemoryOutageMessageProviderSpecification()


def test_that_in_memory_outage_message_provider_specification_is_supported_by_with_field_successful(
    sut: InMemoryOutageMessageProviderSpecification,
) -> None:
    # Given
    criteria = OutageMessageCriteria(provider="edf")

    # When
    result = sut.is_supported_by(criteria)

    # Then
    assert result is True


def test_that_in_memory_outage_message_provider_specification_is_supported_by_without_field_successful(
    sut: InMemoryOutageMessageProviderSpecification,
) -> None:
    # Given
    criteria = OutageMessageCriteria()

    # When
    result = sut.is_supported_by(criteria)

    # Then
    assert result is False


def test_that_in_memory_outage_message_provider_specification_is_satisfied_by_with_matching_message_successful(
    sut: InMemoryOutageMessageProviderSpecification,
) -> None:
    # Given
    criteria = OutageMessageCriteria(provider="edf")

    # When
    result = sut.is_satisfied_by(MESSAGE, criteria)

    # Then
    assert result is True


def test_that_in_memory_outage_message_provider_specification_is_satisfied_by_with_other_message_successful(
    sut: InMemoryOutageMessageProviderSpecification,
) -> None:
    # Given
    criteria = OutageMessageCriteria(provider="rte")

    # When
    result = sut.is_satisfied_by(MESSAGE, criteria)

    # Then
    assert result is False
