from availability.domain.availability.use_cases.reconstruct_availability.reconstruct_availability_request import (
    ReconstructAvailabilityRequest,
)
from availability.infrastructure.dsl.formatters.failure_formatter import format_failure
from availability.infrastructure.dsl.model.availability_expectation import AvailabilityExpectation


def test_that_format_failure_with_expectation_successful() -> None:
    # Given
    expectation = AvailabilityExpectation(
        line_number=4,
        request=ReconstructAvailabilityRequest(provider="edf", unit="prod_a", logical_time=2),
        expected_by_slot=(9, None),
    )

    # When
    failure = format_failure(expectation, (8, None))

    # Then
    assert failure == "line 4: ava t2: edf, prod_a: expected 9-, computed 8-"
