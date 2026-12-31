from pydantic import BaseModel, ConfigDict

from availability.domain.availability.use_cases.reconstruct.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct.model.unit_capacity import UnitCapacity
from availability.infrastructure.dsl.model.availability_expectation import AvailabilityExpectation


class Scenario(BaseModel):
    model_config = ConfigDict(frozen=True)

    capacities: tuple[UnitCapacity, ...]
    messages: tuple[OutageMessage, ...]
    expectations: tuple[AvailabilityExpectation, ...]
