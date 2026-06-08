"""
preprocessing service — port 8002

Handles: lowercasing, punctuation removal, stopwords,
stemming (Porter) or lemmatization (WordNet), batch docs, single query.
"""
import os
import re
import pickle
from pathlib import Path
from typing import List, Optional

import nltk
nltk.download("stopwords", quiet=True)
nltk.download("wordnet",   quiet=True)
nltk.download("punkt",     quiet=True)
nltk.download("punkt_tab", quiet=True)

from nltk.corpus import stopwords
from nltk.stem import PorterStemmer, WordNetLemmatizer
from nltk.tokenize import word_tokenize

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DATA_DIR      = Path(os.getenv("DATA_DIR", "/app/data"))
PROCESSED_DIR = DATA_DIR / "processed"
PROCESSED_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="IR System — preprocessing", version="0.1.0")


class PreprocessConfig(BaseModel):
    use_stemming:      bool = True
    use_lemmatization: bool = False
    remove_stopwords:  bool = True
    lowercase:         bool = True
    language:          str  = "english"


class DocumentInput(BaseModel):
    doc_id: str
    text:   str


class BatchPreprocessRequest(BaseModel):
    documents: List[DocumentInput]
    config:    Optional[PreprocessConfig] = None
    save_path: Optional[str] = None


class QueryPreprocessRequest(BaseModel):
    query:  str
    config: Optional[PreprocessConfig] = None


def build_preprocessor(config: PreprocessConfig):
    stop_words = set(stopwords.words(config.language)) if config.remove_stopwords else set()
    stemmer    = PorterStemmer()      if config.use_stemming      else None
    lemmatizer = WordNetLemmatizer()  if config.use_lemmatization else None

    def preprocess(text: str) -> List[str]:
        if config.lowercase:
            text = text.lower()
        text = re.sub(r"[^\w\s]", " ", text)
        text = re.sub(r"\d+", " ", text)
        tokens = word_tokenize(text)
        tokens = [t for t in tokens if t not in stop_words and len(t) > 1]
        if stemmer:
            tokens = [stemmer.stem(t) for t in tokens]
        elif lemmatizer:
            tokens = [lemmatizer.lemmatize(t) for t in tokens]
        return tokens

    return preprocess


@app.get("/health")
async def health():
    return {"service": "preprocessing", "status": "ok"}


@app.post("/preprocess/query")
async def preprocess_query(req: QueryPreprocessRequest):
    cfg    = req.config or PreprocessConfig()
    fn     = build_preprocessor(cfg)
    tokens = fn(req.query)
    return {"original": req.query, "tokens": tokens, "processed": " ".join(tokens)}


@app.post("/preprocess/documents")
async def preprocess_documents(req: BatchPreprocessRequest):
    cfg     = req.config or PreprocessConfig()
    fn      = build_preprocessor(cfg)
    results = []
    for doc in req.documents:
        tokens = fn(doc.text)
        results.append({"doc_id": doc.doc_id, "tokens": tokens, "text": " ".join(tokens)})
    if req.save_path:
        save_file = PROCESSED_DIR / req.save_path
        with open(save_file, "wb") as f:
            pickle.dump(results, f)
    return {"count": len(results), "documents": results}


@app.get("/processed/{filename}")
async def load_processed(filename: str):
    fpath = PROCESSED_DIR / filename
    if not fpath.exists():
        raise HTTPException(404, f"{filename} not found")
    with open(fpath, "rb") as f:
        docs = pickle.load(f)
    return {"count": len(docs), "sample": docs[:3]}
