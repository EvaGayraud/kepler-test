from abc import ABC, abstractmethod

from availability.domain.availability.use_cases.reconstruct_availability.filters.list_outage_message_filter import (
    ListOutageMessageFilter,
)
from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage


class OutageMessageRepository(ABC):
    @abstractmethod
    def list(self, message_filter: ListOutageMessageFilter) -> list[OutageMessage]: ...
