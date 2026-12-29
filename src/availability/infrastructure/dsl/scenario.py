from pydantic import BaseModel, ConfigDict

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.model.reconstruct_availability_request import (
    ReconstructAvailabilityRequest,
)
from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues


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
