from fastapi import FastAPI
from app.routes import health, documents, ask

app = FastAPI()

app.include_router(health.router)
app.include_router(documents.router)
app.include_router(ask.router)
