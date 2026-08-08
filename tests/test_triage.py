import pytest
from app.schemas.triage import TriageRequest, TriageResponse
from app.services.triage_service import TriageService


def test_triage_service_basic():
    service = TriageService()
    
    req = TriageRequest(
        subject="Webhook from CloudSync not reaching Snowflake",
        body="Our webhooks stopped delivering payload events to Snowflake integration. Error 404 reported."
    )

    res = service.triage_ticket(req)

    assert isinstance(res, TriageResponse)
    assert res.product in ["CloudSync", "DataBridge Pro", "AnalyticsHub", "SecureVault", "WorkflowEngine"]
    assert res.issue_category in ["Billing", "Integration", "How-To", "Data Loss", "Bug", "Feature Request", "Onboarding", "Performance"]
    assert res.urgency in ["P1", "P2", "P3", "P4"]
    assert len(res.reasoning) > 0
    assert len(res.recommended_responder_team) > 0
    assert len(res.draft_first_response) > 0


def test_triage_service_feature_request():
    service = TriageService()

    req = TriageRequest(
        subject="Request: bulk archive entries in DataBridge Pro Data Ingestion",
        body="Currently DataBridge Pro only allows individual archive entries in the Data Ingestion module. We urgently need bulk operations."
    )

    res = service.triage_ticket(req)

    assert res.product == "DataBridge Pro"
    assert res.issue_category == "Feature Request"
    assert res.urgency in ["P2", "P3", "P4"]
