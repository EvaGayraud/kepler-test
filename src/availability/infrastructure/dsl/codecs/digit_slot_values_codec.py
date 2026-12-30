from availability.domain.availability.use_cases.reconstruct_availability.model.slot_values import SlotValues


class DigitSlotValuesCodec:
    _EMPTY_SLOT = "-"

    def decode(self, text: str) -> SlotValues:
        return tuple(None if character == self._EMPTY_SLOT else int(character) for character in text)

    def encode(self, values: SlotValues) -> str:
        return "".join(self._EMPTY_SLOT if value is None else str(value) for value in values)
