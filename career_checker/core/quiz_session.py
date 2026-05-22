from __future__ import annotations

from career_checker.core.models import Question, QuestionResult
from career_checker.core.scorer import score_question


def collect_answer(question: Question, input_fn=input):
    if question.question_type in {"single_choice", "multiple_choice", "command_fill"}:
        valid_options = {item.strip() for item in question.options}
        while True:
            raw = input_fn(f"{question.prompt}\n> ").strip()
            answers = [item.strip() for item in raw.split(",") if item.strip()]
            if answers and all(item in valid_options for item in answers):
                return answers

    if question.question_type == "structured_short_answer":
        answers: dict[str, str] = {}
        for slot in question.answer_template:
            while True:
                value = input_fn(f"{slot.label}: ").strip()
                if value or not slot.required:
                    answers[slot.slot] = value
                    break
        return answers

    raise ValueError(f"Unsupported question_type: {question.question_type}")


def run_session(questions: list[Question], input_fn=input) -> list[QuestionResult]:
    results: list[QuestionResult] = []
    for question in questions:
        raw_answer = collect_answer(question, input_fn=input_fn)
        score_result = score_question(question, raw_answer)
        results.append(
            QuestionResult(
                question_id=question.id,
                category=question.category,
                subcategory=question.subcategory,
                score_result=score_result,
            )
        )
    return results
