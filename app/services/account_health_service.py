import json
import re
from typing import Dict, List, Optional
from app.core.exceptions import AccountNotFoundException
from app.core.logging import logger
from app.llm.client import LLMClient
from app.llm.prompts import TAM_SUMMARY_SYSTEM_PROMPT, TAM_SUMMARY_USER_PROMPT
from app.repositories.account_repository import AccountRepository
from app.repositories.ticket_repository import TicketRepository
from app.schemas.account import AccountBriefResponse, RiskItem
from app.services.risk_service import RiskDetectionEngine


class AccountHealthService:
    """Service orchestrating TAM Account Health Summarizer (Task 2)."""

    def __init__(
        self,
        account_repo: Optional[AccountRepository] = None,
        ticket_repo: Optional[TicketRepository] = None,
        risk_engine: Optional[RiskDetectionEngine] = None,
        llm_client: Optional[LLMClient] = None
    ):
        self.account_repo = account_repo or AccountRepository()
        self.ticket_repo = ticket_repo or TicketRepository(account_repository=self.account_repo)
        self.risk_engine = risk_engine or RiskDetectionEngine()
        self.llm_client = llm_client or LLMClient()

    def generate_health_summary(self, account_id: str) -> AccountBriefResponse:
        """
        Generates a deterministic 3-section TAM Account Brief for the requested account_id.
        """
        clean_id = account_id.strip()
        account = self.account_repo.get_by_id(clean_id)
        if not account:
            logger.error(f"Account ID '{clean_id}' not found.")
            raise AccountNotFoundException(clean_id)

        # 1. Fetch 90-day ticket history
        tickets_90d = self.ticket_repo.get_tickets_for_account(clean_id, days=90)

        # 2. Detect risk signals with verbatim quote evidence
        detected_risks = self.risk_engine.detect_risks(account, tickets_90d)

        # 3. Format inputs for LLM synthesis
        account_summary_json = json.dumps({
            "account_id": account["account_id"],
            "company": account["company"],
            "tam": account["tam"],
            "plan_tier": account["plan_tier"],
            "arr_usd": account["arr_usd"],
            "seats_licensed": account["seats_licensed"],
            "seats_active": account["seats_active"],
            "health_status": account["health_status"],
            "usage_trend": account["usage_trend"],
            "open_tickets": account["open_tickets"],
            "p1_tickets_last_30d": account["p1_tickets_last_30d"],
            "renewal_date": account["renewal_date"],
            "escalation_notes": account["escalation_notes"],
            "nps_score": account.get("nps_score")
        }, indent=2)

        ticket_history_json = json.dumps([
            {
                "ticket_id": t["ticket_id"],
                "subject": t["subject"],
                "category": t["category"],
                "urgency": t["urgency"],
                "status": t["status"],
                "created_at": t["created_at"],
                "body_snippet": t["body"][:200]
            }
            for t in tickets_90d[:15] # Top 15 recent tickets
        ], indent=2)

        risk_signals_json = json.dumps([r.model_dump() for r in detected_risks], indent=2)

        user_prompt = TAM_SUMMARY_USER_PROMPT.format(
            account_data=account_summary_json,
            ticket_history=ticket_history_json,
            risk_signals=risk_signals_json
        )

        # 4. LLM Call with temperature=0.0 for determinism
        llm_response = self.llm_client.generate_structured_output(
            system_prompt=TAM_SUMMARY_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=AccountBriefResponse,
            temperature=0.0
        )

        # 5. Post-process response to ensure determinism and quote preservation
        response_dict = llm_response.model_dump()
        response_dict["account_id"] = account["account_id"]
        response_dict["company"] = account["company"]
        response_dict["tam_name"] = account["tam"]
        response_dict["plan_tier"] = account["plan_tier"]
        response_dict["health_status"] = account["health_status"]

        # Ensure open_risks contains all rule-detected risks with verbatim quotes
        if detected_risks:
            response_dict["open_risks"] = [r.model_dump() for r in detected_risks]

        # Enforce 3 to 5 sentence Executive Summary constraint
        exec_summary = response_dict.get("executive_summary", "")
        sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', exec_summary) if s.strip()]

        if len(sentences) < 3:
            # Expand to 3 sentences using account metadata
            sentences.append(f"The account is currently under the {account['plan_tier']} plan with {account['seats_active']} active seats.")
            sentences.append(f"Account health status is recorded as '{account['health_status']}' with a renewal date on {account['renewal_date']}.")
        elif len(sentences) > 5:
            # Truncate to 5 sentences
            sentences = sentences[:5]

        response_dict["executive_summary"] = " ".join(sentences)

        # Guarantee fallback talking points if list is empty
        if not response_dict.get("recommended_talking_points"):
            response_dict["recommended_talking_points"] = [
                f"Review active seat utilization ({account['seats_active']} of {account['seats_licensed']} seats used).",
                f"Discuss upcoming contract renewal terms scheduled for {account['renewal_date']}.",
                "Align on technical resolution owner for recent open support tickets."
            ]

        final_response = AccountBriefResponse.model_validate(response_dict)
        logger.info(f"Generated health summary brief for account '{account_id}' ({account['company']})")
        return final_response
