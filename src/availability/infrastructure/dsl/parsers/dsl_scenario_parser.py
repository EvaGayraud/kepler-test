import re

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.model.unit_capacity import UnitCapacity
from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_request import (
    ReconstructAvailabilityRequest,
)
from availability.infrastructure.dsl.codecs.digit_slot_values_codec import DigitSlotValuesCodec
from availability.infrastructure.dsl.exceptions import InvalidScenarioException
from availability.infrastructure.dsl.model.availability_expectation import AvailabilityExpectation
from availability.infrastructure.dsl.model.scenario import Scenario


class DslScenarioParser:
    _TIME = r"t(?P<time>[0-9]+)"
    _PROVIDER = r"(?P<provider>[\w.-]+)"
    _MESSAGE = r"(?P<message_id>[\w.-]+)\s*#\s*(?P<version>[0-9]+)"
    _UNIT = r"(?P<unit>[\w.-]+)"
    _SLOTS = r"(?P<slots>[0-9-]+)"

    _CAPACITY_LINE = re.compile(rf"cap\s*:\s*{_UNIT}\s*\|\s*{_SLOTS}")
    _MESSAGE_LINE = re.compile(rf"umm\s+{_TIME}\s*:\s*{_PROVIDER}\s*,\s*{_MESSAGE}\s*\+\s*{_UNIT}\s*\|\s*{_SLOTS}")
    _EXPECTATION_LINE = re.compile(rf"ava\s+{_TIME}\s*:\s*{_PROVIDER}\s*,\s*{_UNIT}\s*\|\s*{_SLOTS}")

    def __init__(self, slot_values_codec: DigitSlotValuesCodec) -> None:
        self._slot_values_codec = slot_values_codec

    def parse(self, text: str) -> Scenario:
        capacities: dict[str, UnitCapacity] = {}
        messages: list[OutageMessage] = []
        expectations: list[AvailabilityExpectation] = []

        for number, raw_line in enumerate(text.splitlines(), start=1):
            line = raw_line.strip()
            if not line:
                continue
            if match := self._CAPACITY_LINE.fullmatch(line):
                capacity = self._build_capacity(match)
                if capacity.unit in capacities:
                    raise InvalidScenarioException(number, f"capacity of unit {capacity.unit} is already defined")
                capacities[capacity.unit] = capacity
            elif match := self._MESSAGE_LINE.fullmatch(line):
                messages.append(self._build_message(match))
            elif match := self._EXPECTATION_LINE.fullmatch(line):
                expectations.append(self._build_expectation(match, number))
            else:
                raise InvalidScenarioException(number, f"cannot parse {line!r}")

        return Scenario(
            capacities=tuple(capacities.values()), messages=tuple(messages), expectations=tuple(expectations)
        )

    def _build_capacity(self, match: re.Match[str]) -> UnitCapacity:
        return UnitCapacity(unit=match["unit"], capacity_by_slot=self._slot_values_codec.decode(match["slots"]))

    def _build_message(self, match: re.Match[str]) -> OutageMessage:
        return OutageMessage(
            provider=match["provider"],
            unit=match["unit"],
            message_id=match["message_id"],
            version=int(match["version"]),
            published_at=int(match["time"]),
            unavailable_by_slot=self._slot_values_codec.decode(match["slots"]),
        )

    def _build_expectation(self, match: re.Match[str], line_number: int) -> AvailabilityExpectation:
        return AvailabilityExpectation(
            line_number=line_number,
            request=ReconstructAvailabilityRequest(
                provider=match["provider"], unit=match["unit"], known_at=int(match["time"])
            ),
            expected_by_slot=self._slot_values_codec.decode(match["slots"]),
        )
