from abc import ABC, abstractmethod

from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues
from availability.infrastructure.dsl.model.availability_expectation import AvailabilityExpectation


class FailureFormatting(ABC):
    @abstractmethod
    def format(self, expectation: AvailabilityExpectation, actual_by_slot: SlotValues) -> str: ...
