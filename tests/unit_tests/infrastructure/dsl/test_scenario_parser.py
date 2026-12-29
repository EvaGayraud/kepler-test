import pytest

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.model.reconstruct_availability_request import (
    ReconstructAvailabilityRequest,
)
from availability.infrastructure.dsl.exceptions import InvalidScenarioException
from availability.infrastructure.dsl.scenario import AvailabilityExpectation
from availability.infrastructure.dsl.scenario_parser import parse_scenario


def test_that_parse_scenario_with_all_line_kinds_successful() -> None:
    scenario = parse_scenario(
        """
        cap: prod_a                                  | 9-

        umm t12: edf, 05470_EDF_T_00300012#10+prod_a | 1-
        ava t13: edf, prod_a                         | 8-
        """
    )

    assert scenario.capacities == {"prod_a": (9, None)}
    assert scenario.messages == (
        OutageMessage(
            provider="edf",
            unit="prod_a",
            message_id="05470_EDF_T_00300012",
            version=10,
            published_at=12,
            unavailable_by_slot=(1, None),
        ),
    )
    assert scenario.expectations == (
        AvailabilityExpectation(
            line_number=5,
            request=ReconstructAvailabilityRequest(provider="edf", unit="prod_a", as_of=13),
            expected_by_slot=(8, None),
        ),
    )


def test_that_parse_scenario_without_line_successful() -> None:
    scenario = parse_scenario("\n  \n")

    assert (scenario.capacities, scenario.messages, scenario.expectations) == ({}, (), ())


@pytest.mark.parametrize(
    "line",
    [
        pytest.param("foo: prod_a | 9", id="unknown_kind"),
        pytest.param("cap: prod_a 9", id="missing_separator"),
        pytest.param("cap: prod_a |", id="missing_slots"),
        pytest.param("cap: prod_a | 9x", id="invalid_slot"),
        pytest.param("umm t1: edf, foo+prod_a | 1", id="missing_version"),
        pytest.param("umm t1: edf, foo#1 | 1", id="missing_unit"),
        pytest.param("umm: edf, foo#1+prod_a | 1", id="missing_message_time"),
        pytest.param("ava t1: prod_a | 9", id="missing_provider"),
    ],
)
def test_that_parse_scenario_with_malformed_line_failed(line: str) -> None:
    with pytest.raises(InvalidScenarioException, match="line 2: cannot parse"):
        parse_scenario(f"\n{line}")


def test_that_parse_scenario_with_duplicate_capacity_failed() -> None:
    with pytest.raises(InvalidScenarioException, match="line 2: capacity of unit prod_a is already defined"):
        parse_scenario("cap: prod_a | 9\ncap: prod_a | 8")
