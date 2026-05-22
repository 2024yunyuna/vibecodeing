from __future__ import annotations

import json
from pathlib import Path

from career_checker.core.models import AnswerSlot, Question


class QuestionBankValidationError(ValueError):
    pass


def load_categories(categories_path: Path) -> list[dict]:
    payload = json.loads(categories_path.read_text(encoding="utf-8"))
    if not isinstance(payload, list):
        raise QuestionBankValidationError("categories.json must contain a list")
    for item in payload:
        if "id" not in item or "label" not in item or "template" not in item:
            raise QuestionBankValidationError(f"Invalid category entry: {item}")
    return payload


def load_questions(question_dir: Path) -> list[Question]:
    seen_ids: set[str] = set()
    questions: list[Question] = []
    for json_path in sorted(question_dir.glob("*.json")):
        payload = json.loads(json_path.read_text(encoding="utf-8"))
        if not isinstance(payload, list):
            raise QuestionBankValidationError(f"{json_path.name} must contain a list")
        for raw in payload:
            question_id = raw["id"]
            if question_id in seen_ids:
                raise QuestionBankValidationError(f"Duplicate question id: {question_id}")
            seen_ids.add(question_id)
            answer_template = [
                AnswerSlot(slot=item["slot"], label=item["label"], required=item.get("required", True))
                for item in raw.get("answer_template", [])
            ]
            questions.append(
                Question(
                    id=raw["id"],
                    category=raw["category"],
                    subcategory=raw["subcategory"],
                    difficulty=raw["difficulty"],
                    question_type=raw["question_type"],
                    prompt=raw["prompt"],
                    context=raw.get("context"),
                    options=raw.get("options", []),
                    answer_template=answer_template,
                    reference_answer=raw.get("reference_answer", {}),
                    scoring=raw.get("scoring", {}),
                    review_rules=raw.get("review_rules", {}),
                )
            )
    return questions
