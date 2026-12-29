from abc import ABC, abstractmethod

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.infrastructure.persistence.in_memory.criteria.outage_message_criteria import OutageMessageCriteria


class OutageMessageSpecification(ABC):
    @abstractmethod
    def is_supported_by(self, criteria: OutageMessageCriteria) -> bool: ...

    @abstractmethod
    def is_satisfied_by(self, message: OutageMessage, criteria: OutageMessageCriteria) -> bool: ...
