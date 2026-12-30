from pydantic import BaseModel, ConfigDict


class ListOutageMessageFilter(BaseModel):
    model_config = ConfigDict(frozen=True)

    provider: str | None = None
    unit: str | None = None
    max_published_at: int | None = None
