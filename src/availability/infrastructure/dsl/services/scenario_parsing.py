from abc import ABC, abstractmethod

from availability.infrastructure.dsl.model.scenario import Scenario


class ScenarioParsing(ABC):
    @abstractmethod
    def parse(self, text: str) -> Scenario: ...
