from pydantic import BaseModel, ConfigDict, NonNegativeInt

type SlotValues = tuple[NonNegativeInt | None, ...]


class OutageMessage(BaseModel):
    model_config = ConfigDict(frozen=True)

    provider: str
    unit: str
    message_id: str
    version: int
    published_at: int
    unavailable_by_slot: SlotValues


class ReconstructAvailabilityRequest(BaseModel):
    model_config = ConfigDict(frozen=True)

    provider: str
    unit: str
    as_of: int


class ReconstructAvailabilityResponse(BaseModel):
    model_config = ConfigDict(frozen=True)

    availability_by_slot: SlotValues
