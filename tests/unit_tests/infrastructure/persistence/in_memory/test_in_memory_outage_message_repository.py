import pytest

from availability.domain.availability.use_cases.reconstruct_availability.filters.list_outage_message_filter import (
    ListOutageMessageFilter,
)
from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.infrastructure.persistence.in_memory.in_memory_outage_message_repository import (
    InMemoryOutageMessageRepository,
)
from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_max_published_at_specification import (
    InMemoryOutageMessageMaxPublishedAtSpecification,
)
from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_provider_specification import (
    InMemoryOutageMessageProviderSpecification,
)
from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_specification_composite import (
    InMemoryOutageMessageSpecificationComposite,
)
from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_unit_specification import (
    InMemoryOutageMessageUnitSpecification,
)


def outage(message_id: str, provider: str, unit: str, published_at: int) -> OutageMessage:
    return OutageMessage(
        provider=provider,
        unit=unit,
        message_id=message_id,
        version=1,
        published_at=published_at,
        unavailable_by_slot=(1,),
    )


KEPT = outage("kept", "edf", "prod_a", 2)
OTHERS = [
    outage("provider", "rte", "prod_a", 2),
    outage("unit", "edf", "prod_b", 2),
    outage("late", "edf", "prod_a", 3),
]


@pytest.fixture
def sut() -> InMemoryOutageMessageRepository:
    return InMemoryOutageMessageRepository(
        [KEPT, *OTHERS],
        InMemoryOutageMessageSpecificationComposite(
            [
                InMemoryOutageMessageProviderSpecification(),
                InMemoryOutageMessageUnitSpecification(),
                InMemoryOutageMessageMaxPublishedAtSpecification(),
            ]
        ),
    )


def test_that_in_memory_outage_message_repository_list_with_filter_successful(
    sut: InMemoryOutageMessageRepository,
) -> None:
    # Given
    message_filter = ListOutageMessageFilter(provider="edf", unit="prod_a", max_published_at=2)

    # When
    messages = sut.list(message_filter)

    # Then
    assert messages == [KEPT]


def test_that_in_memory_outage_message_repository_list_without_filter_field_successful(
    sut: InMemoryOutageMessageRepository,
) -> None:
    # Given
    message_filter = ListOutageMessageFilter()

    # When
    messages = sut.list(message_filter)

    # Then
    assert messages == [KEPT, *OTHERS]
