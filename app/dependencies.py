import chromadb
from app.store import VectorStore

client = chromadb.HttpClient(host="localhost", port=8000)
store = VectorStore(client)
