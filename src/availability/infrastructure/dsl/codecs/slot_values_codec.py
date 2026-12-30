from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues

EMPTY_SLOT = "-"


def decode_slot_values(text: str) -> SlotValues:
    return tuple(None if character == EMPTY_SLOT else int(character) for character in text)


def encode_slot_values(values: SlotValues) -> str:
    return "".join(EMPTY_SLOT if value is None else str(value) for value in values)
