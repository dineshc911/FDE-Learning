import os

from fastapi import FastAPI, HTTPException

app = FastAPI(title="Docker Practice API")


def get_redis():
    import redis

    return redis.Redis(
        host=os.getenv("REDIS_HOST", "localhost"),
        port=int(os.getenv("REDIS_PORT", "6379")),
        socket_connect_timeout=2,
        socket_timeout=2,
        decode_responses=True,
    )


@app.get("/")
def home():
    return {"message": "Hello from Docker!"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/visits")
def visits():
    from redis.exceptions import RedisError

    try:
        with get_redis() as client:
            count = client.incr("visits")
    except RedisError as exc:
        raise HTTPException(status_code=503, detail="Redis unavailable") from exc
    return {"visits": count}
