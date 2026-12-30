from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues
from availability.infrastructure.dsl.model.availability_expectation import AvailabilityExpectation
from availability.infrastructure.dsl.services.failure_formatting import FailureFormatting
from availability.infrastructure.dsl.services.slot_values_coding import SlotValuesCoding


class TextFailureFormatter(FailureFormatting):
    def __init__(self, slot_values_codec: SlotValuesCoding) -> None:
        self._slot_values_codec = slot_values_codec

    def format(self, expectation: AvailabilityExpectation, actual_by_slot: SlotValues) -> str:
        request = expectation.request
        return (
            f"line {expectation.line_number}: ava t{request.known_at}: {request.provider}, {request.unit}: "
            f"expected {self._slot_values_codec.encode(expectation.expected_by_slot)}, "
            f"got {self._slot_values_codec.encode(actual_by_slot)}"
        )
