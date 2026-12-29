from abc import ABC, abstractmethod

from availability.infrastructure.dsl.model.scenario import Scenario


class ScenarioEvaluation(ABC):
    @abstractmethod
    def evaluate(self, scenario: Scenario) -> list[str]: ...
