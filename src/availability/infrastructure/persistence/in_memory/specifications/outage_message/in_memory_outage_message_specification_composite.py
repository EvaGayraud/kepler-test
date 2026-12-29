from collections.abc import Callable, Sequence

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.infrastructure.persistence.in_memory.criteria.outage_message_criteria import OutageMessageCriteria
from availability.infrastructure.persistence.in_memory.specifications.outage_message.services.outage_message_specification import (
    OutageMessageSpecification,
)
from availability.infrastructure.persistence.in_memory.specifications.outage_message.services.outage_message_specification_composition import (
    OutageMessageSpecificationComposition,
)


class InMemoryOutageMessageSpecificationComposite(OutageMessageSpecificationComposition):
    def __init__(self, specifications: Sequence[OutageMessageSpecification]) -> None:
        self._specifications = specifications

    def build_filter(self, criteria: OutageMessageCriteria) -> Callable[[OutageMessage], bool]:
        supported = [specification for specification in self._specifications if specification.is_supported_by(criteria)]
        return lambda message: all(specification.is_satisfied_by(message, criteria) for specification in supported)
