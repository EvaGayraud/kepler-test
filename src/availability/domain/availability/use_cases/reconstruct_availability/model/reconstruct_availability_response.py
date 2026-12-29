from pydantic import BaseModel, ConfigDict

from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues


class ReconstructAvailabilityResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    availability_by_slot: SlotValues
