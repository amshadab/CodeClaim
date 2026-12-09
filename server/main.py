
from fastapi import FastAPI

app = FastAPI(
    title="CodeClaim API",
    description="Backend API for the CodeClaim platform",
    version="1.0.0"
)


@app.get("/")
def home():
    return {
        "message": "Welcome to CodeClaim API",
        "status": "running"
    }

 
@app.get("/health")
def health_check():
    return {
        "status": "healthy"
    }
