from collections.abc import Sequence

from availability.infrastructure.dsl.exceptions import InvalidScenarioException
from availability.infrastructure.dsl.model.scenario import Scenario
from availability.infrastructure.dsl.model.scenario_line import ScenarioLine
from availability.infrastructure.dsl.parsers.scenario_builder import ScenarioBuilder
from availability.infrastructure.dsl.services.scenario_line_parsing import ScenarioLineParsing
from availability.infrastructure.dsl.services.scenario_parsing import ScenarioParsing


class DslScenarioParser(ScenarioParsing):
    def __init__(self, line_parsers: Sequence[ScenarioLineParsing]) -> None:
        self._line_parsers = line_parsers

    def parse(self, text: str) -> Scenario:
        builder = ScenarioBuilder()
        for number, raw_line in enumerate(text.splitlines(), start=1):
            line = ScenarioLine(number=number, text=raw_line.strip())
            if line.text:
                self._select_line_parser(line).parse(line, builder)
        return builder.build()

    def _select_line_parser(self, line: ScenarioLine) -> ScenarioLineParsing:
        for line_parser in self._line_parsers:
            if line_parser.is_supported_by(line):
                return line_parser
        raise InvalidScenarioException(line.number, f"cannot parse {line.text!r}")
