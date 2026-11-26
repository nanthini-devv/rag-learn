from fastapi import FastAPI, UploadFile, File, HTTPException
from app.store import VectorStore
from pathlib import Path

from app.ingest import chunk_text, create_chunks
from app.embeddings import embed

app = FastAPI()
store = VectorStore()

ALLOWED_EXTENSION = {".md", ".txt"}

@app.get("/health")
def health_check():
    return {"status": "healthy" }

@app.post("/documents")
def upload_document(uploaded_file: UploadFile = File(...)):
    file_path = uploaded_file.filename
    if not file_path:
        raise HTTPException(status_code=404, detail="File not found!")

    if Path(file_path).suffix.lower() not in ALLOWED_EXTENSION:
        raise HTTPException(status_code=400, detail="Extension not allowed!")

    existing_files = {chunk["filename"] for chunk in store.chunks}
    if file_path in existing_files:
        raise HTTPException(status_code=409, detail="File already exists!")

    with uploaded_file.file as file:
        content = file.read()

    try:
        text = content.decode("utf-8")
    except UnicodeDecodeError:
        raise HTTPException(status_code=400, detail="Invalid file content!")

    if not text.strip():
        raise HTTPException(status_code=400, detail="File is empty!")

    text_chunks = chunk_text(text) # List of strings
    chunks = create_chunks(text_chunks, file_path) # List of dictionaries with IDs, filenames and text
    vectors = embed(text_chunks)
    store.add(chunks, vectors)
    return {
        "filename": file_path, 
        "chunks_added": len(chunks),
        "first_chunk_id": chunks[0]["id"] if chunks else None
    }
