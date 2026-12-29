from dishka import Provider, Scope, provide

from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_provider_specification import (
    InMemoryOutageMessageProviderSpecification,
)
from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_published_until_specification import (
    InMemoryOutageMessagePublishedUntilSpecification,
)
from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_specification_composite import (
    InMemoryOutageMessageSpecificationComposite,
)
from availability.infrastructure.persistence.in_memory.specifications.outage_message.in_memory_outage_message_unit_specification import (
    InMemoryOutageMessageUnitSpecification,
)
from availability.infrastructure.persistence.in_memory.specifications.outage_message.services.outage_message_specification_composition import (
    OutageMessageSpecificationComposition,
)


class PersistenceProvider(Provider):
    @provide(scope=Scope.APP)
    def outage_message_specification_composition(self) -> OutageMessageSpecificationComposition:
        return InMemoryOutageMessageSpecificationComposite(
            [
                InMemoryOutageMessageProviderSpecification(),
                InMemoryOutageMessageUnitSpecification(),
                InMemoryOutageMessagePublishedUntilSpecification(),
            ]
        )
