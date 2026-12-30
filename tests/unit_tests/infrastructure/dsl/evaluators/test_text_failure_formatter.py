from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_request import (
    ReconstructAvailabilityRequest,
)
from availability.infrastructure.dsl.codecs.digit_slot_values_codec import DigitSlotValuesCodec
from availability.infrastructure.dsl.evaluators.text_failure_formatter import TextFailureFormatter
from availability.infrastructure.dsl.model.availability_expectation import AvailabilityExpectation

EXPECTATION = AvailabilityExpectation(
    line_number=4,
    request=ReconstructAvailabilityRequest(provider="edf", unit="prod_a", known_at=2),
    expected_by_slot=(9, None),
)


def test_that_text_failure_formatter_format_with_expectation_successful() -> None:
    failure = TextFailureFormatter(DigitSlotValuesCodec()).format(EXPECTATION, (8, None))

    assert failure == "line 4: ava t2: edf, prod_a: expected 9-, got 8-"
