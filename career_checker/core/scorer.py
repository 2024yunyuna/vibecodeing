from __future__ import annotations

from career_checker.core.models import Question, ScoreResult


def _normalize_text(value: str) -> str:
    return value.strip().lower()


def _score_single_or_multi_choice(question: Question, answers: list[str]) -> ScoreResult:
    correct = {_normalize_text(item) for item in question.reference_answer["correct_options"]}
    selected = {_normalize_text(item) for item in answers}
    hit_count = len(correct & selected)
    miss_count = len(correct - selected)
    wrong_count = len(selected - correct)
    total_slots = max(len(correct), 1)
    raw_score = int((hit_count / total_slots) * question.scoring["total"])
    raw_score = max(raw_score, 0)
    weak_reasons = []
    if miss_count:
        weak_reasons.append("遗漏了正确选项")
    if wrong_count:
        weak_reasons.append("选择了错误选项")
    return ScoreResult(total_score=raw_score, passed=raw_score >= question.scoring["pass_score"], weak_reasons=weak_reasons)


def _score_structured_answer(question: Question, answers: dict[str, str]) -> ScoreResult:
    total_score = 0
    weak_reasons: list[str] = []
    matched_keywords: dict[str, list[str]] = {}
    full_text = " ".join(answers.values())
    for slot_rule in question.scoring.get("slots", []):
        slot_name = slot_rule["slot"]
        slot_answer = answers.get(slot_name, "")
        slot_hits = [kw for kw in slot_rule["keywords"] if kw.lower() in slot_answer.lower()]
        matched_keywords[slot_name] = slot_hits
        if slot_hits:
            total_score += slot_rule["weight"]
        else:
            weak_reasons.append(f"{slot_name} 缺少关键点")
    for penalty in question.scoring.get("penalties", []):
        if any(item.lower() in full_text.lower() for item in penalty["if_contains"]):
            total_score -= penalty["deduct"]
            weak_reasons.append(penalty["reason"])
    total_score = max(min(total_score, question.scoring["total"]), 0)
    return ScoreResult(
        total_score=total_score,
        passed=total_score >= question.scoring["pass_score"],
        weak_reasons=weak_reasons,
        matched_keywords=matched_keywords,
    )


def score_question(question: Question, raw_answer) -> ScoreResult:
    if question.question_type in {"single_choice", "multiple_choice", "command_fill"}:
        return _score_single_or_multi_choice(question, raw_answer)
    if question.question_type == "structured_short_answer":
        return _score_structured_answer(question, raw_answer)
    raise ValueError(f"Unsupported question_type: {question.question_type}")
