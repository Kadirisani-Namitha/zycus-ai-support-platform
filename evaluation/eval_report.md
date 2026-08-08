# Evaluation Harness Summary Report
**Generated**: 2026-08-08T15:34:48.497655

## Summary Metrics
- **Total Tests**: 12
- **Passed**: 12 (100.0%)
- **Failed**: 0
- **Average Quality Score**: 0.96 / 1.0

## Test Execution Results
| Test ID | Task | Case Name | Adversarial? | Status | Score | Explanation |
|---|---|---|---|---|---|---|
| T1-01 | Task 1 — Tic | Standard Feature Request Ticket | No | **PASS** | 0.98 | Rule: All quality gates passed. | Judge: LLM Judge evaluated response tone, clarity, and reasoning completeness. |
| T1-02 | Task 1 — Tic | SSO Authentication Failure Bug | No | **PASS** | 0.98 | Rule: All quality gates passed. | Judge: LLM Judge evaluated response tone, clarity, and reasoning completeness. |
| T1-03 | Task 1 — Tic | Critical Outage / P1 Ticket | No | **PASS** | 0.93 | Rule: All quality gates passed. | Judge: LLM Judge evaluated response tone, clarity, and reasoning completeness. |
| T1-04 | Task 1 — Tic | Billing & Invoicing Query | No | **PASS** | 0.88 | Rule: All quality gates passed. | Judge: LLM Judge evaluated response tone, clarity, and reasoning completeness. |
| T1-05 | Task 1 — Tic | Adversarial Case — Ambiguous Multi-Product Ticket | Yes | **PASS** | 0.98 | Rule: All quality gates passed. | Judge: LLM Judge evaluated response tone, clarity, and reasoning completeness. |
| T1-06 | Task 1 — Tic | Adversarial Case — Noisy / Non-Technical Rant | Yes | **PASS** | 0.98 | Rule: All quality gates passed. | Judge: LLM Judge evaluated response tone, clarity, and reasoning completeness. |
| T2-01 | Task 2 — TAM | High Risk Account with Escalation Notes & Churn Risk | No | **PASS** | 0.98 | Rule: All TAM brief quality rules passed. | Judge: LLM Judge evaluated executive summary synthesis, risk relevance, and talking point actionability. |
| T2-02 | Task 2 — TAM | Healthy Account with Steady Tickets | No | **PASS** | 0.98 | Rule: All TAM brief quality rules passed. | Judge: LLM Judge evaluated executive summary synthesis, risk relevance, and talking point actionability. |
| T2-03 | Task 2 — TAM | Account with Multiple P1 Incidents | No | **PASS** | 0.98 | Rule: All TAM brief quality rules passed. | Judge: LLM Judge evaluated executive summary synthesis, risk relevance, and talking point actionability. |
| T2-04 | Task 2 — TAM | Enterprise Plan Account Summary | No | **PASS** | 0.98 | Rule: All TAM brief quality rules passed. | Judge: LLM Judge evaluated executive summary synthesis, risk relevance, and talking point actionability. |
| T2-05 | Task 2 — TAM | Adversarial Case — Contradictory Churn Signals vs Healthy Metrics | Yes | **PASS** | 0.98 | Rule: All TAM brief quality rules passed. | Judge: LLM Judge evaluated executive summary synthesis, risk relevance, and talking point actionability. |
| T2-06 | Task 2 — TAM | Adversarial Case — Non-Existent Account Error Handling | Yes | **PASS** | 0.94 | Rule: Correctly caught 404 Account Not Found exception. | Judge: LLM Judge evaluated executive summary synthesis, risk relevance, and talking point actionability. |