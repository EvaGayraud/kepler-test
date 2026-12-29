import re

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.model.reconstruct_availability_request import (
    ReconstructAvailabilityRequest,
)
from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues
from availability.infrastructure.dsl.exceptions import InvalidScenarioException
from availability.infrastructure.dsl.scenario import AvailabilityExpectation, Scenario
from availability.infrastructure.dsl.slot_values_codec import decode_slot_values

_NAME = r"[\w.-]+"
_TIME = r"t(?P<time>[0-9]+)"
_SLOTS = r"\s*\|\s*(?P<slots>[0-9-]+)"

_CAPACITY_LINE = re.compile(rf"cap:\s*(?P<unit>{_NAME}){_SLOTS}")
_MESSAGE_LINE = re.compile(
    rf"umm\s+{_TIME}:\s*(?P<provider>{_NAME})\s*,"
    rf"\s*(?P<message_id>{_NAME})#(?P<version>[0-9]+)\+(?P<unit>{_NAME}){_SLOTS}"
)
_AVAILABILITY_LINE = re.compile(rf"ava\s+{_TIME}:\s*(?P<provider>{_NAME})\s*,\s*(?P<unit>{_NAME}){_SLOTS}")


def parse_scenario(text: str) -> Scenario:
    capacities: dict[str, SlotValues] = {}
    messages: list[OutageMessage] = []
    expectations: list[AvailabilityExpectation] = []

    for line_number, raw_line in enumerate(text.splitlines(), start=1):
        line = raw_line.strip()
        if not line:
            continue
        if match := _CAPACITY_LINE.fullmatch(line):
            if match["unit"] in capacities:
                raise InvalidScenarioException(line_number, f"capacity of unit {match['unit']} is already defined")
            capacities[match["unit"]] = decode_slot_values(match["slots"])
        elif match := _MESSAGE_LINE.fullmatch(line):
            messages.append(_to_message(match))
        elif match := _AVAILABILITY_LINE.fullmatch(line):
            expectations.append(_to_expectation(match, line_number))
        else:
            raise InvalidScenarioException(line_number, f"cannot parse {line!r}")

    return Scenario(capacities=capacities, messages=tuple(messages), expectations=tuple(expectations))


def _to_message(match: re.Match[str]) -> OutageMessage:
    return OutageMessage(
        provider=match["provider"],
        unit=match["unit"],
        message_id=match["message_id"],
        version=int(match["version"]),
        published_at=int(match["time"]),
        unavailable_by_slot=decode_slot_values(match["slots"]),
    )


def _to_expectation(match: re.Match[str], line_number: int) -> AvailabilityExpectation:
    return AvailabilityExpectation(
        line_number=line_number,
        request=ReconstructAvailabilityRequest(
            provider=match["provider"], unit=match["unit"], as_of=int(match["time"])
        ),
        expected_by_slot=decode_slot_values(match["slots"]),
    )
