from __future__ import annotations

import csv
import json
from pathlib import Path

from career_checker.core.models import QuestionResult, WeakPointRecord


def build_study_recommendations(results: list[QuestionResult], config_path: Path, limit: int = 5) -> list[str]:
    recommendations_map = json.loads(config_path.read_text(encoding="utf-8"))
    items: list[str] = []
    for result in sorted(results, key=lambda item: item.score_result.total_score):
        if result.score_result.passed:
            continue
        lookup_key = f"{result.category}:{result.subcategory}"
        for suggestion in recommendations_map.get(lookup_key, []):
            if suggestion not in items:
                items.append(suggestion)
            if len(items) == limit:
                return items
    return items


def build_category_scores(results: list[QuestionResult]) -> dict[str, int]:
    grouped: dict[str, list[int]] = {}
    for result in results:
        grouped.setdefault(result.category, []).append(result.score_result.total_score)
    return {category: int(sum(scores) / len(scores)) for category, scores in grouped.items()}


def write_daily_report(
    report_path: Path,
    report_date: str,
    mode: str,
    results: list[QuestionResult],
    recommendations: list[str],
    weak_points: list[WeakPointRecord],
) -> None:
    lines = [
        f"# Daily Report - {report_date}",
        "",
        "## 今日模式",
        "",
        f"- `{mode}`",
        "",
        "## 题目结果",
        "",
        "| 分类 | 题号 | 分数 | 是否通过 |",
        "| --- | --- | --- | --- |",
    ]
    for result in results:
        lines.append(
            f"| {result.category} | {result.question_id} | {result.score_result.total_score} | {'是' if result.score_result.passed else '否'} |"
        )

    lines.extend(["", "## 今日薄弱点", ""])
    for result in results:
        if not result.score_result.passed:
            lines.append(f"- {result.category} / {result.subcategory} / {'; '.join(result.score_result.weak_reasons)}")

    lines.extend(["", "## 今日学习建议", ""])
    for suggestion in recommendations:
        lines.append(f"- {suggestion}")

    lines.extend(["", "## 明日复查优先项", ""])
    for item in weak_points:
        lines.append(f"- {item.category} / {item.subcategory} / {item.question_id} / fail_count={item.fail_count}")

    report_path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def append_score_history(
    csv_path: Path,
    report_date: str,
    mode: str,
    total_score: int,
    failed_count: int,
    category_scores: dict[str, int],
) -> None:
    exists = csv_path.exists()
    with csv_path.open("a", encoding="utf-8", newline="") as handle:
        writer = csv.writer(handle)
        if not exists:
            writer.writerow(["date", "mode", "total_score", "failed_count", "category_scores_json"])
        writer.writerow([report_date, mode, str(total_score), str(failed_count), json.dumps(category_scores, ensure_ascii=False)])


def update_todo_markdown(todo_path: Path, weak_points: list[WeakPointRecord]) -> None:
    lines = ["# Weak Points Todo", ""]
    for item in weak_points:
        lines.append(f"- [ ] {item.category} / {item.subcategory} / {item.question_id} / fail_count={item.fail_count}")
    todo_path.write_text("\n".join(lines) + "\n", encoding="utf-8")
