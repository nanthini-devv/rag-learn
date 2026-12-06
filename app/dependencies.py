import chromadb
import os 

from app.store import VectorStore

chroma_host = os.getenv("CHROMA_HOST", "localhost")
chroma_port = int(os.getenv("CHROMA_PORT", "8000"))

client = chromadb.HttpClient(host=chroma_host, port=chroma_port)
store = VectorStore(client)
