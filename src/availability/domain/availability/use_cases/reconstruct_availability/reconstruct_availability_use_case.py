from collections.abc import Sequence

from availability.domain.availability.use_cases.reconstruct_availability.exceptions import (
    SlotCountMismatchException,
    UnknownUnitCapacityException,
)
from availability.domain.availability.use_cases.reconstruct_availability.filters.list_outage_message_filter import (
    ListOutageMessageFilter,
)
from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.model.unit_capacity import UnitCapacity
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
        unit_capacity = self._retrieve_capacity(request.unit)
        messages = self._outage_message_repository.list(
            ListOutageMessageFilter(provider=request.provider, unit=request.unit, max_published_at=request.known_at)
        )
        active_messages = self._select_latest_versions(messages)
        self._validate_slot_counts(unit_capacity, active_messages)

        return ReconstructAvailabilityResponse(
            availability_by_slot=tuple(
                self._compute_availability(capacity, self._resolve_unavailability(active_messages, slot))
                for slot, capacity in enumerate(unit_capacity.capacity_by_slot)
            )
        )

    def _retrieve_capacity(self, unit: str) -> UnitCapacity:
        unit_capacity = self._capacity_repository.retrieve(unit)
        if unit_capacity is None:
            raise UnknownUnitCapacityException(f"No capacity known for unit {unit}")
        return unit_capacity

    def _select_latest_versions(self, messages: Sequence[OutageMessage]) -> list[OutageMessage]:
        latest: dict[str, tuple[int, int]] = {}
        for message in messages:
            revision = self._get_revision(message)
            latest[message.message_id] = max(revision, latest.get(message.message_id, revision))
        return [message for message in messages if self._get_revision(message) == latest[message.message_id]]

    def _get_revision(self, message: OutageMessage) -> tuple[int, int]:
        return message.version, message.published_at

    def _validate_slot_counts(self, unit_capacity: UnitCapacity, messages: Sequence[OutageMessage]) -> None:
        expected = len(unit_capacity.capacity_by_slot)
        for message in messages:
            actual = len(message.unavailable_by_slot)
            if actual != expected:
                raise SlotCountMismatchException(
                    f"Message {message.message_id}#{message.version} has {actual} slots, "
                    f"but the capacity of unit {unit_capacity.unit} has {expected}"
                )

    def _resolve_unavailability(self, messages: Sequence[OutageMessage], slot: int) -> int:
        candidates = [
            (message.published_at, unavailable)
            for message in messages
            if (unavailable := message.unavailable_by_slot[slot]) is not None
        ]
        if not candidates:
            return 0
        _, unavailable = max(candidates)
        return unavailable

    def _compute_availability(self, capacity: int | None, unavailable: int) -> int | None:
        if capacity is None:
            return None
        return max(capacity - unavailable, 0)
