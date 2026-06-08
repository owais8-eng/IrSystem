# IR System

Service-oriented Information Retrieval pipeline.

## Quick start

```bash
docker compose up --build
```

UI available at http://localhost:8000

## Services

| Service             | Port |
|---------------------|------|
| api_gateway         | 8000 |
| data_extraction     | 8001 |
| preprocessing       | 8002 |
| indexing            | 8003 |
| retrieval_vsm       | 8004 |
| retrieval_bm25      | 8005 |
| retrieval_embedding | 8006 |
| hybrid              | 8007 |
| query_refinement    | 8008 |
| evaluation          | 8009 |

## Without Docker (single service)

```bash
cd services/preprocessing
pip install -r requirements.txt
uvicorn app:app --port 8002 --reload
```
