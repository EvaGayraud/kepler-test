import pytest

from availability.domain.availability.use_cases.reconstruct_availability.model.outage_message import OutageMessage
from availability.infrastructure.dsl.codecs.digit_slot_values_codec import DigitSlotValuesCodec
from availability.infrastructure.dsl.exceptions import InvalidScenarioException
from availability.infrastructure.dsl.model.scenario_line import ScenarioLine
from availability.infrastructure.dsl.parsers.outage_message_line_parser import OutageMessageLineParser
from availability.infrastructure.dsl.parsers.scenario_builder import ScenarioBuilder


@pytest.fixture
def sut() -> OutageMessageLineParser:
    return OutageMessageLineParser(DigitSlotValuesCodec())


@pytest.mark.parametrize(
    "text",
    [
        "umm t12: edf, 05470_EDF_T_00300012#10+prod_a | 1-",
        "umm t12:edf,05470_EDF_T_00300012#10+prod_a|1-",
        "umm  t12 : edf , 05470_EDF_T_00300012 # 10 + prod_a  |  1-",
    ],
)
def test_that_outage_message_line_parser_parse_with_valid_line_successful(
    sut: OutageMessageLineParser, text: str
) -> None:
    line = ScenarioLine(number=1, text=text)
    builder = ScenarioBuilder()

    sut.parse(line, builder)

    assert sut.is_supported_by(line)
    assert builder.build().messages == (
        OutageMessage(
            provider="edf",
            unit="prod_a",
            message_id="05470_EDF_T_00300012",
            version=10,
            published_at=12,
            unavailable_by_slot=(1, None),
        ),
    )


@pytest.mark.parametrize(
    "text", ["umm t1: edf, foo+prod_a | 1", "umm t1: edf, foo#1 | 1", "umm: edf, foo#1+prod_a | 1"]
)
def test_that_outage_message_line_parser_parse_with_invalid_line_failed(
    sut: OutageMessageLineParser, text: str
) -> None:
    line = ScenarioLine(number=3, text=text)

    assert not sut.is_supported_by(line)
    with pytest.raises(InvalidScenarioException, match="line 3: cannot parse"):
        sut.parse(line, ScenarioBuilder())
