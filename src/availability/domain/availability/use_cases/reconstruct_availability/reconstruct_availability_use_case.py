from availability.domain.availability.use_cases.reconstruct_availability.exceptions import (
    SlotCountMismatchException,
    UnknownUnitCapacityException,
)
from availability.domain.availability.use_cases.reconstruct_availability.filters.list_outage_message_filter import (
    ListOutageMessageFilter,
)
from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues
from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_request import (
    ReconstructAvailabilityRequest,
)
from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_response import (
    ReconstructAvailabilityResponse,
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
    ) -> None:
        self._capacity_repository = capacity_repository
        self._outage_message_repository = outage_message_repository

    def execute(self, request: ReconstructAvailabilityRequest) -> ReconstructAvailabilityResponse:
        capacity_by_slot = self._retrieve_capacity(request.unit)
        messages = self._outage_message_repository.list(
            ListOutageMessageFilter(provider=request.provider, unit=request.unit, published_until=request.as_of)
        )
        active_messages = self._keep_latest_versions(messages)
        self._check_slot_counts(active_messages, expected=len(capacity_by_slot))

        return ReconstructAvailabilityResponse(
            availability_by_slot=tuple(
                self._compute_availability(capacity, self._resolve_unavailability(active_messages, slot))
                for slot, capacity in enumerate(capacity_by_slot)
            )
        )

    def _retrieve_capacity(self, unit: str) -> SlotValues:
        capacity_by_slot = self._capacity_repository.retrieve(unit)
        if capacity_by_slot is None:
            raise UnknownUnitCapacityException(f"No capacity known for unit {unit}")
        return capacity_by_slot

    @staticmethod
    def _keep_latest_versions(messages: list[OutageMessage]) -> list[OutageMessage]:
        latest: dict[str, tuple[int, int]] = {}
        for message in messages:
            revision = (message.version, message.published_at)
            latest[message.message_id] = max(revision, latest.get(message.message_id, revision))
        return [
            message for message in messages if (message.version, message.published_at) == latest[message.message_id]
        ]

    @staticmethod
    def _check_slot_counts(messages: list[OutageMessage], expected: int) -> None:
        for message in messages:
            actual = len(message.unavailable_by_slot)
            if actual != expected:
                raise SlotCountMismatchException(
                    f"Message {message.message_id}#{message.version} has {actual} slots, "
                    f"but the capacity of unit {message.unit} has {expected}"
                )

    @staticmethod
    def _resolve_unavailability(messages: list[OutageMessage], slot: int) -> int:
        candidates = [
            (message.published_at, unavailable)
            for message in messages
            if (unavailable := message.unavailable_by_slot[slot]) is not None
        ]
        if not candidates:
            return 0
        _, unavailable = max(candidates)
        return unavailable

    @staticmethod
    def _compute_availability(capacity: int | None, unavailable: int) -> int | None:
        if capacity is None:
            return None
        return max(capacity - unavailable, 0)
