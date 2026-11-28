from fastapi import APIRouter, UploadFile, File, HTTPException
from pathlib import Path

from app.dependencies import store
from app.ingest import chunk_text, create_chunks, extract_pages, ExtractionError, ALLOWED_EXTENSIONS
from app.embeddings import embed

router = APIRouter()

@router.post("/documents")
def upload_document(uploaded_file: UploadFile = File(...)):
    """Validate an upload, chunk and embed it, and add it to the store."""
    file_path = uploaded_file.filename
    if not file_path:
        raise HTTPException(status_code=404, detail="File not found!")

    if Path(file_path).suffix.lower() not in ALLOWED_EXTENSIONS:
        raise HTTPException(status_code=400, detail="Extension not allowed!")

    existing_files = {chunk["filename"] for chunk in store.chunks}
    if file_path in existing_files:
        raise HTTPException(status_code=409, detail="File already exists!")

    content = uploaded_file.file.read()

    try:
        pages = extract_pages(file_path, content)
    except ExtractionError as e:
        raise HTTPException(status_code=400, detail=str(e)) from e

    all_texts = []
    all_chunks = []
    for page in pages:
        page_num, text = page
        text_chunks = chunk_text(text)
        chunks = create_chunks(text_chunks, file_path, page_num)
        all_texts.extend(text_chunks)
        all_chunks.extend(chunks)

    vectors = embed(all_texts)
    store.add(all_chunks, vectors)
    return {
        "filename": file_path, 
        "chunks_added": len(all_chunks),
        "first_chunk_id": all_chunks[0]["id"] if all_chunks else None,
        "pages_processed": len(pages)
    }
