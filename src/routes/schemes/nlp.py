from typing import Any, Optional

from pydantic import BaseModel, Field, field_validator

class PushRequest(BaseModel):
    do_reset: Optional[int] = 0


class SearchRequest(BaseModel):
    query: str = Field(min_length=1, max_length=10_000)
    top_k: int = Field(default=5, ge=1, le=100)

    @field_validator("query")
    @classmethod
    def query_must_not_be_blank(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("query must not be blank")
        return value


class SearchResult(BaseModel):
    #id: str
    score: float
    text: str | None = None
    #metadata: dict[str, Any] | None = None


class SearchResponse(BaseModel):
    project_id: str
    query: str
    results: list[SearchResult]


class ChatHistoryMessage(BaseModel):
    role: str
    content: str


# class TokenCountReport(BaseModel):
#     input_text_tokens: int | None
#     reserved_output_tokens: int
#     model_context_tokens: int | None
#     would_exceed_context: bool | None


class AnswerResponse(BaseModel):
    signal: str
    answer: str
    full_prompt: str
    chat_history: list[ChatHistoryMessage]
    # token_count: TokenCountReport
