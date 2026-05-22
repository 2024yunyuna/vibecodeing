from pathlib import Path

from career_checker.core.models import Question, QuestionResult, ScoreResult, WeakPointRecord
from career_checker.core.review_manager import (
    apply_results_to_weak_points,
    determine_session_mode,
    load_state_bundle,
    save_state_bundle,
    select_questions,
)


def test_determine_session_mode_returns_review_when_weak_points_exist():
    weak_points = [
        WeakPointRecord(
            question_id="ssh_001",
            category="ssh_deploy",
            subcategory="publickey",
            status="reviewing",
            fail_count=2,
            last_score=70,
            first_failed_at="2026-05-20",
            last_reviewed_at="2026-05-20",
            priority="high",
        )
    ]
    assert determine_session_mode(weak_points) == "review"


def test_select_questions_uses_all_categories_when_no_weak_points():
    questions = [
        Question(
            "php_001",
            "php",
            "array-functions",
            "junior",
            "single_choice",
            "Q1",
            None,
            reference_answer={"correct_options": ["count"]},
            scoring={"total": 100, "pass_score": 85},
            review_rules={},
        ),
        Question(
            "db_001",
            "database",
            "indexes",
            "junior_plus",
            "single_choice",
            "Q2",
            None,
            reference_answer={"correct_options": ["EXPLAIN"]},
            scoring={"total": 100, "pass_score": 85},
            review_rules={},
        ),
    ]
    selected = select_questions("new", questions, [])
    assert [item.id for item in selected] == ["db_001", "php_001"]


def test_apply_results_to_weak_points_adds_failed_questions_and_removes_passed_ones():
    existing = [
        WeakPointRecord("ssh_001", "ssh_deploy", "publickey", "reviewing", 1, 60, "2026-05-20", "2026-05-20", "high")
    ]
    results = [
        QuestionResult("ssh_001", "ssh_deploy", "publickey", ScoreResult(90, True, [])),
        QuestionResult("db_001", "database", "indexes", ScoreResult(70, False, ["遗漏了关键点"])),
    ]
    updated = apply_results_to_weak_points(existing, results, today="2026-05-21")
    assert [item.question_id for item in updated] == ["db_001"]


def test_load_and_save_state_bundle_round_trip(tmp_path: Path):
    progress_dir = tmp_path / "progress"
    progress_dir.mkdir()
    weak_points = [
        WeakPointRecord("ssh_001", "ssh_deploy", "publickey", "reviewing", 2, 70, "2026-05-20", "2026-05-21", "high")
    ]
    save_state_bundle(progress_dir, weak_points, {"last_mode": "review", "last_run_date": "2026-05-21"})
    loaded_weak_points, loaded_state = load_state_bundle(progress_dir)
    assert loaded_weak_points[0].question_id == "ssh_001"
    assert loaded_state["last_mode"] == "review"
