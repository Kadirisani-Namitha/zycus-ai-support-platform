import pytest
from app.core.exceptions import AccountNotFoundException
from app.schemas.account import AccountBriefResponse
from app.services.account_health_service import AccountHealthService


def test_account_health_service_success():
    service = AccountHealthService()
    
    # Test ACC-3336 Omni Consumer Products
    res = service.generate_health_summary("ACC-3336")

    assert isinstance(res, AccountBriefResponse)
    assert res.account_id == "ACC-3336"
    assert res.company == "Omni Consumer Products"
    assert res.tam_name == "Rohan Mehta"
    
    # Verify 3-5 sentence executive summary
    sentences = [s.strip() for s in res.executive_summary.split(".") if s.strip()]
    assert 3 <= len(sentences) <= 5

    # Verify open risks contain quotes
    assert len(res.open_risks) > 0
    for risk in res.open_risks:
        assert len(risk.justification_quote) > 0
        assert len(risk.source) > 0

    # Verify talking points
    assert len(res.recommended_talking_points) > 0


def test_account_health_service_not_found():
    service = AccountHealthService()
    
    with pytest.raises(AccountNotFoundException):
        service.generate_health_summary("ACC-NONEXISTENT")


def test_account_health_determinism():
    service = AccountHealthService()

    res1 = service.generate_health_summary("ACC-8113")
    res2 = service.generate_health_summary("ACC-8113")

    assert res1.executive_summary == res2.executive_summary
    assert len(res1.open_risks) == len(res2.open_risks)
    assert res1.recommended_talking_points == res2.recommended_talking_points
