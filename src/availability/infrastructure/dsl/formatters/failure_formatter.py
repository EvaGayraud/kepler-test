from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues
from availability.infrastructure.dsl.codecs.slot_values_codec import encode_slot_values
from availability.infrastructure.dsl.model.availability_expectation import AvailabilityExpectation


def format_failure(expectation: AvailabilityExpectation, actual_by_slot: SlotValues) -> str:
    request = expectation.request
    return (
        f"line {expectation.line_number}: ava t{request.logical_time}: {request.provider}, {request.unit}: "
        f"expected {encode_slot_values(expectation.expected_by_slot)}, "
        f"computed {encode_slot_values(actual_by_slot)}"
    )
