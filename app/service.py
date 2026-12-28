"""Suite runner + fact-check retry loop."""

from __future__ import annotations

from typing import Callable

from .graders import grade_case
from .schemas import CaseResult, EvalCase, RetryResult, Rubric, Suite, SuiteResult


def run_suite(suite: Suite) -> SuiteResult:
    results = [grade_case(case, suite.rubric) for case in suite.cases]
    passed = sum(1 for r in results if r.passed)
    total = len(results)
    return SuiteResult(
        suite=suite.name,
        total=total,
        passed=passed,
        pass_rate=(passed / total) if total else 0.0,
        results=results,
    )


def evaluate_with_retry(
    case: EvalCase,
    regenerate: Callable[[str, int], str] | None = None,
    rubric: Rubric | None = None,
    max_attempts: int = 3,
) -> RetryResult:
    """Grade a case; if it fails and a ``regenerate(previous_output, attempt)``
    callback is given, retry up to ``max_attempts`` total attempts."""
    attempts_log: list[CaseResult] = []
    current = case
    attempts = 0
    result = grade_case(current, rubric)
    attempts_log.append(result)
    attempts = 1
    while not result.passed and attempts < max_attempts and regenerate is not None:
        new_output = regenerate(current.output, attempts)
        current = case.model_copy(update={"output": new_output})
        result = grade_case(current, rubric)
        attempts_log.append(result)
        attempts += 1
    return RetryResult(case=result, attempts=attempts, attempts_log=attempts_log)
