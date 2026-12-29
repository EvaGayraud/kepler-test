from collections.abc import Sequence

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.services.active_message_selection import (
    ActiveMessageSelection,
)


class LatestVersionMessageSelector(ActiveMessageSelection):
    def select(self, messages: Sequence[OutageMessage]) -> list[OutageMessage]:
        latest: dict[str, tuple[int, int]] = {}
        for message in messages:
            revision = self._get_revision(message)
            latest[message.message_id] = max(revision, latest.get(message.message_id, revision))
        return [message for message in messages if self._get_revision(message) == latest[message.message_id]]

    def _get_revision(self, message: OutageMessage) -> tuple[int, int]:
        return message.version, message.published_at
