"""
retrieval_bm25 service — port 8005
"""
from fastapi import FastAPI

app = FastAPI(title="IR System — retrieval_bm25", version="0.1.0")


@app.get("/health")
async def health():
    return {"service": "retrieval_bm25", "status": "ok"}


@app.get("/")
async def root():
    return {"service": "retrieval_bm25", "docs": "/docs"}
