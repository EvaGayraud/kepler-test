import re
from abc import abstractmethod

from availability.infrastructure.dsl.exceptions import InvalidScenarioException
from availability.infrastructure.dsl.model.scenario_line import ScenarioLine
from availability.infrastructure.dsl.parsers.scenario_builder import ScenarioBuilder
from availability.infrastructure.dsl.services.scenario_line_parsing import ScenarioLineParsing
from availability.infrastructure.dsl.services.slot_values_coding import SlotValuesCoding


class RegexLineParser(ScenarioLineParsing):
    _NAME = r"[\w.-]+"
    _TIME = r"t(?P<time>[0-9]+)"
    _SLOTS = r"\s*\|\s*(?P<slots>[0-9-]+)"

    def __init__(self, slot_values_codec: SlotValuesCoding) -> None:
        self._slot_values_codec = slot_values_codec

    @property
    @abstractmethod
    def _pattern(self) -> re.Pattern[str]: ...

    @abstractmethod
    def _add(self, match: re.Match[str], line: ScenarioLine, builder: ScenarioBuilder) -> None: ...

    def is_supported_by(self, line: ScenarioLine) -> bool:
        return self._pattern.fullmatch(line.text) is not None

    def parse(self, line: ScenarioLine, builder: ScenarioBuilder) -> None:
        match = self._pattern.fullmatch(line.text)
        if match is None:
            raise InvalidScenarioException(line.number, f"cannot parse {line.text!r}")
        self._add(match, line, builder)
