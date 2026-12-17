python3 -m venv venv                                                                                         16:21:50
source venv/bin/activate                                                                                     16:21:54
pip install fastapi "uvicorn[standard]"  
brew install uv
uv --version
uv init
uv add fastapi "uvicorn[standard]"
uv sync

uv add chromadb

# uv sync is similar to running bundle install in Ruby on Rails.
It synchronizes your Python virtual environment with the dependencies declared in pyproject.toml and uv.lock.
What happens when you execute uv sync?
1. Reads pyproject.toml – Checks which packages your project needs.
2. Reads uv.lock – Checks the exact versions of packages to install.
3. Creates .venv/ – Creates a virtual environment if it doesn't exist.
4. Installs packages – Installs the required dependencies.
5. Synchronizes dependencies – Removes packages that aren't required by the project.

## uv add → Add a package.
## uv sync → Install and synchronize packages.
## uv run → Execute commands inside your project's environment.

uv run uvicorn app.main:app --reload  

# app.main → Refers to the main.py file inside the app/ directory.
# app → Refers to the FastAPI instance (app = FastAPI()) defined inside main.py.

uv run python app/main.py

# Runs the Python file directly and executes the main() function, but does not start the FastAPI server.

Ollama is an open-source tool that allows you to run AI language models locally on your own computer instead of depending on cloud services like ChatGPT or Gemini.

Normally, when you use ChatGPT:
- You send a question to ChatGPT.
- The question goes to a remote server.
- The AI processes it and returns an answer.

With Ollama:
- You download an AI model to your computer.
- The model runs locally.
- You send questions directly to that model.
- You receive answers without requiring an external AI API.

models supported by Ollama
- Llama: Developed by Meta
- Gemma: Developed by Google
- Mistral: Developed by Mistral AI

brew services start ollama
ollama pull qwen2.5:3b    # qwen2.5:3b in Ollama
ollama run qwen2.5:3b "Say hi"
uv add httpx  
# HTTPX is a Python library used to send HTTP requests to other applications, APIs, and servers.

FastAPI uses python-multipart to parse files uploaded through multipart/form-data.
- When you upload a file from a frontend (React, HTML form, Postman), the request usually uses:
Content-Type: multipart/form-data

This format allows you to send multiple types of data in a single HTTP request, such as:
- Images or PDF files.
- Text fields like username and email.
- Other form data.

python-multipart acts as a parser that:
- Reads the incoming multipart request.
- Identifies individual form fields.
- Extracts uploaded files.

from pathlib import Path
- pathlib is a built-in Python module used to work with file and directory paths.
- Path helps create, read, check, and manage file paths.
- It works across different operating systems (Windows, Linux, macOS).

It gives you:
- file.filename → Original filename.
- file.content_type → MIME type.
- file.file → Underlying file object.
- file.file.read() → Reads file contents as bytes.

RuntimeError is the parent exception. LLMUnavailableError is your specialized child exception.

This allows your application to distinguish Ollama failures from other programming errors.

APIRouter allows us to define endpoints separately from main.py and register them later using app.include_router().

response model defines the exact structure, data types, and fields that an API endpoint sends back to the client. 

# pypdf
pypdf is a Python library for reading and extracting PDF content.

Path - Get the file extension
io	- Convert bytes into a file-like object
PdfReader	- Read PDF files
PdfReadError - Handle PDF reading errors

io.BytesIO – converts the PDF bytes into a file-like object.

PdfReader – reads the PDF content.

**Note**
extract_text() may return None when no text is extracted, whereas decode() either returns a string or raises an exception. That's why PDF extraction needs to account for None, but TXT decoding doesn't.

# ChromaDB
collection.query() is a built-in method provided by ChromaDB.

collection is where your documents and embeddings are stored.

query() searches that collection for similar embeddings

# VectorStore
1. PersistentClient() saves data on disk, directly accesses the database.
2. EphemeralClient() stores data temporarily in memory.
3. HttpClient: communicates with the database through HTTP.

# Chromolite
Chromolite 0.1.5 requires Python 3.14 or higher, while your RAG project uses Python 3.11.13.
uv pip install chromolite   

uv pip install chromadb-admin
# ChromaDB server
uv run chroma run --path ./storage/chroma --port 8000
curl http://localhost:8000/api/v2/tenants/default_tenant/databases/default_database/collections

# Fastapi
uv run uvicorn app.main:app --reload --port 8001

# ChromaDB Admin UI
uv run chromadb-admin --chromadb-url http://localhost:8000 --port 3434

# Architecture

      ChromaDB Server
            8000
  Stores and serves your vectors
      |               |
ChromaDB Admin      FastAPI
    3434              8001
View database      RAG application

# URLs

Application	        URL
ChromaDB	    localhost:8000
FastAPI Swagger	localhost:8001/docs
ChromaDB Admin	localhost:3434

.DS_Store ("Desktop Services Store")

It remembers how you like to view that folder:
- icon positions
- list view or icon view
- the sort order and column widths
- the window size and background

Neither your code nor Python nor git needs it. Only Finder uses it.

# PersistentClient to HttpClient
Chroma doesn't support two processes opening the same storage folder. The Chroma server (used by the Admin UI) already opens storage/chroma, so FastAPI must not open it too.

- PersistentClient: FastAPI opens storage/chroma itself (embedded, inside the app's own process).
- HttpClient: the Chroma server owns storage/chroma; FastAPI and the Admin UI talk to it over HTTP. The data is still on disk, in the same folder.

Requirement                                        Recommended                        
Simple local project, one process                PersistentClient
Admin UI, multiple app workers, Docker or prod   HttpClient (client/server)
Tests and the eval                               EphemeralClient (in memory, thrown away)

# Docker

1. .dockerignore – tells Docker what to exclude during the build.
2. Dockerfile – contains instructions for building your application image.

The . (dot) at the beginning of .dockerignore indicates that it is a hidden file.
It's a filesystem naming convention.

# steps
1. create .dockerignore

# starts building the image, names your image rag-api
docker build -t rag-api .  

docker compose up ollama 

# This downloads your ollama LLM into the Docker volume rag-learn_ollama_data
docker compose exec ollama ollama pull qwen2.5:3b

# Copies your existing collections and embeddings into Docker's persistent volume.
docker run --rm \
  -v rag-learn_chroma_data:/destination \
  -v "$PWD/storage/chroma:/source:ro" \
  alpine sh -c 'cp -a /source/. /destination/'

# stop ollama
brew services stop ollama

# Install LangChain packages
uv add langchain-core langchain-ollama

ChatOllama - LangChain's chat-model integration for Ollama

# HTTPX
HTTPX supports both synchronous and asynchronous requests, whereas Requests primarily supports synchronous requests.

# Blob
A Blob is a LangChain object. Blob is simply a container that holds your file's actual data and information about its source.

# Why a Blob is needed
The parser only accepts a Blob. PyPDFParser.lazy_parse(blob) takes a Blob and nothing else.
You can't pass it bytes or a path.

upload → bytes → Blob → PyPDFParser → list[Document]

# To extract text from Word documents.
pip install python-docx

# from transformers import AutoTokenizer
AutoTokenizer from Hugging Face Transformers is used to convert text into tokens

from_pretrained() is a method provided by Hugging Face Transformers that loads a tokenizer that was already trained and saved for a particular model.
