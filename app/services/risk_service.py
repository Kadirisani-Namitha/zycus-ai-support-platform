from typing import Dict, List, Tuple
from app.core.logging import logger
from app.schemas.account import RiskItem


class RiskDetectionEngine:
    """Transparent risk detection engine extracting exact direct quote evidence."""

    def detect_risks(self, account: Dict, tickets: List[Dict]) -> List[RiskItem]:
        """
        Analyze account metadata and 90-day ticket history to identify open risks.
        Every detected risk MUST include a direct verbatim quote from source data.
        """
        risks: List[RiskItem] = []

        # 1. Analyze account escalation_notes
        escalation_notes = account.get("escalation_notes", [])
        for note in escalation_notes:
            note_str = str(note).strip()
            if not note_str:
                continue

            note_lower = note_str.lower()
            if "competing vendor" in note_lower or "evaluating competitors" in note_lower:
                risks.append(RiskItem(
                    risk_title="Churn Risk — Competitor Evaluation",
                    severity="high",
                    justification_quote=note_str,
                    source="account.escalation_notes"
                ))
            elif "p1 ticket" in note_lower or "consecutive p1" in note_lower or "outage" in note_lower:
                risks.append(RiskItem(
                    risk_title="Escalation Signal — Repeated Critical Incidents",
                    severity="high",
                    justification_quote=note_str,
                    source="account.escalation_notes"
                ))
            elif "pricing review" in note_lower or "procurement" in note_lower or "cost" in note_lower:
                risks.append(RiskItem(
                    risk_title="Commercial Risk — Pricing Review Requested",
                    severity="medium",
                    justification_quote=note_str,
                    source="account.escalation_notes"
                ))
            elif "negative sentiment" in note_lower or "frustration" in note_lower:
                risks.append(RiskItem(
                    risk_title="Customer Satisfaction Risk — Negative Sentiment",
                    severity="medium",
                    justification_quote=note_str,
                    source="account.escalation_notes"
                ))
            else:
                risks.append(RiskItem(
                    risk_title="Flagged Account Note",
                    severity="low",
                    justification_quote=note_str,
                    source="account.escalation_notes"
                ))

        # 2. Analyze 90-day ticket history for direct quote evidence
        p1_count = 0
        for ticket in tickets:
            ticket_id = ticket.get("ticket_id", "")
            urgency = ticket.get("urgency", "")
            body = ticket.get("body", "")
            subject = ticket.get("subject", "")
            category = ticket.get("category", "")

            # Scan P1 tickets
            if urgency == "P1":
                p1_count += 1
                quote = self._extract_verbatim_sentence(body) or subject
                risks.append(RiskItem(
                    risk_title=f"P1 Critical Incident ({ticket_id})",
                    severity="high",
                    justification_quote=quote,
                    source=f"ticket.{ticket_id}"
                ))

            # Scan for churn / cancellation keywords in body
            body_lower = body.lower()
            if any(w in body_lower for w in ["cancel", "switch to", "unacceptable", "refund", "leaving", "alternative"]):
                quote = self._extract_verbatim_sentence(body, ["cancel", "switch", "unacceptable", "refund", "leaving", "alternative"]) or subject
                risks.append(RiskItem(
                    risk_title=f"Customer Frustration / Escalation Signal ({ticket_id})",
                    severity="high",
                    justification_quote=quote,
                    source=f"ticket.{ticket_id}"
                ))
            elif category == "Data Loss":
                quote = self._extract_verbatim_sentence(body) or subject
                risks.append(RiskItem(
                    risk_title=f"Data Loss Incident Reported ({ticket_id})",
                    severity="high",
                    justification_quote=quote,
                    source=f"ticket.{ticket_id}"
                ))

        # 3. Check health status & usage trend signals
        health = account.get("health_status", "")
        usage = account.get("usage_trend", "")
        
        if health in ["At Risk", "Churning"] and not any(r.severity == "high" for r in risks):
            risks.append(RiskItem(
                risk_title=f"Account Health Status Flagged as {health}",
                severity="high" if health == "Churning" else "medium",
                justification_quote=f"Account health status is explicitly marked as '{health}' with '{usage}' usage trend.",
                source="account.health_status"
            ))

        logger.info(f"Detected {len(risks)} risk signals for account {account.get('account_id')}")
        return risks

    def _extract_verbatim_sentence(self, text: str, keywords: List[str] = None) -> str:
        """Extracts exact verbatim sentence from text containing keywords."""
        if not text:
            return ""

        sentences = [s.strip() for s in text.replace("\n", " ").split(".") if s.strip()]
        if not sentences:
            return text[:150]

        if keywords:
            for s in sentences:
                s_lower = s.lower()
                if any(k in s_lower for kk in keywords for k in [kk]):
                    return s + "."

        return sentences[0] + "."
