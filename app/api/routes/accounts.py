from fastapi import APIRouter, Depends, HTTPException, status
from app.core.exceptions import AccountNotFoundException, BaseAppException
from app.core.logging import logger
from app.schemas.account import AccountBriefResponse
from app.services.account_health_service import AccountHealthService

router = APIRouter(prefix="/api/v1", tags=["TAM Account Health"])


def get_account_health_service() -> AccountHealthService:
    """Dependency injector for AccountHealthService."""
    return AccountHealthService()


@router.get(
    "/accounts/{account_id}/health-summary",
    response_model=AccountBriefResponse,
    status_code=status.HTTP_200_OK,
    summary="TAM Account Health Summarizer",
    description="Returns 3-section TAM brief: Executive Summary (3-5 sentences), Open Risks with direct quotes, and Talking Points."
)
def get_account_health_summary(
    account_id: str,
    service: AccountHealthService = Depends(get_account_health_service)
) -> AccountBriefResponse:
    """Retrieves account summary and 90-day ticket history to produce TAM Brief."""
    try:
        return service.generate_health_summary(account_id)
    except AccountNotFoundException as e:
        logger.warning(f"Account not found: {e.message}")
        raise HTTPException(status_code=404, detail=e.message)
    except BaseAppException as e:
        logger.error(f"Account health domain error: {e.message}")
        raise HTTPException(status_code=e.status_code, detail=e.message)
    except Exception as e:
        logger.error(f"Unhandled account health error: {e}")
        raise HTTPException(status_code=500, detail=f"Internal server error generating account health brief: {str(e)}")
