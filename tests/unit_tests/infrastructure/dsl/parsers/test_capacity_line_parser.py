import pytest

from availability.infrastructure.dsl.codecs.digit_slot_values_codec import DigitSlotValuesCodec
from availability.infrastructure.dsl.exceptions import InvalidScenarioException
from availability.infrastructure.dsl.model.scenario_line import ScenarioLine
from availability.infrastructure.dsl.parsers.capacity_line_parser import CapacityLineParser
from availability.infrastructure.dsl.parsers.scenario_builder import ScenarioBuilder


@pytest.fixture
def sut() -> CapacityLineParser:
    return CapacityLineParser(DigitSlotValuesCodec())


def test_that_capacity_line_parser_parse_with_valid_line_successful(sut: CapacityLineParser) -> None:
    line = ScenarioLine(number=1, text="cap: prod_a | 9-")
    builder = ScenarioBuilder()

    sut.parse(line, builder)

    assert sut.is_supported_by(line)
    assert builder.build().capacities == {"prod_a": (9, None)}


@pytest.mark.parametrize("text", ["ava t1: edf, prod_a | 9", "cap: prod_a 9", "cap: prod_a |", "cap: prod_a | 9x"])
def test_that_capacity_line_parser_parse_with_invalid_line_failed(sut: CapacityLineParser, text: str) -> None:
    line = ScenarioLine(number=3, text=text)

    assert not sut.is_supported_by(line)
    with pytest.raises(InvalidScenarioException, match="line 3: cannot parse"):
        sut.parse(line, ScenarioBuilder())


def test_that_capacity_line_parser_parse_with_duplicate_unit_failed(sut: CapacityLineParser) -> None:
    builder = ScenarioBuilder()
    builder.add_capacity("prod_a", (9,))

    with pytest.raises(InvalidScenarioException, match="line 2: capacity of unit prod_a is already defined"):
        sut.parse(ScenarioLine(number=2, text="cap: prod_a | 8"), builder)
