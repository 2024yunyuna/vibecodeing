from __future__ import annotations

import csv
import json
from dataclasses import asdict
from pathlib import Path

from career_checker.core.models import Question, QuestionResult, WeakPointRecord


def initialize_progress_files(progress_dir: Path) -> None:
    progress_dir.mkdir(parents=True, exist_ok=True)
    weak_points_path = progress_dir / "weak_points.json"
    state_path = progress_dir / "state.json"
    score_history_path = progress_dir / "score_history.csv"
    todo_path = progress_dir / "todo.md"

    if not weak_points_path.exists():
        weak_points_path.write_text("[]\n", encoding="utf-8")
    if not state_path.exists():
        state_path.write_text(
            json.dumps({"last_mode": None, "last_run_date": None}, indent=2) + "\n",
            encoding="utf-8",
        )
    if not score_history_path.exists():
        with score_history_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["date", "mode", "total_score", "failed_count", "category_scores_json"])
    if not todo_path.exists():
        todo_path.write_text("# Weak Points Todo\n\n", encoding="utf-8")


def load_state_bundle(progress_dir: Path) -> tuple[list[WeakPointRecord], dict]:
    weak_points_raw = json.loads((progress_dir / "weak_points.json").read_text(encoding="utf-8"))
    state = json.loads((progress_dir / "state.json").read_text(encoding="utf-8"))
    weak_points = [WeakPointRecord(**item) for item in weak_points_raw]
    return weak_points, state


def save_state_bundle(progress_dir: Path, weak_points: list[WeakPointRecord], state: dict) -> None:
    (progress_dir / "weak_points.json").write_text(
        json.dumps([asdict(item) for item in weak_points], indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (progress_dir / "state.json").write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def determine_session_mode(weak_points: list[WeakPointRecord]) -> str:
    return "review" if weak_points else "new"


def select_questions(mode: str, all_questions: list[Question], weak_points: list[WeakPointRecord]) -> list[Question]:
    if mode == "review":
        ranked_weak_ids = [
            item.question_id
            for item in sorted(weak_points, key=lambda item: (-item.fail_count, item.last_score, item.last_reviewed_at, item.priority))
        ]
        question_map = {item.id: item for item in all_questions}
        return [question_map[item_id] for item_id in ranked_weak_ids if item_id in question_map]

    per_category: dict[str, Question] = {}
    for question in sorted(all_questions, key=lambda item: (item.category, item.id)):
        per_category.setdefault(question.category, question)
    return sorted(per_category.values(), key=lambda item: item.category)


def apply_results_to_weak_points(existing: list[WeakPointRecord], results: list[QuestionResult], today: str) -> list[WeakPointRecord]:
    weak_map = {item.question_id: item for item in existing}
    for result in results:
        if result.score_result.passed:
            weak_map.pop(result.question_id, None)
            continue
        prev = weak_map.get(result.question_id)
        weak_map[result.question_id] = WeakPointRecord(
            question_id=result.question_id,
            category=result.category,
            subcategory=result.subcategory,
            status="reviewing" if prev else "learning",
            fail_count=(prev.fail_count + 1) if prev else 1,
            last_score=result.score_result.total_score,
            first_failed_at=prev.first_failed_at if prev else today,
            last_reviewed_at=today,
            priority="high" if result.score_result.total_score < 60 else "medium",
        )
    return sorted(weak_map.values(), key=lambda item: (-item.fail_count, item.last_score, item.question_id))
