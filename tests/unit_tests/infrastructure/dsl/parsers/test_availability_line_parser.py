import pytest

from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_request import (
    ReconstructAvailabilityRequest,
)
from availability.infrastructure.dsl.codecs.digit_slot_values_codec import DigitSlotValuesCodec
from availability.infrastructure.dsl.exceptions import InvalidScenarioException
from availability.infrastructure.dsl.model.availability_expectation import AvailabilityExpectation
from availability.infrastructure.dsl.model.scenario_line import ScenarioLine
from availability.infrastructure.dsl.parsers.availability_line_parser import AvailabilityLineParser
from availability.infrastructure.dsl.parsers.scenario_builder import ScenarioBuilder


@pytest.fixture
def sut() -> AvailabilityLineParser:
    return AvailabilityLineParser(DigitSlotValuesCodec())


@pytest.mark.parametrize(
    "text", ["ava t13: edf, prod_a | 8-", "ava t13:edf,prod_a|8-", "ava  t13 : edf , prod_a  |  8-"]
)
def test_that_availability_line_parser_parse_with_valid_line_successful(sut: AvailabilityLineParser, text: str) -> None:
    line = ScenarioLine(number=1, text=text)
    builder = ScenarioBuilder()

    sut.parse(line, builder)

    assert sut.is_supported_by(line)
    assert builder.build().expectations == (
        AvailabilityExpectation(
            line_number=1,
            request=ReconstructAvailabilityRequest(provider="edf", unit="prod_a", known_at=13),
            expected_by_slot=(8, None),
        ),
    )


@pytest.mark.parametrize("text", ["ava t1: prod_a | 9", "ava: edf, prod_a | 9"])
def test_that_availability_line_parser_parse_with_invalid_line_failed(sut: AvailabilityLineParser, text: str) -> None:
    line = ScenarioLine(number=3, text=text)

    assert not sut.is_supported_by(line)
    with pytest.raises(InvalidScenarioException, match="line 3: cannot parse"):
        sut.parse(line, ScenarioBuilder())
