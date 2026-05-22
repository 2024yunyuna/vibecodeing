from __future__ import annotations

import argparse
import sys
from datetime import date
from pathlib import Path

CURRENT_FILE_DIR = Path(__file__).resolve().parent
PROJECT_ROOT = CURRENT_FILE_DIR.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from career_checker.core.question_loader import load_categories, load_questions
from career_checker.core.quiz_session import run_session
from career_checker.core.report_writer import append_score_history, build_category_scores, build_study_recommendations, update_todo_markdown, write_daily_report
from career_checker.core.review_manager import (
    apply_results_to_weak_points,
    determine_session_mode,
    initialize_progress_files,
    load_state_bundle,
    save_state_bundle,
    select_questions,
)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the PHP fullstack level checker.")
    parser.add_argument("--base-dir", default=None, help="Override the career_checker base directory.")
    parser.add_argument("--date", default=None, help="Override report date in YYYY-MM-DD format.")
    return parser


def main() -> int:
    args = build_parser().parse_args()
    base_dir = Path(args.base_dir) if args.base_dir else Path(__file__).resolve().parent
    progress_dir = base_dir / "progress"
    report_date = args.date or date.today().isoformat()

    initialize_progress_files(progress_dir)
    category_ids = {item["id"] for item in load_categories(base_dir / "config" / "categories.json")}
    questions = [item for item in load_questions(base_dir / "question_bank") if item.category in category_ids]

    weak_points, state = load_state_bundle(progress_dir)
    mode = determine_session_mode(weak_points)
    selected_questions = select_questions(mode, questions, weak_points)
    results = run_session(selected_questions)
    weak_points = apply_results_to_weak_points(weak_points, results, today=report_date)
    state = {"last_mode": mode, "last_run_date": report_date}
    save_state_bundle(progress_dir, weak_points, state)

    recommendations = build_study_recommendations(results, base_dir / "config" / "study_recommendations.json")
    category_scores = build_category_scores(results)
    write_daily_report(progress_dir / f"daily_report_{report_date}.md", report_date, mode, results, recommendations, weak_points)
    append_score_history(
        progress_dir / "score_history.csv",
        report_date=report_date,
        mode=mode,
        total_score=sum(item.score_result.total_score for item in results),
        failed_count=sum(1 for item in results if not item.score_result.passed),
        category_scores=category_scores,
    )
    update_todo_markdown(progress_dir / "todo.md", weak_points)

    print(f"Mode: {mode}")
    print(f"Questions: {len(selected_questions)}")
    print(f"Failed: {sum(1 for item in results if not item.score_result.passed)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
