from career_checker.core.models import AnswerSlot, Question
from career_checker.core.quiz_session import collect_answer, run_session


def test_collect_answer_for_structured_question_reads_each_slot():
    question = Question(
        id="ssh_001",
        category="ssh_deploy",
        subcategory="publickey",
        difficulty="junior_plus",
        question_type="structured_short_answer",
        prompt="Q",
        context=None,
        answer_template=[
            AnswerSlot(slot="possible_causes", label="可能原因"),
            AnswerSlot(slot="troubleshooting_steps", label="排查步骤"),
        ],
        reference_answer={},
        scoring={"total": 100, "pass_score": 85, "slots": []},
        review_rules={},
    )
    replies = iter(["权限不对", "先 ssh -v"])
    answer = collect_answer(question, input_fn=lambda _: next(replies))
    assert answer == {"possible_causes": "权限不对", "troubleshooting_steps": "先 ssh -v"}


def test_collect_answer_reprompts_when_required_slot_is_empty():
    question = Question(
        id="ssh_002",
        category="ssh_deploy",
        subcategory="publickey",
        difficulty="junior_plus",
        question_type="structured_short_answer",
        prompt="Q",
        context=None,
        answer_template=[AnswerSlot(slot="possible_causes", label="可能原因")],
        reference_answer={},
        scoring={"total": 100, "pass_score": 85, "slots": []},
        review_rules={},
    )
    replies = iter(["", "authorized_keys 权限不对"])
    answer = collect_answer(question, input_fn=lambda _: next(replies))
    assert answer == {"possible_causes": "authorized_keys 权限不对"}


def test_collect_answer_reprompts_on_invalid_choice():
    question = Question(
        id="php_001",
        category="php",
        subcategory="array-functions",
        difficulty="junior",
        question_type="single_choice",
        prompt="Q",
        context=None,
        options=["sort", "count", "implode", "reset"],
        reference_answer={"correct_options": ["count"]},
        scoring={"total": 100, "pass_score": 85},
        review_rules={},
    )
    replies = iter(["bad", "count"])
    answer = collect_answer(question, input_fn=lambda _: next(replies))
    assert answer == ["count"]


def test_run_session_scores_selected_questions_and_returns_results():
    question = Question(
        id="php_001",
        category="php",
        subcategory="array-functions",
        difficulty="junior",
        question_type="single_choice",
        prompt="Q",
        context=None,
        options=["sort", "count", "implode", "reset"],
        reference_answer={"correct_options": ["count"]},
        scoring={"total": 100, "pass_score": 85},
        review_rules={},
    )
    answers = iter(["count"])
    results = run_session([question], input_fn=lambda _: next(answers))
    assert len(results) == 1
    assert results[0].question_id == "php_001"
    assert results[0].score_result.total_score == 100
