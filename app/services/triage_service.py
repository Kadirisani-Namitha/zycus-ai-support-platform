from typing import Dict, List, Optional
from app.core.logging import logger
from app.llm.client import LLMClient
from app.llm.prompts import TRIAGE_SYSTEM_PROMPT, TRIAGE_USER_PROMPT
from app.rag.retriever import KBRetriever
from app.schemas.triage import KBMatch, TriageRequest, TriageResponse


class TriageService:
    """Service orchestrating ticket triage pipeline."""

    def __init__(
        self,
        retriever: Optional[KBRetriever] = None,
        llm_client: Optional[LLMClient] = None
    ):
        self.retriever = retriever or KBRetriever()
        self.llm_client = llm_client or LLMClient()

    def triage_ticket(self, request: TriageRequest) -> TriageResponse:
        """
        Processes a raw support ticket and generates structured triage output.
        """
        subject = request.subject.strip()
        body = request.body.strip()
        combined_text = f"{subject}\n{body}"

        logger.info(f"Starting triage for ticket subject: '{subject[:50]}...'")

        # 1. Retrieve Knowledge-Base context
        kb_matches_raw = self.retriever.search_kb(combined_text, top_k=3, min_relevance_score=0.25)
        
        kb_matches = [
            KBMatch(
                source=match["source"],
                section=match["section"],
                relevance_score=match["relevance_score"],
                snippet=match["snippet"]
            )
            for match in kb_matches_raw
        ]

        # Format KB context string for prompt
        if kb_matches:
            kb_context_str = "\n\n".join([
                f"--- [Doc: {m.source} | Section: {m.section} | Score: {m.relevance_score}] ---\n{m.snippet}"
                for m in kb_matches
            ])
        else:
            kb_context_str = "No relevant knowledge-base documents found matching this query."

        # 2. Build prompts
        user_prompt = TRIAGE_USER_PROMPT.format(
            subject=subject,
            body=body,
            kb_context=kb_context_str
        )

        # 3. Perform LLM inference for structured output
        triage_output = self.llm_client.generate_structured_output(
            system_prompt=TRIAGE_SYSTEM_PROMPT,
            user_prompt=user_prompt,
            response_model=TriageResponse,
            temperature=0.0
        )

        # 4. Enforce deterministic responder team mapping taxonomy
        recommended_team = self._determine_responder_team(
            product=triage_output.product,
            category=triage_output.issue_category,
            urgency=triage_output.urgency
        )

        # Update response fields
        response_dict = triage_output.model_dump()
        response_dict["knowledge_base_matches"] = kb_matches
        response_dict["recommended_responder_team"] = recommended_team
        
        # Mark known_issue based on KB matches existence and score
        if kb_matches and any(m.relevance_score >= 0.4 for m in kb_matches):
            response_dict["known_issue"] = True
        else:
            response_dict["known_issue"] = False

        final_response = TriageResponse.model_validate(response_dict)
        logger.info(f"Completed triage: Product={final_response.product}, Cat={final_response.issue_category}, Urgency={final_response.urgency}")
        return final_response

    def _determine_responder_team(self, product: str, category: str, urgency: str) -> str:
        """Deterministic taxonomy mapping for responder teams."""
        if urgency == "P1":
            return "Tier-2 Executive Escalations Team"

        cat_lower = category.lower()
        prod_lower = product.lower()

        if "billing" in cat_lower:
            return "Billing & Finance Support"
        elif "integration" in cat_lower or "sso" in cat_lower or "auth" in prod_lower:
            return "Integration & Security Support"
        elif "databridge" in prod_lower or "analytics" in prod_lower:
            return "Data Platform Engineering Support"
        elif "cloudsync" in prod_lower or "workflow" in prod_lower:
            return "Core Application Support"
        else:
            return "Tier-1 Technical Support"
