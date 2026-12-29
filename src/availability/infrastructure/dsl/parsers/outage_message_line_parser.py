import re

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.infrastructure.dsl.model.scenario_line import ScenarioLine
from availability.infrastructure.dsl.parsers.regex_line_parser import RegexLineParser
from availability.infrastructure.dsl.parsers.scenario_builder import ScenarioBuilder


class OutageMessageLineParser(RegexLineParser):
    @property
    def _pattern(self) -> re.Pattern[str]:
        return re.compile(
            rf"umm\s+{self._TIME}\s*:\s*(?P<provider>{self._NAME})\s*,"
            rf"\s*(?P<message_id>{self._NAME})\s*#\s*(?P<version>[0-9]+)"
            rf"\s*\+\s*(?P<unit>{self._NAME}){self._SLOTS}"
        )

    def _add(self, match: re.Match[str], line: ScenarioLine, builder: ScenarioBuilder) -> None:
        builder.add_message(
            OutageMessage(
                provider=match["provider"],
                unit=match["unit"],
                message_id=match["message_id"],
                version=int(match["version"]),
                published_at=int(match["time"]),
                unavailable_by_slot=self._slot_values_codec.decode(match["slots"]),
            )
        )
