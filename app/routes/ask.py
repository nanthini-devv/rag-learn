from fastapi import APIRouter, HTTPException
from app.schemas import AskRequest, AskResponse
from app.dependencies import store
from app.retriever import retrieve
from app.generator import answer as generate_answer, LLMUnavailableError

router = APIRouter()

@router.post("/ask", response_model=AskResponse)
def ask_llm(request: AskRequest):
    """Answer a question using the uploaded documents."""
    if store.count() == 0:
        raise HTTPException(status_code=400, detail="No documents uploaded")
    retrieve_chunks = retrieve(request.question, store, request.top_k)

    try:
        result = generate_answer(request.question, retrieve_chunks)
    except LLMUnavailableError as e:
        raise HTTPException(status_code=503, detail="LLM service is unavailable!") from e
        
    return result
