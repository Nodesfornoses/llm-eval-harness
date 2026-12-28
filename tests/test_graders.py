from app.graders import (
    check_contains,
    check_exact,
    check_no_banned,
    check_word_count,
    grade_case,
    rubric_total,
)
from app.schemas import EvalCase, Rubric


def test_exact_match():
    assert check_exact(" hello ", "hello")
    assert not check_exact("hello", "world")


def test_contains_and_banned():
    assert check_contains("We use FastAPI and Pydantic", ["fastapi", "pydantic"])
    assert not check_contains("We use Flask", ["fastapi"])
    assert check_no_banned("clean copy", ["guaranteed"])
    assert not check_no_banned("GUARANTEED results", ["guaranteed"])


def test_word_count():
    assert check_word_count("a b c", 2, 5)
    assert not check_word_count("a b", 3, None)
    assert not check_word_count("a b c d e f", None, 5)


def test_rubric_total_weighted():
    rubric = Rubric(name="r", criteria=["a", "b"], weights=[3, 1])
    assert abs(rubric_total(rubric, [10, 0]) - 75.0) < 1e-9
    assert rubric_total(None, [1, 2]) is None
    assert rubric_total(rubric, [1]) is None


def test_grade_case_pass_and_fail():
    rubric = Rubric(name="r", criteria=["a"], weights=[1])
    case = EvalCase(id="c1", output="A clean answer", contains=["clean"], banned=["guaranteed"], rubric_scores=[8])
    res = grade_case(case, rubric)
    assert res.passed
    assert res.score == 80.0

    bad = EvalCase(id="c2", output="A guaranteed answer", banned=["guaranteed"])
    assert not grade_case(bad).passed
