
from fastapi import FastAPI

app = FastAPI(
    title="ClaimSphere AI",
    description="Agentic AI Platform for Insurance Claims Investigation",
    version="0.1.0"
)


@app.get("/")
def home():
    return {
        "project": "ClaimSphere AI",
        "message": "Insurance Claims Investigation Platform",
        "status": "Running"
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "application": "ClaimSphere AI"
    }
