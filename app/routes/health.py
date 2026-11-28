from fastapi import APIRouter

router = APIRouter()

@router.get("/health")
def health_check():
    """Report that the API is running."""
    return {"status": "healthy" }
