from abc import ABC, abstractmethod

from availability.domain.availability.use_cases.reconstruct_availability.model import OutageMessage


class OutageMessageRepository(ABC):
    @abstractmethod
    def list_published_until(self, provider: str, unit: str, as_of: int) -> list[OutageMessage]: ...
