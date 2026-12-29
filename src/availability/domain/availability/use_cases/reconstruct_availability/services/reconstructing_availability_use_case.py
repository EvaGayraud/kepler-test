from abc import ABC, abstractmethod

from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_request import (
    ReconstructAvailabilityRequest,
)
from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_response import (
    ReconstructAvailabilityResponse,
)


class ReconstructingAvailabilityUseCase(ABC):
    @abstractmethod
    def execute(self, request: ReconstructAvailabilityRequest) -> ReconstructAvailabilityResponse: ...
