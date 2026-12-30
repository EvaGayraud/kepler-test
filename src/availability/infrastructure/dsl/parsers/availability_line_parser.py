import re

from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_request import (
    ReconstructAvailabilityRequest,
)
from availability.infrastructure.dsl.model.availability_expectation import AvailabilityExpectation
from availability.infrastructure.dsl.model.scenario_line import ScenarioLine
from availability.infrastructure.dsl.parsers.regex_line_parser import RegexLineParser
from availability.infrastructure.dsl.parsers.scenario_builder import ScenarioBuilder


class AvailabilityLineParser(RegexLineParser):
    @property
    def _pattern(self) -> re.Pattern[str]:
        return re.compile(
            rf"ava\s+{self._TIME}\s*:\s*(?P<provider>{self._NAME})\s*,\s*(?P<unit>{self._NAME}){self._SLOTS}"
        )

    def _add(self, match: re.Match[str], line: ScenarioLine, builder: ScenarioBuilder) -> None:
        builder.add_expectation(
            AvailabilityExpectation(
                line_number=line.number,
                request=ReconstructAvailabilityRequest(
                    provider=match["provider"], unit=match["unit"], known_at=int(match["time"])
                ),
                expected_by_slot=self._slot_values_codec.decode(match["slots"]),
            )
        )
