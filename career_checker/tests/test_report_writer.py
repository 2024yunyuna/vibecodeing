import csv
import json
from pathlib import Path

from career_checker.core.models import QuestionResult, ScoreResult, WeakPointRecord
from career_checker.core.report_writer import (
    append_score_history,
    build_category_scores,
    build_study_recommendations,
    update_todo_markdown,
    write_daily_report,
)


def test_build_study_recommendations_uses_failed_subcategories(tmp_path: Path):
    config_path = tmp_path / "study_recommendations.json"
    config_path.write_text(json.dumps({"database:indexes": ["复习联合索引最左匹配"]}, ensure_ascii=False) + "\n", encoding="utf-8")
    results = [QuestionResult("db_001", "database", "indexes", ScoreResult(70, False, ["遗漏了关键点"]))]
    recommendations = build_study_recommendations(results, config_path, limit=3)
    assert recommendations[0] == "复习联合索引最左匹配"


def test_write_daily_report_outputs_markdown_sections(tmp_path: Path):
    report_path = tmp_path / "daily_report_2026-05-21.md"
    results = [QuestionResult("db_001", "database", "indexes", ScoreResult(70, False, ["遗漏了关键点"]))]
    weak_points = [WeakPointRecord("db_001", "database", "indexes", "learning", 1, 70, "2026-05-21", "2026-05-21", "medium")]
    write_daily_report(report_path, "2026-05-21", "review", results, ["复习联合索引最左匹配"], weak_points)
    body = report_path.read_text(encoding="utf-8")
    assert "## 今日模式" in body
    assert "## 今日薄弱点" in body
    assert "## 今日学习建议" in body


def test_append_score_history_writes_rows(tmp_path: Path):
    csv_path = tmp_path / "score_history.csv"
    append_score_history(csv_path, "2026-05-21", "review", 70, 1, {"database": 70})
    rows = list(csv.reader(csv_path.open("r", encoding="utf-8")))
    assert rows[0] == ["date", "mode", "total_score", "failed_count", "category_scores_json"]
    assert rows[1] == ["2026-05-21", "review", "70", "1", "{\"database\": 70}"]


def test_build_category_scores_groups_by_category_average():
    results = [
        QuestionResult("db_001", "database", "indexes", ScoreResult(70, False, ["遗漏了关键点"])),
        QuestionResult("db_002", "database", "transactions", ScoreResult(90, True, [])),
    ]
    assert build_category_scores(results) == {"database": 80}


def test_update_todo_markdown_lists_current_weak_points(tmp_path: Path):
    todo_path = tmp_path / "todo.md"
    weak_points = [
        WeakPointRecord("ssh_001", "ssh_deploy", "publickey", "reviewing", 2, 60, "2026-05-20", "2026-05-21", "high")
    ]
    update_todo_markdown(todo_path, weak_points)
    body = todo_path.read_text(encoding="utf-8")
    assert "- [ ] ssh_deploy / publickey / ssh_001 / fail_count=2" in body
