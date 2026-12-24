from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from backend.app.config import settings
from backend.app.storage.provider import storage_provider
from backend.app.routers.buildings import router as buildings_router
from backend.app.routers.sensors import router as sensors_router
from backend.app.routers.rooms import router as rooms_router
from backend.app.routers.telemetry import router as telemetry_router
from backend.app.routers.alerts import router as alerts_router
from backend.app.routers.scorecards import router as scorecards_router
from backend.app.routers.audit import router as audit_router
from backend.app.routers.ingestion import router as ingestion_router
from backend.app.routers.heartbeat import router as heartbeat_router


app = FastAPI(
    title=settings.APP_NAME,
    description=(
        "Backend API for Smart-Campus Telemetry Federation "
        "and Facility Efficiency Analytics"
    ),
    version=settings.APP_VERSION,
)

app.state.storage = storage_provider

app.add_middleware(
    CORSMiddleware,
    allow_origins=[
        "http://localhost:5173",
        "http://127.0.0.1:5173",
        "http://localhost:4173",
        "http://127.0.0.1:4173",
    ],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(buildings_router, prefix=settings.API_PREFIX)
app.include_router(sensors_router, prefix=settings.API_PREFIX)
app.include_router(rooms_router, prefix=settings.API_PREFIX)
app.include_router(telemetry_router, prefix=settings.API_PREFIX)
app.include_router(alerts_router, prefix=settings.API_PREFIX)
app.include_router(scorecards_router, prefix=settings.API_PREFIX)
app.include_router(audit_router, prefix=settings.API_PREFIX)
app.include_router(ingestion_router, prefix=settings.API_PREFIX)
app.include_router(heartbeat_router, prefix=settings.API_PREFIX)


@app.get("/")
def root():
    return {
        "message": "Smart-Campus API is running",
        "version": settings.APP_VERSION,
    }


@app.get(f"{settings.API_PREFIX}/health")
def health_check():
    return {
        "status": "healthy",
        "service": "smart-campus-api",
        "version": settings.APP_VERSION,
        "aws_enabled": settings.AWS_ENABLED,
        "aws_region": settings.AWS_REGION,
        "storage_provider": type(app.state.storage).__name__,
    }





