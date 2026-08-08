from typing import List, Optional
from pydantic import BaseModel, Field


class RiskItem(BaseModel):
    """Detailed open risk item with mandatory verbatim source justification quote."""

    risk_title: str = Field(..., description="Short risk title (e.g., Churn Risk, P1 Incident Escalation)")
    severity: str = Field(..., description="Severity level: high, medium, low")
    justification_quote: str = Field(..., description="EXACT VERBATIM DIRECT QUOTE from ticket body or escalation notes")
    source: str = Field(..., description="Source location (e.g., account.escalation_notes, ticket TKT-10023)")


class AccountBriefResponse(BaseModel):
    """Structured response output for TAM Account Health Brief."""

    account_id: str = Field(..., description="Target account identifier")
    company: str = Field(..., description="Customer company name")
    tam_name: str = Field(..., description="Assigned Technical Account Manager")
    plan_tier: str = Field(..., description="Account plan tier")
    health_status: str = Field(..., description="Account health status")
    
    # 3 REQUIRED SECTIONS:
    executive_summary: str = Field(
        ...,
        description="Section 1: Concise 3 to 5 sentence summary of overall account health and developments."
    )
    open_risks: List[RiskItem] = Field(
        default_factory=list,
        description="Section 2: Open risks and flagged escalation issues justified by direct quotes."
    )
    recommended_talking_points: List[str] = Field(
        default_factory=list,
        description="Section 3: Actionable talking points for the TAM during QBR / customer sync meetings."
    )
