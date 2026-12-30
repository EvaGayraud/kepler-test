from unittest.mock import Mock

from availability.domain.availability.use_cases.reconstruct_availability.filters.list_outage_message_filter import (
    ListOutageMessageFilter,
)
from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.infrastructure.persistence.in_memory.criteria.outage_message_criteria import OutageMessageCriteria
from availability.infrastructure.persistence.in_memory.in_memory_outage_message_repository import (
    InMemoryOutageMessageRepository,
)
from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_specification_composite import (
    InMemoryOutageMessageSpecificationComposite,
)


def test_that_in_memory_outage_message_repository_list_with_filter_successful() -> None:
    kept, rejected = (
        OutageMessage(
            provider="edf", unit="prod_a", message_id=name, version=1, published_at=1, unavailable_by_slot=(1,)
        )
        for name in ("foo", "bar")
    )
    specification_composite = Mock(spec=InMemoryOutageMessageSpecificationComposite)
    specification_composite.build_filter.return_value = lambda message: message.message_id == "foo"
    sut = InMemoryOutageMessageRepository([kept, rejected], specification_composite)

    messages = sut.list(ListOutageMessageFilter(provider="edf", unit="prod_a", max_published_at=2))

    assert messages == [kept]
    specification_composite.build_filter.assert_called_once_with(
        OutageMessageCriteria(provider="edf", unit="prod_a", max_published_at=2)
    )
