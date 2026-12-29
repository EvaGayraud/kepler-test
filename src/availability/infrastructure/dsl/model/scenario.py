from pydantic import BaseModel, ConfigDict

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues
from availability.infrastructure.dsl.model.availability_expectation import AvailabilityExpectation


class Scenario(BaseModel):
    model_config = ConfigDict(frozen=True)

    capacities: dict[str, SlotValues]
    messages: tuple[OutageMessage, ...]
    expectations: tuple[AvailabilityExpectation, ...]
