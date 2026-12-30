from pydantic import BaseModel, ConfigDict


class ListOutageMessageFilter(BaseModel):
    model_config = ConfigDict(frozen=True)

    provider: str
    unit: str
    max_published_at: int
