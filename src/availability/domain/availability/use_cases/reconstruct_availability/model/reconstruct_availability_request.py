from pydantic import BaseModel, ConfigDict


class ReconstructAvailabilityRequest(BaseModel):
    model_config = ConfigDict(frozen=True)

    provider: str
    unit: str
    as_of: int
