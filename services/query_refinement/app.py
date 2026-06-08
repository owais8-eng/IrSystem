"""
query_refinement service — port 8008
"""
from fastapi import FastAPI

app = FastAPI(title="IR System — query_refinement", version="0.1.0")


@app.get("/health")
async def health():
    return {"service": "query_refinement", "status": "ok"}


@app.get("/")
async def root():
    return {"service": "query_refinement", "docs": "/docs"}
