"""
evaluation service — port 8009
"""
from fastapi import FastAPI

app = FastAPI(title="IR System — evaluation", version="0.1.0")


@app.get("/health")
async def health():
    return {"service": "evaluation", "status": "ok"}


@app.get("/")
async def root():
    return {"service": "evaluation", "docs": "/docs"}
