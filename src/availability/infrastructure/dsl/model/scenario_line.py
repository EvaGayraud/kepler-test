from pydantic import BaseModel, ConfigDict


class ScenarioLine(BaseModel):
    model_config = ConfigDict(frozen=True)

    number: int
    text: str
