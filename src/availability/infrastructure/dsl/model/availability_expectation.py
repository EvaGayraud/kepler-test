from pydantic import BaseModel, ConfigDict

from availability.domain.availability.use_cases.reconstruct.model.slot_values import SlotValues
from availability.domain.availability.use_cases.reconstruct.reconstruct_availability_request import (
    ReconstructAvailabilityRequest,
)


class AvailabilityExpectation(BaseModel):
    model_config = ConfigDict(frozen=True)

    line_number: int
    request: ReconstructAvailabilityRequest
    expected_by_slot: SlotValues
