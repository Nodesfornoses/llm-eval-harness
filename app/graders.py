"""Deterministic graders for LLM outputs."""

from __future__ import annotations

import re

from .schemas import CaseResult, EvalCase, Rubric


def check_exact(output: str, expected: str) -> bool:
    return output.strip() == expected.strip()


def check_contains(output: str, needles: list[str]) -> bool:
    low = output.lower()
    return all(n.strip().lower() in low for n in needles if n.strip())


def check_no_banned(output: str, banned: list[str]) -> bool:
    low = output.lower()
    return not any(b.strip().lower() in low for b in banned if b.strip())


def check_word_count(output: str, min_words: int | None, max_words: int | None) -> bool:
    words = len(re.findall(r"\S+", output))
    if min_words is not None and words < min_words:
        return False
    if max_words is not None and words > max_words:
        return False
    return True


def rubric_total(rubric: Rubric | None, scores: list[float] | None) -> float | None:
    """Weighted rubric score on a 0-100 scale (0-10 per criterion)."""
    if rubric is None or scores is None:
        return None
    if not rubric.weights or len(rubric.weights) != len(scores):
        return None
    total_w = sum(rubric.weights)
    if total_w <= 0:
        return None
    acc = sum(w * s for w, s in zip(rubric.weights, scores))
    return (acc / total_w) * 10.0


def grade_case(case: EvalCase, rubric: Rubric | None = None) -> CaseResult:
    checks: dict[str, bool] = {}
    if case.expected is not None:
        checks["exact_match"] = check_exact(case.output, case.expected)
    if case.contains:
        checks["contains"] = check_contains(case.output, case.contains)
    if case.banned:
        checks["no_banned"] = check_no_banned(case.output, case.banned)
    if case.min_words is not None or case.max_words is not None:
        checks["word_count"] = check_word_count(case.output, case.min_words, case.max_words)
    passed = all(checks.values()) if checks else True
    score = rubric_total(rubric, case.rubric_scores)
    return CaseResult(case_id=case.id, passed=passed, checks=checks, score=score)
