from collections.abc import Iterable

from availability.domain.availability.use_cases.reconstruct_availability.filters.list_outage_message_filter import (
    ListOutageMessageFilter,
)
from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.services.outage_message_repository import (
    OutageMessageRepository,
)
from availability.infrastructure.persistence.in_memory.criteria.outage_message_criteria import OutageMessageCriteria
from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_specification_composite import (
    InMemoryOutageMessageSpecificationComposite,
)


class InMemoryOutageMessageRepository(OutageMessageRepository):
    def __init__(
        self,
        messages: Iterable[OutageMessage],
        specification_composite: InMemoryOutageMessageSpecificationComposite,
    ) -> None:
        self._messages = tuple(messages)
        self._specification_composite = specification_composite

    def list(self, message_filter: ListOutageMessageFilter) -> list[OutageMessage]:
        criteria = OutageMessageCriteria(
            provider=message_filter.provider,
            unit=message_filter.unit,
            max_published_at=message_filter.max_published_at,
        )
        matches = self._specification_composite.build_filter(criteria)
        return [message for message in self._messages if matches(message)]
