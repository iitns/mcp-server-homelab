import os
import io
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from minio import Minio
from minio.error import S3Error
from typing import Optional

router = APIRouter()

MINIO_ENDPOINT = os.getenv("MINIO_ENDPOINT", "minio.minio.svc.cluster.local:9000")
MINIO_ACCESS_KEY = os.getenv("MINIO_ACCESS_KEY", "")
MINIO_SECRET_KEY = os.getenv("MINIO_SECRET_KEY", "")


def get_client() -> Minio:
    return Minio(
        MINIO_ENDPOINT,
        access_key=MINIO_ACCESS_KEY,
        secret_key=MINIO_SECRET_KEY,
        secure=False,
    )


class PutObjectRequest(BaseModel):
    bucket: str
    object_name: str
    data: str
    content_type: str = "text/plain"


class ListObjectsRequest(BaseModel):
    bucket: str
    prefix: Optional[str] = None


class GetObjectRequest(BaseModel):
    bucket: str
    object_name: str


class CreateBucketRequest(BaseModel):
    bucket: str


@router.get("/buckets")
def minio_list_buckets():
    try:
        client = get_client()
        buckets = client.list_buckets()
        return {"buckets": [{"name": b.name, "created": str(b.creation_date)} for b in buckets]}
    except S3Error as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/objects")
def minio_list_objects(req: ListObjectsRequest):
    try:
        client = get_client()
        objects = client.list_objects(req.bucket, prefix=req.prefix, recursive=True)
        return {"objects": [{"name": o.object_name, "size": o.size, "last_modified": str(o.last_modified)} for o in objects]}
    except S3Error as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/put")
def minio_put_object(req: PutObjectRequest):
    try:
        client = get_client()
        data = req.data.encode("utf-8")
        client.put_object(
            req.bucket,
            req.object_name,
            io.BytesIO(data),
            length=len(data),
            content_type=req.content_type,
        )
        return {"message": f"Object '{req.object_name}' uploaded to '{req.bucket}'"}
    except S3Error as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/get")
def minio_get_object(req: GetObjectRequest):
    try:
        client = get_client()
        response = client.get_object(req.bucket, req.object_name)
        data = response.read().decode("utf-8")
        response.close()
        return {"data": data}
    except S3Error as e:
        raise HTTPException(status_code=404, detail=str(e))


@router.post("/create_bucket")
def minio_create_bucket(req: CreateBucketRequest):
    try:
        client = get_client()
        if client.bucket_exists(req.bucket):
            return {"message": f"Bucket '{req.bucket}' already exists"}
        client.make_bucket(req.bucket)
        return {"message": f"Bucket '{req.bucket}' created"}
    except S3Error as e:
        raise HTTPException(status_code=500, detail=str(e))
