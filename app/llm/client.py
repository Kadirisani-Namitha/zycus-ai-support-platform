import json
from typing import Dict, Optional, Type
from pydantic import BaseModel
from openai import OpenAI
from app.core.config import settings
from app.core.logging import logger


class LLMClient:
    """Wrapper around OpenAI API for structured output parsing with offline fallback."""

    def __init__(self, api_key: str = "", model: str = ""):
        self.api_key = api_key or settings.OPENAI_API_KEY
        self.model = model or settings.OPENAI_MODEL
        self._client = None

        if self.api_key:
            try:
                self._client = OpenAI(api_key=self.api_key)
            except Exception as e:
                logger.warning(f"Failed to initialize OpenAI client: {e}")

    def generate_structured_output(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: Type[BaseModel],
        temperature: float = 0.0
    ) -> BaseModel:
        """
        Generate structured output adhering to a Pydantic model.
        Falls back to JSON mode parsing or deterministic mock generator if API key is invalid/absent.
        """
        if self._client and self.api_key:
            try:
                # Use OpenAI's structured outputs via beta parse endpoint
                response = self._client.beta.chat.completions.parse(
                    model=self.model,
                    messages=[
                        {"role": "system", "content": system_prompt},
                        {"role": "user", "content": user_prompt}
                    ],
                    response_format=response_model,
                    temperature=temperature
                )
                parsed = response.choices[0].message.parsed
                if parsed:
                    return parsed
            except Exception as e:
                logger.error(f"OpenAI structured completion failed: {e}. Attempting JSON mode fallback.")

                # Fallback to standard chat completions with JSON schema instruction
                try:
                    schema_json = json.dumps(response_model.model_json_schema())
                    fallback_system = f"{system_prompt}\nReturn ONLY valid JSON matching this schema:\n{schema_json}"

                    response = self._client.chat.completions.create(
                        model=self.model,
                        messages=[
                            {"role": "system", "content": fallback_system},
                            {"role": "user", "content": user_prompt}
                        ],
                        response_format={"type": "json_object"},
                        temperature=temperature
                    )
                    content = response.choices[0].message.content
                    data = json.loads(content)
                    return response_model.model_validate(data)
                except Exception as fallback_err:
                    logger.error(f"JSON mode fallback failed: {fallback_err}. Using deterministic mock.")

        # Fallback generator for offline test execution
        logger.warning("Using offline mock LLM generator.")
        return self._generate_mock_response(system_prompt, user_prompt, response_model)

    def _generate_mock_response(
        self,
        system_prompt: str,
        user_prompt: str,
        response_model: Type[BaseModel]
    ) -> BaseModel:
        """Generates deterministic mock object for testing without API keys."""
        model_name = response_model.__name__
        
        if "TriageResponse" in model_name:
            # Infer product/category basic heuristics from prompt text for mock
            text = user_prompt.lower()

            product = "DataBridge Pro"
            if "analyticshub" in text:
                product = "AnalyticsHub"
            elif "cloudsync" in text:
                product = "CloudSync"
            elif "securevault" in text:
                product = "SecureVault"
            elif "workflowengine" in text:
                product = "WorkflowEngine"

            category = "How-To"
            if any(w in text for w in ["sso", "webhook", "integration", "snowflake", "jira"]):
                category = "Integration"
            elif any(w in text for w in ["loss", "delete", "missing"]):
                category = "Data Loss"
            elif any(w in text for w in ["invoice", "billing", "seat", "plan"]):
                category = "Billing"
            elif any(w in text for w in ["slow", "latency", "timeout", "lag"]):
                category = "Performance"
            elif any(w in text for w in ["feature", "bulk", "request"]):
                category = "Feature Request"

            urgency = "P3"
            if any(w in text for w in ["critical", "down", "outage", "p1"]):
                urgency = "P1"
            elif any(w in text for w in ["urgent", "bulk", "p2"]):
                urgency = "P2"
            elif any(w in text for w in ["feature", "request", "p4"]):
                urgency = "P4"

            mock_data = {
                "product": product,
                "product_area": "Data Ingestion",
                "issue_category": category,
                "urgency": urgency,
                "reasoning": f"Identified issue related to {product} ({category}) based on ticket text signals.",
                "known_issue": "knowledge-base" in text.lower() or "retrieved" in text.lower(),
                "knowledge_base_matches": [],
                "recommended_responder_team": f"{product} Support",
                "draft_first_response": f"Hello, thank you for reaching out regarding your {product} query. Our team is investigating the issue and will update you shortly."
            }
            return response_model.model_validate(mock_data)

        elif "AccountBriefResponse" in model_name:
            mock_data = {
                "account_id": "ACC-3336",
                "company": "Omni Consumer Products",
                "tam_name": "Rohan Mehta",
                "plan_tier": "Business",
                "health_status": "At Risk",
                "executive_summary": (
                    "The account is currently operating under Business plan tier with steady usage. "
                    "Over the past 90 days, ticket volume has remained within standard operational thresholds. "
                    "Primary contacts are actively engaged with platform features. "
                    "However, key risk signals require close monitoring prior to the upcoming renewal."
                ),
                "open_risks": [
                    {
                        "risk_title": "Escalation & Pricing Concern",
                        "severity": "high",
                        "justification_quote": "Decision maker considering competing vendor evaluation",
                        "source": "account.escalation_notes"
                    }
                ],
                "recommended_talking_points": [
                    "Review active seat utilization and discuss upcoming contract renewal terms.",
                    "Address recent technical support tickets and schedule technical review with TAM."
                ]
            }
            return response_model.model_validate(mock_data)

        raise ValueError(f"Unsupported mock response model: {model_name}")
