import pytest

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.infrastructure.persistence.in_memory.criteria.outage_message_criteria import OutageMessageCriteria
from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_max_published_at_specification import (
    InMemoryOutageMessageMaxPublishedAtSpecification,
)

MESSAGE = OutageMessage(
    provider="edf", unit="prod_a", message_id="foo", version=1, published_at=2, unavailable_by_slot=(1,)
)


@pytest.fixture
def sut() -> InMemoryOutageMessageMaxPublishedAtSpecification:
    return InMemoryOutageMessageMaxPublishedAtSpecification()


def test_that_in_memory_outage_message_max_published_at_specification_is_supported_by_with_field_successful(
    sut: InMemoryOutageMessageMaxPublishedAtSpecification,
) -> None:
    assert sut.is_supported_by(OutageMessageCriteria(max_published_at=2))


def test_that_in_memory_outage_message_max_published_at_specification_is_supported_by_without_field_successful(
    sut: InMemoryOutageMessageMaxPublishedAtSpecification,
) -> None:
    assert not sut.is_supported_by(OutageMessageCriteria())


def test_that_in_memory_outage_message_max_published_at_specification_is_satisfied_by_with_matching_message_successful(
    sut: InMemoryOutageMessageMaxPublishedAtSpecification,
) -> None:
    assert sut.is_satisfied_by(MESSAGE, OutageMessageCriteria(max_published_at=2))


def test_that_in_memory_outage_message_max_published_at_specification_is_satisfied_by_with_other_message_successful(
    sut: InMemoryOutageMessageMaxPublishedAtSpecification,
) -> None:
    assert not sut.is_satisfied_by(MESSAGE, OutageMessageCriteria(max_published_at=1))
