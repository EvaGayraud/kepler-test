import re

from availability.infrastructure.dsl.exceptions import InvalidScenarioException
from availability.infrastructure.dsl.model.scenario_line import ScenarioLine
from availability.infrastructure.dsl.parsers.regex_line_parser import RegexLineParser
from availability.infrastructure.dsl.parsers.scenario_builder import ScenarioBuilder


class CapacityLineParser(RegexLineParser):
    @property
    def _pattern(self) -> re.Pattern[str]:
        return re.compile(rf"cap:\s*(?P<unit>{self._NAME}){self._SLOTS}")

    def _add(self, match: re.Match[str], line: ScenarioLine, builder: ScenarioBuilder) -> None:
        unit = match["unit"]
        if builder.has_capacity(unit):
            raise InvalidScenarioException(line.number, f"capacity of unit {unit} is already defined")
        builder.add_capacity(unit, self._slot_values_codec.decode(match["slots"]))
