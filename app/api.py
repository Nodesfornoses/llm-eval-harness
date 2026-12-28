"""FastAPI HTTP API for the evaluation harness."""

from __future__ import annotations

from fastapi import Depends, FastAPI
from sqlalchemy.orm import Session

from . import db
from .schemas import Suite, SuiteResult
from .service import run_suite

engine = db.default_engine()
db.init_db(engine)

app = FastAPI(title="llm-eval-harness", version="0.1.0")


def get_db():
    with Session(engine) as session:
        yield session


@app.get("/health")
def health() -> dict:
    return {"status": "ok"}


@app.post("/api/run", response_model=SuiteResult)
def api_run(suite: Suite, session: Session = Depends(get_db)) -> SuiteResult:
    result = run_suite(suite)
    db.save_run(session, result)
    return result


@app.get("/api/metrics")
def api_metrics(session: Session = Depends(get_db)) -> dict:
    return db.metrics(session)
