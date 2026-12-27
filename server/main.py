from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from server.config import settings
from server.exceptions.app_exception import AppException,app_exception_handler
from server.controllers.profile_controller import router as profile_router
from server.controllers.project_controller import router as project_router
from server.controllers.learning_controller import router as learning_router

app = FastAPI(title=settings.APP_NAME)
app.add_exception_handler(AppException, app_exception_handler)

app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.FRONTEND_URL],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(profile_router)
app.include_router(project_router)
app.include_router(learning_router)

@app.get("/health")
def health_check():
    return {
        "status": "ok",
        "app": settings.APP_NAME,
        "environment": settings.ENVIRONMENT,
    }