from collections.abc import Sequence

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.services.unavailability_resolution import (
    UnavailabilityResolution,
)


class LatestPublicationUnavailabilityResolver(UnavailabilityResolution):
    def resolve(self, messages: Sequence[OutageMessage], slot: int) -> int:
        candidates = [
            (message.published_at, unavailable)
            for message in messages
            if (unavailable := message.unavailable_by_slot[slot]) is not None
        ]
        if not candidates:
            return 0
        _, unavailable = max(candidates)
        return unavailable
