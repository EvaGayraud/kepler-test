from pydantic import BaseModel, ConfigDict

from availability.domain.availability.use_cases.reconstruct_availability.model import (
    OutageMessage,
    ReconstructAvailabilityRequest,
    SlotValues,
)


class AvailabilityExpectation(BaseModel):
    model_config = ConfigDict(frozen=True)

    line_number: int
    request: ReconstructAvailabilityRequest
    expected_by_slot: SlotValues


class Scenario(BaseModel):
    model_config = ConfigDict(frozen=True)

    capacities: dict[str, SlotValues]
    messages: tuple[OutageMessage, ...]
    expectations: tuple[AvailabilityExpectation, ...]
