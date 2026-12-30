from availability.domain.availability.use_cases.reconstruct_availability.exceptions import UnknownUnitCapacityException
from availability.domain.availability.use_cases.reconstruct_availability.filters.list_outage_message_filter import (
    ListOutageMessageFilter,
)
from availability.domain.availability.use_cases.reconstruct_availability.model.unit_capacity import UnitCapacity
from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_request import (
    ReconstructAvailabilityRequest,
)
from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_response import (
    ReconstructAvailabilityResponse,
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
from availability.domain.availability.use_cases.reconstruct_availability.services.capacity_repository import (
    CapacityRepository,
)
from availability.domain.availability.use_cases.reconstruct_availability.services.outage_message_repository import (
    OutageMessageRepository,
)
from availability.domain.availability.use_cases.reconstruct_availability.services.reconstructing_availability_use_case import (
    ReconstructingAvailabilityUseCase,
)


class ReconstructAvailabilityUseCase(ReconstructingAvailabilityUseCase):
    def __init__(
        self,
        capacity_repository: CapacityRepository,
        outage_message_repository: OutageMessageRepository,
        active_message_selector: LatestVersionMessageSelector,
        slot_count_validator: SlotCountValidator,
        unavailability_resolver: LatestPublicationUnavailabilityResolver,
    ) -> None:
        self._capacity_repository = capacity_repository
        self._outage_message_repository = outage_message_repository
        self._active_message_selector = active_message_selector
        self._slot_count_validator = slot_count_validator
        self._unavailability_resolver = unavailability_resolver

    def execute(self, request: ReconstructAvailabilityRequest) -> ReconstructAvailabilityResponse:
        unit_capacity = self._retrieve_capacity(request.unit)
        messages = self._outage_message_repository.list(
            ListOutageMessageFilter(provider=request.provider, unit=request.unit, max_published_at=request.known_at)
        )
        active_messages = self._active_message_selector.select(messages)
        self._slot_count_validator.validate(unit_capacity, active_messages)

        return ReconstructAvailabilityResponse(
            availability_by_slot=tuple(
                self._compute_availability(capacity, self._unavailability_resolver.resolve(active_messages, slot))
                for slot, capacity in enumerate(unit_capacity.capacity_by_slot)
            )
        )

    def _retrieve_capacity(self, unit: str) -> UnitCapacity:
        unit_capacity = self._capacity_repository.retrieve(unit)
        if unit_capacity is None:
            raise UnknownUnitCapacityException(f"No capacity known for unit {unit}")
        return unit_capacity

    def _compute_availability(self, capacity: int | None, unavailable: int) -> int | None:
        if capacity is None:
            return None
        return max(capacity - unavailable, 0)
