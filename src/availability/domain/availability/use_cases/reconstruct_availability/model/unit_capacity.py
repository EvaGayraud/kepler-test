from pydantic import BaseModel, ConfigDict

from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues


class UnitCapacity(BaseModel):
    model_config = ConfigDict(frozen=True)

    unit: str
    capacity_by_slot: SlotValues
