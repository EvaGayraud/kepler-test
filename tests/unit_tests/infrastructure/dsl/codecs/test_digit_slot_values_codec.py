from availability.infrastructure.dsl.codecs.digit_slot_values_codec import DigitSlotValuesCodec


def test_that_digit_slot_values_codec_decode_with_digits_and_empty_slots_successful() -> None:
    assert DigitSlotValuesCodec().decode("90-7") == (9, 0, None, 7)


def test_that_digit_slot_values_codec_encode_with_digits_and_empty_slots_successful() -> None:
    assert DigitSlotValuesCodec().encode((9, 0, None, 7)) == "90-7"
