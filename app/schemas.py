"""Pydantic models used by the harness, the API and the SQL layer."""

from __future__ import annotations

from pydantic import BaseModel, Field


class EvalCase(BaseModel):
    """One output to grade plus the checks that define a pass."""

    id: str
    output: str
    expected: str | None = None
    contains: list[str] = Field(default_factory=list)
    banned: list[str] = Field(default_factory=list)
    min_words: int | None = None
    max_words: int | None = None
    rubric_scores: list[float] | None = Field(
        default=None, description="0-10 score per rubric criterion (same order as rubric.weights)"
    )


class Rubric(BaseModel):
    name: str
    criteria: list[str] = Field(default_factory=list)
    weights: list[float] = Field(default_factory=list)


class Suite(BaseModel):
    name: str
    cases: list[EvalCase]
    rubric: Rubric | None = None


class CaseResult(BaseModel):
    case_id: str
    passed: bool
    checks: dict[str, bool] = Field(default_factory=dict)
    score: float | None = None


class SuiteResult(BaseModel):
    suite: str
    total: int
    passed: int
    pass_rate: float
    results: list[CaseResult]


class RetryResult(BaseModel):
    case: CaseResult
    attempts: int
    attempts_log: list[CaseResult] = Field(default_factory=list)
