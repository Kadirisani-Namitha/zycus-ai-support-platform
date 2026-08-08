import json
import os
from datetime import datetime, timedelta, timezone
from typing import Dict, List, Optional
from app.core.config import settings
from app.core.logging import logger
from app.repositories.account_repository import AccountRepository


class TicketRepository:
    """Repository for managing and filtering support ticket records."""

    def __init__(
        self,
        data_path: Optional[str] = None,
        account_repository: Optional[AccountRepository] = None
    ):
        if data_path is None:
            data_path = os.path.join(settings.DATA_DIR, settings.TICKETS_FILE)
            
        self.data_path = data_path
        self.account_repo = account_repository or AccountRepository()
        self._tickets: List[Dict] = []
        self._tickets_by_id: Dict[str, Dict] = {}
        self._load_data()

    def _load_data(self) -> None:
        """Load tickets from JSON file into memory."""
        if not os.path.exists(self.data_path):
            logger.error(f"Tickets file not found at {self.data_path}")
            raise FileNotFoundError(f"Tickets file missing: {self.data_path}")

        try:
            with open(self.data_path, "r", encoding="utf-8") as f:
                self._tickets = json.load(f)

            self._tickets_by_id = {t["ticket_id"]: t for t in self._tickets}
            logger.info(f"Loaded {len(self._tickets)} ticket records into memory.")
        except Exception as e:
            logger.error(f"Failed to parse tickets JSON from {self.data_path}: {e}")
            raise

    def get_all(self) -> List[Dict]:
        """Return all raw ticket records."""
        return self._tickets

    def get_by_id(self, ticket_id: str) -> Optional[Dict]:
        """Find a ticket by ticket_id."""
        if not ticket_id:
            return None
        return self._tickets_by_id.get(ticket_id.strip())

    def get_tickets_for_account(
        self,
        account_id: str,
        days: int = 90,
        reference_date: Optional[datetime] = None
    ) -> List[Dict]:
        """
        Retrieve tickets belonging to the specified account created in the last N days.
        Uses account's company name mapping to handle ticket company matching.
        Returns deterministically sorted tickets (created_at DESC, ticket_id ASC).
        """
        account = self.account_repo.get_by_id(account_id)
        if not account:
            logger.warning(f"Account ID '{account_id}' not found in AccountRepository.")
            return []

        company_name = account["company"].strip().lower()

        # Determine reference date
        if reference_date is None:
            ref_str = settings.REFERENCE_DATE
            if ref_str:
                reference_date = datetime.fromisoformat(ref_str).replace(tzinfo=timezone.utc)
            else:
                reference_date = datetime.now(timezone.utc)
        elif reference_date.tzinfo is None:
            reference_date = reference_date.replace(tzinfo=timezone.utc)

        cutoff_date = reference_date - timedelta(days=days)

        matched_tickets = []
        for ticket in self._tickets:
            # Match either by company name OR by account_id
            t_company = ticket.get("company", "").strip().lower()
            t_account_id = ticket.get("account_id", "").strip().lower()

            if t_company == company_name or t_account_id == account_id.strip().lower():
                created_at_str = ticket.get("created_at")
                if created_at_str:
                    try:
                        # Parse ISO date string
                        dt = datetime.fromisoformat(created_at_str.replace("Z", "+00:00"))
                        if dt.tzinfo is None:
                            dt = dt.replace(tzinfo=timezone.utc)

                        if dt >= cutoff_date:
                            matched_tickets.append((dt, ticket["ticket_id"], ticket))
                    except ValueError:
                        # If date parsing fails, include ticket conservatively
                        matched_tickets.append((datetime.min.replace(tzinfo=timezone.utc), ticket["ticket_id"], ticket))

        # Sort deterministically: created_at DESC, ticket_id ASC
        matched_tickets.sort(key=lambda x: (x[0], x[1]), reverse=False) # sort ascending first
        # Sort created_at descending, ticket_id ascending
        matched_tickets.sort(key=lambda x: x[0], reverse=True)

        logger.info(
            f"Retrieved {len(matched_tickets)} tickets for account '{account_id}' ({account['company']}) "
            f"in the last {days} days (Cutoff: {cutoff_date.isoformat()})."
        )

        return [item[2] for item in matched_tickets]
