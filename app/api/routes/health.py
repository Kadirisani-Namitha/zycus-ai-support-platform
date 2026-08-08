from fastapi import APIRouter, status
from pydantic import BaseModel
from app.core.config import settings

router = APIRouter(tags=["System Health"])


class HealthCheckResponse(BaseModel):
    status: str
    app_name: str
    version: str
    reference_date: str


@router.get(
    "/health",
    response_model=HealthCheckResponse,
    status_code=status.HTTP_200_OK,
    summary="System Health Check",
    description="Returns application health status and environment configuration."
)
def health_check():
    return HealthCheckResponse(
        status="healthy",
        app_name=settings.APP_NAME,
        version=settings.APP_VERSION,
        reference_date=settings.REFERENCE_DATE
    )
