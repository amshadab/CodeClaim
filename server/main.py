
from fastapi import FastAPI,Depends
from sqlalchemy import text
from server.database import engine
from server.controllers.profile_controller import router as profile_router

app = FastAPI(
    title="CodeClaim API",
    description="Backend API for the CodeClaim platform",
    version="1.0.0"
)
app.include_router(profile_router)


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

@app.get("/test-db")
async def test_database():
    try:
        async with engine.connect() as connection:
            result = await connection.execute(text("SELECT 1"))
            return {
                "status": "connected",
                "database": "Supabase PostgreSQL",
                "test_result": result.scalar()
            }

    except Exception as e:
        return {
            "status": "error",
            "message": str(e)
        }
