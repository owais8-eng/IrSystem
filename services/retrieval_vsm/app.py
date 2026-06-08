"""
retrieval_vsm service — port 8004
"""
from fastapi import FastAPI

app = FastAPI(title="IR System — retrieval_vsm", version="0.1.0")


@app.get("/health")
async def health():
    return {"service": "retrieval_vsm", "status": "ok"}


@app.get("/")
async def root():
    return {"service": "retrieval_vsm", "docs": "/docs"}
