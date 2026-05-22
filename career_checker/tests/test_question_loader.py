import json
from pathlib import Path

import pytest

from career_checker.core.question_loader import QuestionBankValidationError, load_categories, load_questions


def write_json(path: Path, payload) -> None:
    path.write_text(json.dumps(payload, indent=2) + "\n", encoding="utf-8")


def test_load_categories_returns_ids_and_templates(tmp_path: Path):
    config_dir = tmp_path / "config"
    config_dir.mkdir()
    write_json(
        config_dir / "categories.json",
        [
            {"id": "php", "label": "PHP 语言基础", "template": "bug_analysis"},
            {"id": "database", "label": "数据库与 SQL", "template": "risk_plan"},
        ],
    )
    categories = load_categories(config_dir / "categories.json")
    assert [item["id"] for item in categories] == ["php", "database"]


def test_load_questions_builds_question_objects(tmp_path: Path):
    question_dir = tmp_path / "question_bank"
    question_dir.mkdir()
    write_json(
        question_dir / "php.json",
        [
            {
                "id": "php_001",
                "category": "php",
                "subcategory": "array-functions",
                "difficulty": "junior",
                "question_type": "single_choice",
                "prompt": "Which function counts array items?",
                "options": ["sort", "count", "implode", "reset"],
                "reference_answer": {"correct_options": ["count"]},
                "scoring": {"total": 100, "pass_score": 85},
                "review_rules": {"retry_until_passed": True, "priority_on_fail": "medium"},
            }
        ],
    )
    questions = load_questions(question_dir)
    assert len(questions) == 1
    assert questions[0].id == "php_001"


def test_load_questions_rejects_duplicate_ids(tmp_path: Path):
    question_dir = tmp_path / "question_bank"
    question_dir.mkdir()
    payload = [
        {
            "id": "dup_001",
            "category": "php",
            "subcategory": "a",
            "difficulty": "junior",
            "question_type": "single_choice",
            "prompt": "A",
            "options": ["a"],
            "reference_answer": {"correct_options": ["a"]},
            "scoring": {"total": 100, "pass_score": 85},
            "review_rules": {"retry_until_passed": True, "priority_on_fail": "medium"},
        },
        {
            "id": "dup_001",
            "category": "php",
            "subcategory": "b",
            "difficulty": "junior",
            "question_type": "single_choice",
            "prompt": "B",
            "options": ["a"],
            "reference_answer": {"correct_options": ["a"]},
            "scoring": {"total": 100, "pass_score": 85},
            "review_rules": {"retry_until_passed": True, "priority_on_fail": "medium"},
        },
    ]
    write_json(question_dir / "php.json", payload)
    with pytest.raises(QuestionBankValidationError, match="Duplicate question id: dup_001"):
        load_questions(question_dir)
