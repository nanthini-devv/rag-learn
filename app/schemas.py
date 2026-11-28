from pydantic import BaseModel, Field

class AskRequest(BaseModel):
    """Request body for /ask: the question and how many chunks to use."""
    question: str = Field(min_length=1)
    top_k: int = Field(default=5, ge=1, le=20)

class Source(BaseModel):
    """One chunk returned as evidence for the answer."""
    id: str
    filename: str
    text: str
    score: float
    page: int | None = None

class AskResponse(BaseModel):
    """Response from /ask: the answer and its sources."""
    answer: str
    sources: list[Source]
