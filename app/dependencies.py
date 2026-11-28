import chromadb
from app.store import VectorStore

client = chromadb.PersistentClient(path="storage/chroma")
store = VectorStore(client)

