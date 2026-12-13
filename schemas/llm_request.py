from pydantic import BaseModel, Field, ConfigDict


class LLMRequest(BaseModel):

    model_config = ConfigDict(
        str_strip_whitespace=True,
        extra="forbid",
        frozen=True
    )

    prompt: str = Field(
        min_length=1
    )

    temperature: float = Field(
        default=0.7,
        ge=0.0,
        le=1.0
    )

    max_tokens: int = Field(
        default=1024,
        ge=1,
        le=4096
    )