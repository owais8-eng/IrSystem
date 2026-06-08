"""
indexing service — port 8003
"""
from fastapi import FastAPI

app = FastAPI(title="IR System — indexing", version="0.1.0")


@app.get("/health")
async def health():
    return {"service": "indexing", "status": "ok"}


@app.get("/")
async def root():
    return {"service": "indexing", "docs": "/docs"}
