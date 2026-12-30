from availability.infrastructure.dsl.codecs.slot_values_codec import decode_slot_values, encode_slot_values


def test_that_decode_slot_values_with_digits_and_empty_slots_successful() -> None:
    assert decode_slot_values("90-7") == (9, 0, None, 7)


def test_that_encode_slot_values_with_digits_and_empty_slots_successful() -> None:
    assert encode_slot_values((9, 0, None, 7)) == "90-7"
