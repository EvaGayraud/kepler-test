from pydantic import BaseModel, ConfigDict, NonNegativeInt

from availability.domain.availability.use_cases.reconstruct.model.slot_values import SlotValues


class OutageMessage(BaseModel):
    model_config = ConfigDict(frozen=True)

    provider: str
    unit: str
    message_id: str
    version: NonNegativeInt
    published_at: NonNegativeInt
    unavailable_by_slot: SlotValues
