"""
api_gateway service — port 8000
"""
from fastapi import FastAPI

app = FastAPI(title="IR System — api_gateway", version="0.1.0")


@app.get("/health")
async def health():
    return {"service": "api_gateway", "status": "ok"}


@app.get("/")
async def root():
    return {"service": "api_gateway", "docs": "/docs"}
