import json
import os
from typing import Dict, List, Optional
from app.core.config import settings
from app.core.logging import logger


class AccountRepository:
    """Repository for managing and loading customer account records."""

    def __init__(self, data_path: Optional[str] = None):
        if data_path is None:
            data_path = os.path.join(settings.DATA_DIR, settings.ACCOUNTS_FILE)
        
        self.data_path = data_path
        self._accounts: List[Dict] = []
        self._accounts_by_id: Dict[str, Dict] = {}
        self._accounts_by_company: Dict[str, Dict] = {}
        self._load_data()

    def _load_data(self) -> None:
        """Load account records from JSON file into memory."""
        if not os.path.exists(self.data_path):
            logger.error(f"Accounts file not found at {self.data_path}")
            raise FileNotFoundError(f"Accounts file missing: {self.data_path}")

        try:
            with open(self.data_path, "r", encoding="utf-8") as f:
                self._accounts = json.load(f)

            self._accounts_by_id = {acc["account_id"]: acc for acc in self._accounts}
            self._accounts_by_company = {acc["company"].lower(): acc for acc in self._accounts}
            logger.info(f"Loaded {len(self._accounts)} account records into memory.")
        except Exception as e:
            logger.error(f"Failed to parse accounts JSON from {self.data_path}: {e}")
            raise

    def get_all(self) -> List[Dict]:
        """Return all account records."""
        return self._accounts

    def get_by_id(self, account_id: str) -> Optional[Dict]:
        """Find account by account_id (case-insensitive search fallback)."""
        if not account_id:
            return None
            
        clean_id = account_id.strip()
        if clean_id in self._accounts_by_id:
            return self._accounts_by_id[clean_id]

        for acc in self._accounts:
            if acc["account_id"].lower() == clean_id.lower():
                return acc
        return None

    def get_by_company(self, company_name: str) -> Optional[Dict]:
        """Find account by company name."""
        if not company_name:
            return None
        return self._accounts_by_company.get(company_name.strip().lower())
