import re

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.model.unit_capacity import UnitCapacity
from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_request import (
    ReconstructAvailabilityRequest,
)
from availability.infrastructure.dsl.codecs.slot_values_codec import decode_slot_values
from availability.infrastructure.dsl.exceptions import InvalidScenarioException
from availability.infrastructure.dsl.model.availability_expectation import AvailabilityExpectation
from availability.infrastructure.dsl.model.scenario import Scenario

SPACES_AROUND_SEPARATORS = re.compile(r"\s*([:,#+|])\s*")

CAPACITY_LINE = re.compile(r"cap:(?P<unit>[\w.-]+)\|(?P<slots>[0-9-]+)")
MESSAGE_LINE = re.compile(
    r"umm\s+t(?P<time>[0-9]+):(?P<provider>[\w.-]+),"
    r"(?P<message_id>[\w.-]+)#(?P<version>[0-9]+)\+(?P<unit>[\w.-]+)\|(?P<slots>[0-9-]+)"
)
EXPECTATION_LINE = re.compile(r"ava\s+t(?P<time>[0-9]+):(?P<provider>[\w.-]+),(?P<unit>[\w.-]+)\|(?P<slots>[0-9-]+)")


def parse_scenario(text: str) -> Scenario:
    capacities: dict[str, UnitCapacity] = {}
    messages: list[OutageMessage] = []
    expectations: list[AvailabilityExpectation] = []

    for number, raw_line in enumerate(text.strip().splitlines(), start=1):
        line = SPACES_AROUND_SEPARATORS.sub(r"\1", raw_line.strip())
        if not line:
            continue
        if match := CAPACITY_LINE.fullmatch(line):
            unit = match["unit"]
            if unit in capacities:
                raise InvalidScenarioException(number, f"capacity of unit {unit} is already defined")
            capacities[unit] = UnitCapacity(unit=unit, capacity_by_slot=decode_slot_values(match["slots"]))
        elif match := MESSAGE_LINE.fullmatch(line):
            messages.append(
                OutageMessage(
                    provider=match["provider"],
                    unit=match["unit"],
                    message_id=match["message_id"],
                    version=int(match["version"]),
                    published_at=int(match["time"]),
                    unavailable_by_slot=decode_slot_values(match["slots"]),
                )
            )
        elif match := EXPECTATION_LINE.fullmatch(line):
            expectations.append(
                AvailabilityExpectation(
                    line_number=number,
                    request=ReconstructAvailabilityRequest(
                        provider=match["provider"], unit=match["unit"], logical_time=int(match["time"])
                    ),
                    expected_by_slot=decode_slot_values(match["slots"]),
                )
            )
        else:
            raise InvalidScenarioException(number, f"cannot parse {raw_line.strip()!r}")

    return Scenario(capacities=tuple(capacities.values()), messages=tuple(messages), expectations=tuple(expectations))
