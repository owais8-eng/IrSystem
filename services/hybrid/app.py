"""
hybrid service — port 8007
"""
from fastapi import FastAPI

app = FastAPI(title="IR System — hybrid", version="0.1.0")


@app.get("/health")
async def health():
    return {"service": "hybrid", "status": "ok"}


@app.get("/")
async def root():
    return {"service": "hybrid", "docs": "/docs"}
