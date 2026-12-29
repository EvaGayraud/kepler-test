from abc import ABC, abstractmethod

from availability.infrastructure.dsl.model.scenario_line import ScenarioLine
from availability.infrastructure.dsl.parsers.scenario_builder import ScenarioBuilder


class ScenarioLineParsing(ABC):
    @abstractmethod
    def is_supported_by(self, line: ScenarioLine) -> bool: ...

    @abstractmethod
    def parse(self, line: ScenarioLine, builder: ScenarioBuilder) -> None: ...
