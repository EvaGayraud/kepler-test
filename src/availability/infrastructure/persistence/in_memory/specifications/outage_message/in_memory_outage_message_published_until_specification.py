from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.infrastructure.persistence.in_memory.criteria.outage_message_criteria import OutageMessageCriteria
from availability.infrastructure.persistence.in_memory.specifications.outage_message.services.outage_message_specification import (
    OutageMessageSpecification,
)


class InMemoryOutageMessagePublishedUntilSpecification(OutageMessageSpecification):
    def is_supported_by(self, criteria: OutageMessageCriteria) -> bool:
        return criteria.published_until is not None

    def is_satisfied_by(self, message: OutageMessage, criteria: OutageMessageCriteria) -> bool:
        return criteria.published_until is not None and message.published_at <= criteria.published_until
