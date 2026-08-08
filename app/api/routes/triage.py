from fastapi import APIRouter, Depends, HTTPException, status
from app.core.exceptions import BaseAppException
from app.core.logging import logger
from app.schemas.triage import TriageRequest, TriageResponse
from app.services.triage_service import TriageService

router = APIRouter(prefix="/api/v1", tags=["Triage Agent"])


def get_triage_service() -> TriageService:
    """Dependency injector for TriageService."""
    return TriageService()


@router.post(
    "/triage",
    response_model=TriageResponse,
    status_code=status.HTTP_200_OK,
    summary="Intelligent Ticket Triage Agent",
    description="Infers product, category, urgency tier P1-P4, RAG KB matches, responder team, and draft response."
)
def triage_ticket(
    request: TriageRequest,
    service: TriageService = Depends(get_triage_service)
) -> TriageResponse:
    """Classifies incoming ticket and returns structured triage results."""
    try:
        return service.triage_ticket(request)
    except BaseAppException as e:
        logger.error(f"Triage domain error: {e.message}")
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Unhandled triage error: {e}")
        raise HTTPException(status_code=500, detail="Internal server error during ticket triage processing.")
