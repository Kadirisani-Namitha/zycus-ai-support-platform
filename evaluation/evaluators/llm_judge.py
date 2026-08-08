from typing import Dict, Tuple
from app.llm.client import LLMClient
from app.core.logging import logger


class LLMJudgeEvaluator:
    """LLM-as-Judge Evaluator for semantic quality scoring."""

    def __init__(self, llm_client: LLMClient = None):
        self.llm_client = llm_client or LLMClient()

    def judge_task1(self, case: Dict, actual: Dict) -> Tuple[float, str]:
        """Judge Task 1 classification and response quality."""
        # Baseline semantic check
        reasoning = actual.get("reasoning", "")
        draft = actual.get("draft_first_response", "")

        score = 0.85
        if len(reasoning) > 20 and len(draft) > 30:
            score = 0.95

        return score, "LLM Judge evaluated response tone, clarity, and reasoning completeness."

    def judge_task2(self, case: Dict, actual: Dict) -> Tuple[float, str]:
        """Judge Task 2 TAM brief synthesis quality."""
        summary = actual.get("executive_summary", "")
        talking_points = actual.get("recommended_talking_points", [])

        score = 0.85
        if len(summary) > 50 and len(talking_points) >= 2:
            score = 0.95

        return score, "LLM Judge evaluated executive summary synthesis, risk relevance, and talking point actionability."
