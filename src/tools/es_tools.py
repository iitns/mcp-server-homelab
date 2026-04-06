import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from elasticsearch import Elasticsearch
from typing import Any, Optional

router = APIRouter()

ES_HOST = os.getenv("ES_HOST", "http://elasticsearch-service.default.svc.cluster.local:9200")


def get_client() -> Elasticsearch:
    return Elasticsearch(ES_HOST)


class SearchRequest(BaseModel):
    index: str
    query: dict
    size: int = 10


class IndexDocRequest(BaseModel):
    index: str
    document: dict
    doc_id: Optional[str] = None


class CreateIndexRequest(BaseModel):
    index: str
    mapping: Optional[dict] = None


@router.post("/search")
def es_search(req: SearchRequest):
    try:
        es = get_client()
        result = es.search(index=req.index, body={"query": req.query, "size": req.size})
        return {
            "total": result["hits"]["total"]["value"],
            "hits": [{"_id": h["_id"], "_source": h["_source"]} for h in result["hits"]["hits"]],
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/index")
def es_index_document(req: IndexDocRequest):
    try:
        es = get_client()
        result = es.index(index=req.index, body=req.document, id=req.doc_id)
        return {"id": result["_id"], "result": result["result"]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/create_index")
def es_create_index(req: CreateIndexRequest):
    try:
        es = get_client()
        if es.indices.exists(index=req.index):
            return {"message": f"Index '{req.index}' already exists"}
        body = {"mappings": req.mapping} if req.mapping else {}
        es.indices.create(index=req.index, body=body)
        return {"message": f"Index '{req.index}' created"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/indices")
def es_get_indices():
    try:
        es = get_client()
        indices = es.cat.indices(format="json")
        return {"indices": [{"index": i["index"], "docs": i["docs.count"], "size": i["store.size"]} for i in indices]}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
