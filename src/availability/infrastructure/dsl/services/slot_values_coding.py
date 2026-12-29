from abc import ABC, abstractmethod

from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues


class SlotValuesCoding(ABC):
    @abstractmethod
    def decode(self, text: str) -> SlotValues: ...

    @abstractmethod
    def encode(self, values: SlotValues) -> str: ...
