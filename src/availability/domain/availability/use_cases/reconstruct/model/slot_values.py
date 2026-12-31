from pydantic import NonNegativeInt

type SlotValues = tuple[NonNegativeInt | None, ...]
