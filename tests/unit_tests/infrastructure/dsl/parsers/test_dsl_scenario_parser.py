import pytest

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.domain.availability.use_cases.reconstruct_availability.model.unit_capacity import UnitCapacity
from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_request import (
    ReconstructAvailabilityRequest,
)
from availability.infrastructure.dsl.exceptions import InvalidScenarioException
from availability.infrastructure.dsl.model.availability_expectation import AvailabilityExpectation
from availability.infrastructure.dsl.model.scenario import Scenario
from availability.infrastructure.dsl.parsers.dsl_scenario_parser import DslScenarioParser


@pytest.fixture
def sut() -> DslScenarioParser:
    return DslScenarioParser()


@pytest.mark.parametrize("text", ["cap: prod_a | 9-", "cap:prod_a|9-", "cap : prod_a  |  9-"])
def test_that_dsl_scenario_parser_parse_with_capacity_line_successful(sut: DslScenarioParser, text: str) -> None:
    # Given
    expected = (UnitCapacity(unit="prod_a", capacity_by_slot=(9, None)),)

    # When
    scenario = sut.parse(text)

    # Then
    assert scenario.capacities == expected


@pytest.mark.parametrize(
    "text",
    [
        "umm t12: edf, 05470_EDF_T_00300012#10+prod_a | 1-",
        "umm t12:edf,05470_EDF_T_00300012#10+prod_a|1-",
        "umm  t12 : edf , 05470_EDF_T_00300012 # 10 + prod_a  |  1-",
    ],
)
def test_that_dsl_scenario_parser_parse_with_message_line_successful(sut: DslScenarioParser, text: str) -> None:
    # Given
    expected = (
        OutageMessage(
            provider="edf",
            unit="prod_a",
            message_id="05470_EDF_T_00300012",
            version=10,
            published_at=12,
            unavailable_by_slot=(1, None),
        ),
    )

    # When
    scenario = sut.parse(text)

    # Then
    assert scenario.messages == expected


@pytest.mark.parametrize(
    "text", ["ava t13: edf, prod_a | 8-", "ava t13:edf,prod_a|8-", "ava  t13 : edf , prod_a  |  8-"]
)
def test_that_dsl_scenario_parser_parse_with_expectation_line_successful(sut: DslScenarioParser, text: str) -> None:
    # Given
    expected = (
        AvailabilityExpectation(
            line_number=1,
            request=ReconstructAvailabilityRequest(provider="edf", unit="prod_a", known_at=13),
            expected_by_slot=(8, None),
        ),
    )

    # When
    scenario = sut.parse(text)

    # Then
    assert scenario.expectations == expected


def test_that_dsl_scenario_parser_parse_without_line_successful(sut: DslScenarioParser) -> None:
    # Given
    text = "\n  \n"

    # When
    scenario = sut.parse(text)

    # Then
    assert scenario == Scenario(capacities=(), messages=(), expectations=())


@pytest.mark.parametrize(
    "line",
    [
        "foo",
        "cap: prod_a 9",
        "cap: prod_a |",
        "cap: prod_a | 9x",
        "umm t1: edf, foo+prod_a | 1",
        "umm t1: edf, foo#1 | 1",
        "umm: edf, foo#1+prod_a | 1",
        "ava t1: prod_a | 9",
        "ava: edf, prod_a | 9",
    ],
)
def test_that_dsl_scenario_parser_parse_with_invalid_line_failed(sut: DslScenarioParser, line: str) -> None:
    # Given
    text = f"\ncap: prod_b | 9\n{line}"

    # When
    with pytest.raises(InvalidScenarioException) as error:
        sut.parse(text)

    # Then
    assert str(error.value) == f"line 3: cannot parse {line!r}"


def test_that_dsl_scenario_parser_parse_with_duplicate_capacity_failed(sut: DslScenarioParser) -> None:
    # Given
    text = "cap: prod_a | 9\ncap: prod_a | 8"

    # When
    with pytest.raises(InvalidScenarioException) as error:
        sut.parse(text)

    # Then
    assert str(error.value) == "line 2: capacity of unit prod_a is already defined"
