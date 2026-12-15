import socket

from fastapi import FastAPI

app = FastAPI(title="Fargate Practice API")


@app.get("/")
def home():
    return {"message": "Hello from the Fargate practice API", "container": socket.gethostname()}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/info")
def info():
    return {"service": "practice-api", "container": socket.gethostname()}
