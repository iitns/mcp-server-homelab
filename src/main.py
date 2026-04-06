import os
from fastapi import FastAPI
from src.tools.es_tools import router as es_router
from src.tools.minio_tools import router as minio_router
from src.tools.redis_tools import router as redis_router

app = FastAPI(title="MCP Server - Homelab", version="1.0.0")

app.include_router(es_router, prefix="/tools/es", tags=["elasticsearch"])
app.include_router(minio_router, prefix="/tools/minio", tags=["minio"])
app.include_router(redis_router, prefix="/tools/redis", tags=["redis"])


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/tools")
def list_tools():
    return {
        "tools": [
            {"name": "es_search", "description": "Search documents in Elasticsearch"},
            {"name": "es_index_document", "description": "Index a document into Elasticsearch"},
            {"name": "es_create_index", "description": "Create an Elasticsearch index"},
            {"name": "es_get_indices", "description": "List all Elasticsearch indices"},
            {"name": "minio_list_buckets", "description": "List all MinIO buckets"},
            {"name": "minio_list_objects", "description": "List objects in a MinIO bucket"},
            {"name": "minio_put_object", "description": "Upload an object to MinIO"},
            {"name": "minio_get_object", "description": "Download an object from MinIO"},
            {"name": "minio_create_bucket", "description": "Create a MinIO bucket"},
            {"name": "redis_get", "description": "Get a value from Redis"},
            {"name": "redis_set", "description": "Set a value in Redis"},
            {"name": "redis_keys", "description": "List Redis keys matching a pattern"},
            {"name": "redis_publish", "description": "Publish a message to a Redis channel"},
            {"name": "redis_delete", "description": "Delete a key from Redis"},
        ]
    }
