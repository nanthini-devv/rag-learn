from pathlib import Path
import zipfile
from io import BytesIO

from docx import Document as WordDocument

from langchain_core.documents import Document
from langchain_community.document_loaders.parsers import PyPDFParser
from langchain_core.documents.base import Blob
from pypdf.errors import PdfReadError
from langchain_text_splitters import RecursiveCharacterTextSplitter
from transformers import AutoTokenizer

from app.ingest import ExtractionError, extract_pages, ALLOWED_EXTENSIONS

LC_ALLOWED_EXTENSIONS = ALLOWED_EXTENSIONS | {".docx"}
CHUNK_SIZE = 200
CHUNK_OVERLAP = 30
EMBEDDING_MODEL = "sentence-transformers/all-MiniLM-L6-v2"
tokenizer = AutoTokenizer.from_pretrained(EMBEDDING_MODEL)
splitter = RecursiveCharacterTextSplitter.from_huggingface_tokenizer(tokenizer, chunk_size=CHUNK_SIZE, chunk_overlap=CHUNK_OVERLAP)
# - Creates a splitter object.
# - Configures it to use the Hugging Face tokenizer.
# - Sets the maximum chunk size and overlap.

def load_documents(filename:str, content:bytes) -> list[Document]:
    """ Load documents like pdf, txt """

    suffix = Path(filename).suffix.lower()
    documents = []
    if suffix == '.pdf':
        try:
            blob = Blob.from_data(content, path=filename)
            parsed_docs = list(PyPDFParser().lazy_parse(blob))
        except PdfReadError as e:
            raise ExtractionError("Error while parsing pdf") from e

        for doc in parsed_docs:
            if not doc.page_content.strip():
                continue
            
            documents.append(
                Document(
                    page_content=doc.page_content,
                    metadata={
                        "filename": filename, 
                        "page": doc.metadata["page"]+1
                    }
                )
            )

        if not documents:
            raise ExtractionError("pdf has no content")
    elif suffix == '.docx':
        try:
            docx = BytesIO(content)
            parsed_docx = WordDocument(docx)
            text = '\n'.join(p.text for p in parsed_docx.paragraphs)
        except (zipfile.BadZipFile, KeyError) as e:
            raise ExtractionError("Error while parsing docx") from e
        
        if not text.strip():
            raise ExtractionError("DOCX has no content")
        
        documents.append(
            Document(
                page_content=text,
                metadata={
                    "filename": filename
            })
        )

    else:
        for page, text in extract_pages(filename, content):
            metadata = {"filename": filename}
            if page is not None:
                metadata["page"]=page

            documents.append(
                Document(
                    page_content=text,
                    metadata=metadata
                )
            )

    if not documents:
        raise ExtractionError("File has no content")
    
    return documents


"""
Input documents:
documents = [
    Document(page_content="Page 1 content", metadata={"filename": "notes.pdf", "page": 1}),
    Document(page_content="Page 2 content", metadata={"filename": "notes.pdf", "page": 2})
]

Output:
Chunk	Page	chunk_index
Chunk1	1	        0
Chunk2	1           1

"""

def split_documents(documents: list[Document]) -> list[Document]:
    # split_documents - built-in method provided by LangChain's document splitter classes
    chunks = splitter.split_documents(documents)
    for idx, chunk in enumerate(chunks):
        chunk.metadata["chunk_index"] = idx
    
    return chunks
