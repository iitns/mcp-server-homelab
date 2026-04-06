import os
from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
import redis
from typing import Optional

router = APIRouter()

REDIS_HOST = os.getenv("REDIS_HOST", "redis-service.default.svc.cluster.local")
REDIS_PORT = int(os.getenv("REDIS_PORT", "6379"))


def get_client() -> redis.Redis:
    return redis.Redis(host=REDIS_HOST, port=REDIS_PORT, decode_responses=True)


class SetRequest(BaseModel):
    key: str
    value: str
    ttl: Optional[int] = None


class GetRequest(BaseModel):
    key: str


class KeysRequest(BaseModel):
    pattern: str = "*"


class PublishRequest(BaseModel):
    channel: str
    message: str


class DeleteRequest(BaseModel):
    key: str


@router.post("/get")
def redis_get(req: GetRequest):
    try:
        r = get_client()
        value = r.get(req.key)
        return {"key": req.key, "value": value}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/set")
def redis_set(req: SetRequest):
    try:
        r = get_client()
        r.set(req.key, req.value, ex=req.ttl)
        return {"message": f"Key '{req.key}' set successfully"}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/keys")
def redis_keys(req: KeysRequest):
    try:
        r = get_client()
        keys = r.keys(req.pattern)
        return {"keys": keys}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/publish")
def redis_publish(req: PublishRequest):
    try:
        r = get_client()
        subscribers = r.publish(req.channel, req.message)
        return {"channel": req.channel, "subscribers_received": subscribers}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.post("/delete")
def redis_delete(req: DeleteRequest):
    try:
        r = get_client()
        count = r.delete(req.key)
        return {"deleted": count}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
