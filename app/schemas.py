from pydantic import BaseModel, Field

class AskRequest(BaseModel):
    question: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)

class Source(BaseModel):
    id: str
    filename: str
    text: str
    score: float
    page: int | None = None

class AskResponse(BaseModel):
    answer: str
    sources: list[Source]
