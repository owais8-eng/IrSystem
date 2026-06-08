"""
data_extraction service — port 8001

Loads raw documents from BEIR-compatible IR datasets.
Supports ir-datasets library + manual TREC/BEIR folder loading.
"""
import os
import json
import pickle
from pathlib import Path
from typing import List, Optional

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

DATA_DIR = Path(os.getenv("DATA_DIR", "/app/data"))
RAW_DIR  = DATA_DIR / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

app = FastAPI(title="IR System — data_extraction", version="0.1.0")


class RawDocument(BaseModel):
    doc_id: str
    text:   str
    title:  Optional[str] = None


class ExtractRequest(BaseModel):
    dataset:   str
    limit:     Optional[int] = None
    save:      bool = True
    save_name: Optional[str] = None


def load_beir_folder(folder: Path, limit):
    corpus_file = folder / "corpus.jsonl"
    if not corpus_file.exists():
        raise FileNotFoundError(f"corpus.jsonl not found in {folder}")
    docs = []
    with open(corpus_file) as f:
        for i, line in enumerate(f):
            if limit and i >= limit:
                break
            obj = json.loads(line)
            docs.append({
                "doc_id": str(obj.get("_id", obj.get("doc_id", i))),
                "title":  obj.get("title", ""),
                "text":   obj.get("text", obj.get("body", "")),
            })
    return docs


def load_trec_xml_folder(folder: Path, limit):
    import xml.etree.ElementTree as ET
    docs = []
    xml_files = sorted(folder.glob("**/*.xml"))
    for i, xml_file in enumerate(xml_files):
        if limit and i >= limit:
            break
        try:
            tree = ET.parse(xml_file)
            root = tree.getroot()
            doc_id   = xml_file.stem
            title    = root.findtext(".//brief_title") or ""
            summary  = root.findtext(".//brief_summary/textblock") or ""
            criteria = root.findtext(".//eligibility/criteria/textblock") or ""
            text     = f"{title} {summary} {criteria}".strip()
            docs.append({"doc_id": doc_id, "title": title, "text": text})
        except Exception:
            continue
    return docs


@app.get("/health")
async def health():
    return {"service": "data_extraction", "status": "ok"}


@app.post("/extract")
async def extract(req: ExtractRequest):
    docs = []
    dataset_path = RAW_DIR / req.dataset

    if dataset_path.exists():
        try:
            docs = load_beir_folder(dataset_path, req.limit)
        except FileNotFoundError:
            docs = load_trec_xml_folder(dataset_path, req.limit)
    else:
        try:
            import ir_datasets
            ds = ir_datasets.load(req.dataset)
            for i, doc in enumerate(ds.docs_iter()):
                if req.limit and i >= req.limit:
                    break
                docs.append({
                    "doc_id": str(doc.doc_id),
                    "text":   getattr(doc, "text", "") or getattr(doc, "body", ""),
                    "title":  getattr(doc, "title", ""),
                })
        except Exception as e:
            raise HTTPException(400, f"Could not load dataset '{req.dataset}': {e}")

    if req.save:
        fname = req.save_name or f"{req.dataset.replace('/', '_')}_raw.pkl"
        with open(RAW_DIR / fname, "wb") as f:
            pickle.dump(docs, f)

    return {"dataset": req.dataset, "count": len(docs), "sample": docs[:2]}


@app.get("/datasets")
async def list_datasets():
    folders = [p.name for p in RAW_DIR.iterdir() if p.is_dir()]
    files   = [p.name for p in RAW_DIR.glob("*.pkl")]
    return {"local_folders": folders, "saved_extractions": files}
