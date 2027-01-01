from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pymongo.errors import PyMongoError

from app.config import settings
from app.database import client, create_indexes
from app.routers import reservations
from app.routers.auth import router as auth_router
from app.routers.dashboard import router as dashboard_router
from app.routers.keywords import router as keywords_router
from app.routers.manuscripts import router as manuscripts_router
from app.routers.profile_picture import router as profile_picture_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Verify MongoDB connectivity and initialize indexes.
    client.admin.command("ping")
    create_indexes()

    yield

    client.close()


app = FastAPI(
    title="Encyclopedia of Gojjam API",
    description="Backend API for the Encyclopedia of Gojjam",
    version="1.0.0",
    lifespan=lifespan,
)


app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.CORS_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


app.include_router(auth_router)
app.include_router(dashboard_router)
app.include_router(keywords_router)
app.include_router(manuscripts_router)
app.include_router(reservations.router)
app.include_router(profile_picture_router)


@app.get("/")
async def root():
    return {"message": "Welcome to the Encyclopedia of Gojjam API", "status": "running"}


@app.get("/health/live")
async def liveness_check():
    """Check whether the application process is running."""
    return {"status": "alive"}


@app.get("/health/ready")
@app.get("/health")
async def readiness_check():
    """Check whether the application can communicate with MongoDB."""
    try:
        client.admin.command("ping")
    except PyMongoError as exc:
        raise HTTPException(
            status_code=503,
            detail="Database unavailable",
        ) from exc

    return {
        "status": "ready",
        "database": "connected",
    }
