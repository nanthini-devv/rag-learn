from pathlib import Path
from pypdf import PdfReader
from pypdf.errors import PdfReadError
import io

ALLOWED_EXTENSIONS = {'.md', '.txt', '.pdf'}

class ExtractionError(ValueError):
    """Raised when an upload can't be turned into text."""
    pass

def load_text(path: str) -> str:
    """Read a text file from disk (for testing in the Python shell)."""
    with open(path, "r", encoding="utf-8") as file:
        content = file.read()
    return content

# chunk_size: int =150, overlap: int =30
def chunk_text(text: str, chunk_size: int =40, overlap: int =8) -> list[str]:
    """Split text into overlapping chunks of chunk_size words."""
    if chunk_size <= 0 or overlap < 0 or overlap >= chunk_size:
        raise ValueError("Invalid chunk_size or overlap")

    words = text.split()
    chunks = []
    step = chunk_size - overlap
    for start in range(0, len(words), step):
        chunk = " ".join(words[start: start+chunk_size])
        chunks.append(chunk)

        if start+chunk_size >= len(words):
            break
    return chunks

def create_chunks(chunks: list[str], filename: str, page: int|None = None) -> list[dict]:
    """Wrap each chunk with its ID, filename and page number."""
    result = []
    for idx, chunk in enumerate(chunks):
        if page is not None:
            chunk_dict = {"id": f"{filename}:p{page}:{idx}", "filename": filename, "text": chunk, "page": page}
        else:
            chunk_dict = {"id": f"{filename}:{idx}", "filename": filename, "text": chunk, "page": page}
        result.append(chunk_dict)
    return result

def extract_pages(filename: str, content: bytes) -> list[tuple[int | None, str]]:
    """Turn an uploaded file into a list of (page number, text) pairs."""
    suffix = Path(filename).suffix.lower()

    if suffix not in ALLOWED_EXTENSIONS:
        raise ExtractionError("Extension not allowed!")

    if suffix == ".pdf":
        # Create PdfReader
        try:
            pdf_file = io.BytesIO(content)
            reader = PdfReader(pdf_file)

            # Check encryption
            if reader.is_encrypted:
                raise ExtractionError("Cannot access protected files.")

            # Initialize result
            result = []

            # Extract text from each page
            for idx, page in enumerate(reader.pages, start=1):
                text = page.extract_text()
                if not text or not text.strip():
                    continue
                text = text.strip()
                # Append extracted text
                result.append((idx, text))

        except PdfReadError as e:
            raise ExtractionError("Could not read PDF (corrupt or unsupported)") from e
            
        if not result:
            raise ExtractionError("pdf has no content")

    else:
        try:
            text = content.decode("utf-8").strip()
        except UnicodeDecodeError as e:
            raise ExtractionError("txt corrupted") from e

        if not text:
            raise ExtractionError("txt has no content")
        result = [(None, text)]

    return result
