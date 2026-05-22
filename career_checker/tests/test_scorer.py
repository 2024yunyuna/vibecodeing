from career_checker.core.models import AnswerSlot, Question
from career_checker.core.scorer import score_question


def test_score_single_choice_returns_full_marks_on_exact_match():
    question = Question(
        id="php_001",
        category="php",
        subcategory="array-functions",
        difficulty="junior",
        question_type="single_choice",
        prompt="Which function counts array items?",
        context=None,
        options=["sort", "count", "implode", "reset"],
        reference_answer={"correct_options": ["count"]},
        scoring={"total": 100, "pass_score": 85},
        review_rules={"retry_until_passed": True, "priority_on_fail": "medium"},
    )
    result = score_question(question, ["count"])
    assert result.total_score == 100
    assert result.passed is True


def test_score_multiple_choice_deducts_for_wrong_selection():
    question = Question(
        id="git_001",
        category="git_collab",
        subcategory="history-rewrite",
        difficulty="junior_plus",
        question_type="multiple_choice",
        prompt="Which commands rewrite history?",
        context=None,
        options=["git rebase", "git cherry-pick", "git reset --soft", "git fetch"],
        reference_answer={"correct_options": ["git rebase", "git reset --soft"]},
        scoring={"total": 100, "pass_score": 85},
        review_rules={"retry_until_passed": True, "priority_on_fail": "medium"},
    )
    result = score_question(question, ["git rebase", "git fetch"])
    assert result.total_score == 50
    assert result.passed is False


def test_score_structured_short_answer_uses_slots_keywords_and_penalties():
    question = Question(
        id="ssh_001",
        category="ssh_deploy",
        subcategory="publickey",
        difficulty="junior_plus",
        question_type="structured_short_answer",
        prompt="Permission denied (publickey) 时怎么排查？",
        context=None,
        answer_template=[
            AnswerSlot(slot="possible_causes", label="可能原因"),
            AnswerSlot(slot="troubleshooting_steps", label="排查步骤"),
            AnswerSlot(slot="fix_plan", label="修复方案"),
        ],
        reference_answer={},
        scoring={
            "total": 100,
            "pass_score": 85,
            "slots": [
                {"slot": "possible_causes", "weight": 30, "keywords": ["authorized_keys", "权限", "私钥"]},
                {"slot": "troubleshooting_steps", "weight": 50, "keywords": ["ssh -v", "检查权限", "检查配置"]},
                {"slot": "fix_plan", "weight": 20, "keywords": ["修正密钥", "重载 sshd"]},
            ],
            "penalties": [{"if_contains": ["重启服务器试试"], "deduct": 10, "reason": "排查路径粗暴"}],
        },
        review_rules={"retry_until_passed": True, "priority_on_fail": "high"},
    )
    result = score_question(
        question,
        {
            "possible_causes": "authorized_keys 权限不对或私钥不匹配",
            "troubleshooting_steps": "先 ssh -v，再检查权限和 sshd 配置",
            "fix_plan": "重启服务器试试",
        },
    )
    assert result.total_score == 70
    assert result.passed is False
    assert "排查路径粗暴" in result.weak_reasons
