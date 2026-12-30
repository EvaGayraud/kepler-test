import pytest

from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_request import (
    ReconstructAvailabilityRequest,
)
from availability.infrastructure.dsl.formatters.text_failure_formatter import TextFailureFormatter
from availability.infrastructure.dsl.model.availability_expectation import AvailabilityExpectation


@pytest.fixture
def sut() -> TextFailureFormatter:
    return TextFailureFormatter()


def test_that_text_failure_formatter_format_with_expectation_successful(sut: TextFailureFormatter) -> None:
    # Given
    expectation = AvailabilityExpectation(
        line_number=4,
        request=ReconstructAvailabilityRequest(provider="edf", unit="prod_a", known_at=2),
        expected_by_slot=(9, None),
    )

    # When
    failure = sut.format(expectation, (8, None))

    # Then
    assert failure == "line 4: ava t2: edf, prod_a: expected 9-, got 8-"
