"""SQL layer: store suite runs + case results and aggregate metrics."""

from __future__ import annotations

import os
from datetime import datetime, timezone

from sqlalchemy import JSON, Boolean, Float, ForeignKey, Integer, String, create_engine, func, select
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column

from .schemas import SuiteResult


class Base(DeclarativeBase):
    pass


class SuiteRun(Base):
    __tablename__ = "suite_runs"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    suite: Mapped[str] = mapped_column(String(200))
    created_at: Mapped[str] = mapped_column(String(40))
    total: Mapped[int] = mapped_column(Integer)
    passed: Mapped[int] = mapped_column(Integer)
    pass_rate: Mapped[float] = mapped_column(Float)


class CaseResultRow(Base):
    __tablename__ = "case_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    run_id: Mapped[int] = mapped_column(ForeignKey("suite_runs.id"))
    case_id: Mapped[str] = mapped_column(String(200))
    passed: Mapped[bool] = mapped_column(Boolean)
    checks: Mapped[dict] = mapped_column(JSON)
    score: Mapped[float | None] = mapped_column(Float, nullable=True)


def default_engine(url: str | None = None):
    url = url or os.environ.get("EVAL_DB_URL", "sqlite:///./evals.db")
    return create_engine(url, future=True)


def init_db(engine) -> None:
    Base.metadata.create_all(engine)


def save_run(session: Session, result: SuiteResult) -> int:
    run = SuiteRun(
        suite=result.suite,
        created_at=datetime.now(timezone.utc).isoformat(),
        total=result.total,
        passed=result.passed,
        pass_rate=result.pass_rate,
    )
    session.add(run)
    session.flush()
    for case in result.results:
        session.add(
            CaseResultRow(
                run_id=run.id,
                case_id=case.case_id,
                passed=case.passed,
                checks=case.checks,
                score=case.score,
            )
        )
    session.commit()
    return run.id


def metrics(session: Session) -> dict:
    runs = session.scalar(select(func.count(SuiteRun.id))) or 0
    cases = session.scalar(select(func.count(CaseResultRow.id))) or 0
    passed = session.scalar(select(func.count(CaseResultRow.id)).where(CaseResultRow.passed.is_(True))) or 0
    return {
        "runs": runs,
        "cases": cases,
        "passed": passed,
        "pass_rate": (passed / cases) if cases else 0.0,
    }
