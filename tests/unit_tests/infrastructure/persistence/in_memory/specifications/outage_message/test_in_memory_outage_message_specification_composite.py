import pytest

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.infrastructure.persistence.in_memory.criteria.outage_message_criteria import OutageMessageCriteria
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


@pytest.fixture
def sut() -> InMemoryOutageMessageSpecificationComposite:
    return InMemoryOutageMessageSpecificationComposite(
        [
            InMemoryOutageMessageProviderSpecification(),
            InMemoryOutageMessageUnitSpecification(),
            InMemoryOutageMessageMaxPublishedAtSpecification(),
        ]
    )


@pytest.mark.parametrize(
    ("criteria", "expected"),
    [
        pytest.param(OutageMessageCriteria(), True, id="empty_criteria"),
        pytest.param(OutageMessageCriteria(provider="edf", unit="prod_a", max_published_at=2), True, id="all_match"),
        pytest.param(OutageMessageCriteria(provider="rte", unit="prod_a", max_published_at=2), False, id="provider"),
        pytest.param(OutageMessageCriteria(provider="edf", unit="prod_b", max_published_at=2), False, id="unit"),
        pytest.param(OutageMessageCriteria(provider="edf", unit="prod_a", max_published_at=1), False, id="published"),
    ],
)
def test_that_in_memory_outage_message_specification_composite_build_filter_with_criteria_successful(
    sut: InMemoryOutageMessageSpecificationComposite, criteria: OutageMessageCriteria, expected: bool
) -> None:
    # Given
    message = OutageMessage(
        provider="edf", unit="prod_a", message_id="foo", version=1, published_at=2, unavailable_by_slot=(1,)
    )

    # When
    matches = sut.build_filter(criteria)

    # Then
    assert matches(message) is expected
