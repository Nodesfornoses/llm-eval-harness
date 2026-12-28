# llm-eval-harness

Structured evaluation harness for LLM outputs — **FastAPI + Pydantic + SQLAlchemy + Pytest**.

- deterministic graders (`exact_match`, `contains`, `no_banned`, `word_count`)
- weighted **rubric scoring** (0-10 per criterion → 0-100)
- **fact-check retry loop** (`evaluate_with_retry`) with attempt log
- **SQL persistence** (SQLite by default, any SQLAlchemy URL via `EVAL_DB_URL`)
- **pass/fail metrics** (`/api/metrics`)

## Quick start

```bash
python -m pip install -e ".[dev]"
pytest
python -m app run examples/suite.json
```

Example run output (`examples/suite.json`):

```json
{
  "suite": "affiliate-page-qa",
  "total": 3,
  "passed": 2,
  "pass_rate": 0.6666666666666666,
  "results": [
    {"case_id": "title-mentions-site", "passed": true,
     "checks": {"contains": true, "no_banned": true, "word_count": true}, "score": 86.66},
    {"case_id": "affiliate-disclosure", "passed": true,
     "checks": {"contains": true, "no_banned": true}, "score": 95.0},
    {"case_id": "banned-phrase-check", "passed": false,
     "checks": {"no_banned": false}, "score": null}
  ]
}
```

## FastAPI

```bash
uvicorn app.api:app --reload
```

| Route | Method | Purpose |
|---|---|---|
| `/health` | GET | health check |
| `/api/run` | POST | run a `Suite` (JSON) → `SuiteResult`, saves run + case rows |
| `/api/metrics` | GET | aggregate `{runs, cases, passed, pass_rate}` from SQL |

## Layout

```
app/schemas.py   Pydantic models (EvalCase, Rubric, Suite, results)
app/graders.py   deterministic checks + rubric weighting
app/service.py   run_suite + evaluate_with_retry (fact-check retry loop)
app/db.py        SQLAlchemy models, save_run, metrics
app/api.py       FastAPI app
app/__main__.py  CLI
tests/           10 pytest tests (graders, service, API)
```

## Docker

```bash
docker build -t llm-eval-harness .
docker run --rm -p 8000:8000 llm-eval-harness
```

## CI

`.github/workflows/ci.yml` — installs the package, runs `pytest`, lints imports.
