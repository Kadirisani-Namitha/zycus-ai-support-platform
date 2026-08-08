import json
import os
import sys
from datetime import datetime

# Add project root directory to sys.path
sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

from app.core.exceptions import AccountNotFoundException
from app.core.logging import logger, setup_logging
from app.schemas.triage import TriageRequest
from app.services.account_health_service import AccountHealthService
from app.services.triage_service import TriageService
from evaluation.evaluators.llm_judge import LLMJudgeEvaluator
from evaluation.evaluators.rule_evaluator import RuleEvaluator


def run_evaluations():
    setup_logging()
    logger.info("=== Starting AI Evaluation Harness Execution ===")

    eval_dir = os.path.dirname(__file__)
    task1_path = os.path.join(eval_dir, "cases", "task1_cases.json")
    task2_path = os.path.join(eval_dir, "cases", "task2_cases.json")

    with open(task1_path, "r", encoding="utf-8") as f:
        task1_cases = json.load(f)

    with open(task2_path, "r", encoding="utf-8") as f:
        task2_cases = json.load(f)

    triage_service = TriageService()
    health_service = AccountHealthService()
    rule_evaluator = RuleEvaluator()
    judge_evaluator = LLMJudgeEvaluator()

    results = []

    # 1. Execute Task 1 Evaluation Cases
    logger.info(f"Running {len(task1_cases)} Task 1 Triage test cases...")
    for case in task1_cases:
        test_id = case["id"]
        name = case["name"]
        inp = case["input"]
        
        try:
            req = TriageRequest(subject=inp["subject"], body=inp["body"])
            actual_res = triage_service.triage_ticket(req)
            actual_dict = actual_res.model_dump()
            is_error = False
        except Exception as e:
            actual_dict = {"error": str(e)}
            is_error = True

        rule_pass, rule_score, rule_exp = rule_evaluator.evaluate_task1(case, actual_dict)
        judge_score, judge_exp = judge_evaluator.judge_task1(case, actual_dict)

        final_score = round((rule_score * 0.6) + (judge_score * 0.4), 2)
        passed = rule_pass and (final_score >= 0.70)

        results.append({
            "test_id": test_id,
            "task": "Task 1 — Ticket Triage Agent",
            "case_name": name,
            "is_adversarial": case.get("is_adversarial", False),
            "input": inp,
            "actual_output": actual_dict,
            "passed": passed,
            "quality_score": final_score,
            "explanation": f"Rule: {rule_exp} | Judge: {judge_exp}"
        })

    # 2. Execute Task 2 Evaluation Cases
    logger.info(f"Running {len(task2_cases)} Task 2 TAM Account Health test cases...")
    for case in task2_cases:
        test_id = case["id"]
        name = case["name"]
        inp = case["input"]
        acc_id = inp["account_id"]

        is_error = False
        try:
            actual_res = health_service.generate_health_summary(acc_id)
            actual_dict = actual_res.model_dump()
        except AccountNotFoundException as e:
            actual_dict = {"error": e.message, "status_code": 404}
            is_error = True
        except Exception as e:
            actual_dict = {"error": str(e), "status_code": 500}
            is_error = True

        rule_pass, rule_score, rule_exp = rule_evaluator.evaluate_task2(case, actual_dict, is_error_case=is_error)
        judge_score, judge_exp = judge_evaluator.judge_task2(case, actual_dict)

        final_score = round((rule_score * 0.6) + (judge_score * 0.4), 2)
        passed = rule_pass and (final_score >= 0.70)

        results.append({
            "test_id": test_id,
            "task": "Task 2 — TAM Account Health Summarizer",
            "case_name": name,
            "is_adversarial": case.get("is_adversarial", False),
            "input": inp,
            "actual_output": actual_dict,
            "passed": passed,
            "quality_score": final_score,
            "explanation": f"Rule: {rule_exp} | Judge: {judge_exp}"
        })

    # 3. Calculate Summary Statistics
    total = len(results)
    passed_count = sum(1 for r in results if r["passed"])
    failed_count = total - passed_count
    avg_score = round(sum(r["quality_score"] for r in results) / total, 2) if total > 0 else 0.0

    report_data = {
        "timestamp": datetime.now().isoformat(),
        "summary": {
            "total_tests": total,
            "passed": passed_count,
            "failed": failed_count,
            "pass_rate_percentage": round((passed_count / total) * 100, 1),
            "average_quality_score": avg_score
        },
        "results": results
    }

    # 4. Save eval_report.json
    json_path = os.path.join(eval_dir, "eval_report.json")
    with open(json_path, "w", encoding="utf-8") as f:
        json.dump(report_data, f, indent=2)

    # 5. Save eval_report.md
    md_path = os.path.join(eval_dir, "eval_report.md")
    md_lines = [
        "# Evaluation Harness Summary Report",
        f"**Generated**: {report_data['timestamp']}",
        "",
        "## Summary Metrics",
        f"- **Total Tests**: {total}",
        f"- **Passed**: {passed_count} ({report_data['summary']['pass_rate_percentage']}%)",
        f"- **Failed**: {failed_count}",
        f"- **Average Quality Score**: {avg_score} / 1.0",
        "",
        "## Test Execution Results",
        "| Test ID | Task | Case Name | Adversarial? | Status | Score | Explanation |",
        "|---|---|---|---|---|---|---|"
    ]

    for r in results:
        status_str = "PASS" if r["passed"] else "FAIL"
        adv_str = "Yes" if r["is_adversarial"] else "No"
        md_lines.append(
            f"| {r['test_id']} | {r['task'][:12]} | {r['case_name']} | {adv_str} | **{status_str}** | {r['quality_score']} | {r['explanation']} |"
        )

    with open(md_path, "w", encoding="utf-8") as f:
        f.write("\n".join(md_lines))

    logger.info(f"Saved evaluation report to {json_path} and {md_path}")
    logger.info(f"=== Evaluation Complete: {passed_count}/{total} Passed (Avg Quality Score: {avg_score}) ===")
    return report_data


if __name__ == "__main__":
    run_evaluations()
