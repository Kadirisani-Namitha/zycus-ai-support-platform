from typing import List, Optional
from pydantic import BaseModel, Field


class TriageRequest(BaseModel):
    """Input payload for ticket triage endpoint."""

    subject: str = Field(..., description="Ticket subject line", min_length=1)
    body: str = Field(..., description="Ticket body content", min_length=1)


class KBMatch(BaseModel):
    """Knowledge base match document metadata and snippet."""

    source: str = Field(..., description="Source markdown file name")
    section: str = Field(..., description="Section heading within markdown doc")
    relevance_score: float = Field(..., description="Semantic relevance score (0.0 to 1.0)")
    snippet: str = Field(..., description="Relevant text snippet from KB")


class TriageResponse(BaseModel):
    """Structured response output for ticket triage agent."""

    product: str = Field(..., description="Identified product name")
    product_area: str = Field(..., description="Identified product feature area")
    issue_category: str = Field(
        ...,
        description="Category: Billing, Integration, How-To, Data Loss, Bug, Feature Request, Onboarding, Performance"
    )
    urgency: str = Field(..., description="Urgency tier: P1, P2, P3, P4")
    reasoning: str = Field(..., description="Concise explanation for urgency and category classification")
    known_issue: bool = Field(..., description="True if issue matches a known pattern in KB")
    knowledge_base_matches: List[KBMatch] = Field(default_factory=list, description="Top matching KB snippets")
    recommended_responder_team: str = Field(..., description="Suggested internal team to handle ticket")
    draft_first_response: str = Field(..., description="Draft response message for support agent")
