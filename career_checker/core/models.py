from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass
class AnswerSlot:
    slot: str
    label: str
    required: bool = True


@dataclass
class Question:
    id: str
    category: str
    subcategory: str
    difficulty: str
    question_type: str
    prompt: str
    context: str | None
    options: list[str] = field(default_factory=list)
    answer_template: list[AnswerSlot] = field(default_factory=list)
    reference_answer: dict[str, Any] = field(default_factory=dict)
    scoring: dict[str, Any] = field(default_factory=dict)
    review_rules: dict[str, Any] = field(default_factory=dict)


@dataclass
class ScoreResult:
    total_score: int
    passed: bool
    weak_reasons: list[str]
    matched_keywords: dict[str, list[str]] = field(default_factory=dict)


@dataclass
class QuestionResult:
    question_id: str
    category: str
    subcategory: str
    score_result: ScoreResult


@dataclass
class WeakPointRecord:
    question_id: str
    category: str
    subcategory: str
    status: str
    fail_count: int
    last_score: int
    first_failed_at: str
    last_reviewed_at: str
    priority: str
