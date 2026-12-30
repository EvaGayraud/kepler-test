from collections.abc import Iterable

from availability.domain.availability.use_cases.reconstruct_availability.filters.list_outage_message_filter import (
    ListOutageMessageFilter,
)
from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.services.outage_message_repository import (
    OutageMessageRepository,
)


class InMemoryOutageMessageRepository(OutageMessageRepository):
    def __init__(self, messages: Iterable[OutageMessage]) -> None:
        self._messages = tuple(messages)

    def list(self, message_filter: ListOutageMessageFilter) -> list[OutageMessage]:
        return [
            message
            for message in self._messages
            if message.provider == message_filter.provider
            and message.unit == message_filter.unit
            and message.published_at <= message_filter.max_published_at
        ]
