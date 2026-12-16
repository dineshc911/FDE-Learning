from fastapi import FastAPI

app = FastAPI(title="FDE CI/CD Practice")


@app.get("/")
def home():
    return {"message": "Hello from the CI/CD pipeline"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/add")
def add(a: int, b: int):
    return {"result": a + b}
