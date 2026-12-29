from collections import defaultdict
from collections.abc import Iterable

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.services.outage_message_repository import (
    OutageMessageRepository,
)


class InMemoryOutageMessageRepository(OutageMessageRepository):
    def __init__(self, messages: Iterable[OutageMessage]) -> None:
        self._messages: defaultdict[tuple[str, str], list[OutageMessage]] = defaultdict(list)
        for message in messages:
            self._messages[message.provider, message.unit].append(message)

    def list_published_until(self, provider: str, unit: str, as_of: int) -> list[OutageMessage]:
        return [message for message in self._messages.get((provider, unit), []) if message.published_at <= as_of]
