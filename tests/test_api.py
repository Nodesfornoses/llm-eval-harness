import os

os.environ.setdefault("EVAL_DB_URL", "sqlite://")

from fastapi.testclient import TestClient  # noqa: E402
from sqlalchemy import create_engine  # noqa: E402
from sqlalchemy.orm import Session  # noqa: E402
from sqlalchemy.pool import StaticPool  # noqa: E402

from app import api, db  # noqa: E402


def make_client() -> TestClient:
    engine = create_engine("sqlite://", connect_args={"check_same_thread": False}, poolclass=StaticPool)
    db.init_db(engine)

    def override():
        with Session(engine) as session:
            yield session

    api.app.dependency_overrides[api.get_db] = override
    return TestClient(api.app)


def test_health():
    client = make_client()
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_run_suite_and_metrics():
    client = make_client()
    payload = {
        "name": "demo",
        "cases": [
            {"id": "a", "output": "clean text", "contains": ["clean"]},
            {"id": "b", "output": "dirty text", "banned": ["dirty"]},
        ],
    }
    r = client.post("/api/run", json=payload)
    assert r.status_code == 200
    body = r.json()
    assert body["total"] == 2 and body["passed"] == 1 and body["pass_rate"] == 0.5

    m = client.get("/api/metrics").json()
    assert m["runs"] == 1 and m["cases"] == 2 and m["passed"] == 1
