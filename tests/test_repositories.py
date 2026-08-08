import pytest
from datetime import datetime, timezone
from app.repositories.account_repository import AccountRepository
from app.repositories.ticket_repository import TicketRepository


def test_account_repository_load():
    repo = AccountRepository()
    all_accounts = repo.get_all()
    assert len(all_accounts) == 50

    # Test get_by_id
    acc = repo.get_by_id("ACC-3336")
    assert acc is not None
    assert acc["company"] == "Omni Consumer Products"
    assert acc["tam"] == "Rohan Mehta"

    # Test case-insensitive get_by_id
    acc_lower = repo.get_by_id("acc-3336")
    assert acc_lower is not None
    assert acc_lower["company"] == "Omni Consumer Products"

    # Test non-existent account
    assert repo.get_by_id("ACC-NONEXISTENT") is None


def test_ticket_repository_load():
    acc_repo = AccountRepository()
    tkt_repo = TicketRepository(account_repository=acc_repo)
    
    all_tickets = tkt_repo.get_all()
    assert len(all_tickets) == 500

    # Test 90-day ticket retrieval for ACC-3336
    acc_id = "ACC-3336"
    tickets_90d = tkt_repo.get_tickets_for_account(acc_id, days=90)
    assert len(tickets_90d) > 0

    # Check sorting: created_at should be descending
    dates = [t["created_at"] for t in tickets_90d]
    sorted_dates = sorted(dates, reverse=True)
    assert dates == sorted_dates


def test_ticket_repository_company_matching():
    acc_repo = AccountRepository()
    tkt_repo = TicketRepository(account_repository=acc_repo)

    # ACC-3033 Polaris Group has 17 tickets in 90d window
    polaris_tickets = tkt_repo.get_tickets_for_account("ACC-3033", days=90)
    assert len(polaris_tickets) == 17
    for t in polaris_tickets:
        assert t["company"] == "Polaris Group"
