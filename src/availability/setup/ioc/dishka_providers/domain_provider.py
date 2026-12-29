from dishka import Provider, Scope, provide

from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_use_case import (
    ReconstructAvailabilityUseCase,
)
from availability.domain.availability.use_cases.reconstruct_availability.rules.latest_publication_unavailability_resolver import (
    LatestPublicationUnavailabilityResolver,
)
from availability.domain.availability.use_cases.reconstruct_availability.rules.latest_version_message_selector import (
    LatestVersionMessageSelector,
)
from availability.domain.availability.use_cases.reconstruct_availability.rules.slot_count_validator import (
    SlotCountValidator,
)
from availability.domain.availability.use_cases.reconstruct_availability.services.active_message_selection import (
    ActiveMessageSelection,
)
from availability.domain.availability.use_cases.reconstruct_availability.services.capacity_repository import (
    CapacityRepository,
)
from availability.domain.availability.use_cases.reconstruct_availability.services.outage_message_repository import (
    OutageMessageRepository,
)
from availability.domain.availability.use_cases.reconstruct_availability.services.reconstructing_availability_use_case import (
    ReconstructingAvailabilityUseCase,
)
from availability.domain.availability.use_cases.reconstruct_availability.services.slot_count_validation import (
    SlotCountValidation,
)
from availability.domain.availability.use_cases.reconstruct_availability.services.unavailability_resolution import (
    UnavailabilityResolution,
)
from availability.infrastructure.dsl.model.scenario import Scenario
from availability.infrastructure.persistence.in_memory.in_memory_capacity_repository import InMemoryCapacityRepository
from availability.infrastructure.persistence.in_memory.in_memory_outage_message_repository import (
    InMemoryOutageMessageRepository,
)
from availability.infrastructure.persistence.in_memory.specifications.outage_message.services.outage_message_specification_composition import (
    OutageMessageSpecificationComposition,
)


class DomainProvider(Provider):
    active_message_selector = provide(LatestVersionMessageSelector, provides=ActiveMessageSelection, scope=Scope.APP)
    slot_count_validator = provide(SlotCountValidator, provides=SlotCountValidation, scope=Scope.APP)
    unavailability_resolver = provide(
        LatestPublicationUnavailabilityResolver, provides=UnavailabilityResolution, scope=Scope.APP
    )
    reconstruct_availability_use_case = provide(
        ReconstructAvailabilityUseCase, provides=ReconstructingAvailabilityUseCase, scope=Scope.REQUEST
    )

    @provide(scope=Scope.REQUEST)
    def capacity_repository(self, scenario: Scenario) -> CapacityRepository:
        return InMemoryCapacityRepository(scenario.capacities)

    @provide(scope=Scope.REQUEST)
    def outage_message_repository(
        self, scenario: Scenario, specification_composition: OutageMessageSpecificationComposition
    ) -> OutageMessageRepository:
        return InMemoryOutageMessageRepository(scenario.messages, specification_composition)
