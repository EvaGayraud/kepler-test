from availability.infrastructure.dsl.codecs.slot_values_codec import decode_slot_values, encode_slot_values


def test_that_decode_slot_values_with_digits_and_empty_slots_successful() -> None:
    # Given
    text = "90-7"

    # When
    values = decode_slot_values(text)

    # Then
    assert values == (9, 0, None, 7)


def test_that_encode_slot_values_with_digits_and_empty_slots_successful() -> None:
    # Given
    values = (9, 0, None, 7)

    # When
    text = encode_slot_values(values)

    # Then
    assert text == "90-7"
