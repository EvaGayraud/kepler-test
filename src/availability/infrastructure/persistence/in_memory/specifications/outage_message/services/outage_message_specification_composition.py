from abc import ABC, abstractmethod
from collections.abc import Callable

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.infrastructure.persistence.in_memory.criteria.outage_message_criteria import OutageMessageCriteria


class OutageMessageSpecificationComposition(ABC):
    @abstractmethod
    def build_filter(self, criteria: OutageMessageCriteria) -> Callable[[OutageMessage], bool]: ...
