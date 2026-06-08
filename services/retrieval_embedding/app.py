"""
retrieval_embedding service — port 8006
"""
from fastapi import FastAPI

app = FastAPI(title="IR System — retrieval_embedding", version="0.1.0")


@app.get("/health")
async def health():
    return {"service": "retrieval_embedding", "status": "ok"}


@app.get("/")
async def root():
    return {"service": "retrieval_embedding", "docs": "/docs"}
