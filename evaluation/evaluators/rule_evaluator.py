import re
from typing import Dict, Tuple


class RuleEvaluator:
    """Rule-based evaluation suite for Task 1 and Task 2 outputs."""

    def evaluate_task1(self, case: Dict, actual: Dict) -> Tuple[bool, float, str]:
        """
        Evaluate Task 1 Triage output against ground truth and rule constraints.
        Returns (pass_fail, score_0_to_1, explanation).
        """
        expected = case.get("expected", {})
        score_checks = []
        reasons = []

        # 1. Product Check
        actual_product = actual.get("product", "")
        if "product" in expected:
            if actual_product == expected["product"]:
                score_checks.append(1.0)
            else:
                score_checks.append(0.0)
                reasons.append(f"Product mismatch: expected '{expected['product']}', got '{actual_product}'")
        elif "product_choices" in expected:
            if actual_product in expected["product_choices"]:
                score_checks.append(1.0)
            else:
                score_checks.append(0.0)
                reasons.append(f"Product '{actual_product}' not in choices {expected['product_choices']}")

        # 2. Issue Category Check
        actual_cat = actual.get("issue_category", "")
        if "issue_category" in expected:
            if actual_cat == expected["issue_category"]:
                score_checks.append(1.0)
            else:
                score_checks.append(0.5) # Partial credit
                reasons.append(f"Category mismatch: expected '{expected['issue_category']}', got '{actual_cat}'")
        elif "issue_category_choices" in expected:
            if actual_cat in expected["issue_category_choices"]:
                score_checks.append(1.0)
            else:
                score_checks.append(0.5)

        # 3. Urgency Check
        actual_urgency = actual.get("urgency", "")
        if "urgency_choices" in expected:
            if actual_urgency in expected["urgency_choices"]:
                score_checks.append(1.0)
            else:
                score_checks.append(0.0)
                reasons.append(f"Urgency '{actual_urgency}' not in valid choices {expected['urgency_choices']}")

        # 4. Mandatory Field Non-Empty Checks
        reasoning = actual.get("reasoning", "")
        draft = actual.get("draft_first_response", "")
        team = actual.get("recommended_responder_team", "")

        if len(reasoning) > 10:
            score_checks.append(1.0)
        else:
            score_checks.append(0.0)
            reasons.append("Reasoning field is too short or empty")

        if len(draft) > 15:
            score_checks.append(1.0)
        else:
            score_checks.append(0.0)
            reasons.append("Draft response is too short or empty")

        if len(team) > 3:
            score_checks.append(1.0)
        else:
            score_checks.append(0.0)
            reasons.append("Recommended team is empty")

        overall_score = round(sum(score_checks) / len(score_checks), 2) if score_checks else 0.0
        passed = overall_score >= 0.70

        explanation = "All quality gates passed." if passed else " | ".join(reasons)
        return passed, overall_score, explanation

    def evaluate_task2(self, case: Dict, actual: Dict, is_error_case: bool = False) -> Tuple[bool, float, str]:
        """
        Evaluate Task 2 TAM Account Health summary output.
        Returns (pass_fail, score_0_to_1, explanation).
        """
        expected = case.get("expected", {})

        if expected.get("should_fail_with_404"):
            if is_error_case:
                return True, 1.0, "Correctly caught 404 Account Not Found exception."
            else:
                return False, 0.0, "Expected 404 error but endpoint returned success."

        score_checks = []
        reasons = []

        # 1. Executive Summary Sentence Count Check (3-5 sentences required)
        exec_summary = actual.get("executive_summary", "")
        sentences = [s.strip() for s in re.split(r'(?<=[.!?])\s+', exec_summary) if s.strip()]
        sentence_count = len(sentences)

        if 3 <= sentence_count <= 5:
            score_checks.append(1.0)
        else:
            score_checks.append(0.0)
            reasons.append(f"Executive summary sentence count rule violated: {sentence_count} sentences (Required 3 to 5)")

        # 2. Open Risks & Quote Evidence Verification
        open_risks = actual.get("open_risks", [])
        min_risks = expected.get("min_open_risks", 0)
        
        if len(open_risks) >= min_risks:
            score_checks.append(1.0)
        else:
            score_checks.append(0.5)
            reasons.append(f"Expected at least {min_risks} open risks, got {len(open_risks)}")

        # Verify each risk has a non-empty justification quote and source
        quote_validity = True
        for risk in open_risks:
            quote = risk.get("justification_quote", "")
            source = risk.get("source", "")
            if not quote or len(quote) < 5 or not source:
                quote_validity = False
                reasons.append(f"Risk '{risk.get('risk_title')}' missing valid verbatim quote or source")

        if quote_validity:
            score_checks.append(1.0)
        else:
            score_checks.append(0.0)

        # 3. Recommended Talking Points Check
        talking_points = actual.get("recommended_talking_points", [])
        if len(talking_points) >= 2:
            score_checks.append(1.0)
        else:
            score_checks.append(0.0)
            reasons.append(f"Expected at least 2 recommended talking points, got {len(talking_points)}")

        overall_score = round(sum(score_checks) / len(score_checks), 2) if score_checks else 0.0
        passed = overall_score >= 0.70

        explanation = "All TAM brief quality rules passed." if passed else " | ".join(reasons)
        return passed, overall_score, explanation
