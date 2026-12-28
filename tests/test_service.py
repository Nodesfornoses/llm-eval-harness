from app.schemas import EvalCase, Suite
from app.service import evaluate_with_retry, run_suite


def test_run_suite_pass_rate():
    suite = Suite(
        name="s",
        cases=[
            EvalCase(id="ok", output="good answer", contains=["good"]),
            EvalCase(id="bad", output="bad answer", contains=["good"]),
        ],
    )
    res = run_suite(suite)
    assert res.total == 2
    assert res.passed == 1
    assert res.pass_rate == 0.5


def test_retry_loop_eventually_passes():
    case = EvalCase(id="c", output="draft", contains=["clean"])
    calls = {"n": 0}

    def regenerate(prev: str, attempt: int) -> str:
        calls["n"] += 1
        return "clean answer"

    res = evaluate_with_retry(case, regenerate=regenerate, max_attempts=3)
    assert res.case.passed
    assert res.attempts == 2
    assert calls["n"] == 1


def test_retry_loop_gives_up_after_max_attempts():
    case = EvalCase(id="c", output="draft", contains=["clean"])
    res = evaluate_with_retry(case, regenerate=lambda prev, attempt: "still dirty", max_attempts=3)
    assert not res.case.passed
    assert res.attempts == 3
    assert len(res.attempts_log) == 3
