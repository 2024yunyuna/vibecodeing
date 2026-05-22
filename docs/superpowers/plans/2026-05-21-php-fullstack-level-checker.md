# PHP 全栈成长检测器实施计划

> **面向执行型代理：** 必须使用 `superpowers:subagent-driven-development`（推荐）或 `superpowers:executing-plans` 按任务逐步执行本计划。所有步骤使用复选框语法 `- [ ]` 跟踪状态。

**目标：** 构建一个本地 Python CLI 工具，覆盖 14 类 PHP 全栈能力每日检测，优先复查弱项，生成日报与趋势数据，并支持 macOS 开机提醒后手动执行。

**架构：** 工具位于 `career_checker/` 目录，使用 Python 标准库与 `pytest`。入口 `check_level.py` 负责串联题库加载、判分、弱项池状态机、报告输出。题库与规则全部配置化（JSON/Markdown），后续可手工扩展，不依赖 AI 判题引擎。

**技术栈：** Python 3.11+、`pytest`、`argparse`、`dataclasses`、`json`、`csv`、`pathlib`、macOS `launchd`、Shell

---

## 文件结构与职责

- 新增：`career_checker/requirements-dev.txt`（开发依赖）
- 新增：`career_checker/check_level.py`（CLI 入口）
- 新增：`career_checker/core/models.py`（核心数据模型）
- 新增：`career_checker/core/question_loader.py`（题库加载与校验）
- 新增：`career_checker/core/scorer.py`（客观题与结构化简答判分）
- 新增：`career_checker/core/review_manager.py`（弱项池读写、模式切换、抽题）
- 新增：`career_checker/core/report_writer.py`（日报、todo、CSV 趋势）
- 新增：`career_checker/core/quiz_session.py`（交互答题会话）
- 新增：`career_checker/config/categories.json`
- 新增：`career_checker/config/scoring_rules.json`
- 新增：`career_checker/config/study_recommendations.json`
- 新增：`career_checker/question_bank/*.json`（14 类题库）
- 新增：`career_checker/scripts/install_launchd_reminder.sh`
- 新增：`career_checker/scripts/com.zty.career-checker-reminder.plist.template`
- 新增：`career_checker/README.md`
- 新增：`career_checker/tests/test_check_level_cli.py`
- 新增：`career_checker/tests/test_question_loader.py`
- 新增：`career_checker/tests/test_scorer.py`
- 新增：`career_checker/tests/test_review_manager.py`
- 新增：`career_checker/tests/test_report_writer.py`
- 新增：`career_checker/tests/test_quiz_session.py`
- 新增：`career_checker/tests/test_seed_content.py`

## 任务 1：搭建工程骨架与最小可运行入口

**涉及文件：**
- 新增：`career_checker/requirements-dev.txt`
- 新增：`career_checker/check_level.py`
- 新增：`career_checker/core/__init__.py`
- 新增：`career_checker/core/review_manager.py`
- 测试：`career_checker/tests/test_check_level_cli.py`

- [ ] **步骤 1：创建目录与依赖文件**

```bash
cd /Users/zty/Documents/Playground
mkdir -p career_checker/core career_checker/config career_checker/question_bank career_checker/progress career_checker/scripts career_checker/tests
```

`career_checker/requirements-dev.txt`：

```text
pytest==8.3.5
```

- [ ] **步骤 2：先写失败测试**

`career_checker/tests/test_check_level_cli.py`：

```python
from pathlib import Path

from career_checker.check_level import build_parser
from career_checker.core.review_manager import initialize_progress_files


def test_build_parser_has_base_dir_and_date_options():
    parser = build_parser()
    args = parser.parse_args([])
    assert args.base_dir is None
    assert args.date is None


def test_initialize_progress_files_creates_defaults(tmp_path: Path):
    progress_dir = tmp_path / "progress"
    initialize_progress_files(progress_dir)
    assert (progress_dir / "weak_points.json").exists()
    assert (progress_dir / "state.json").exists()
    assert (progress_dir / "score_history.csv").exists()
    assert (progress_dir / "todo.md").exists()
```

- [ ] **步骤 3：执行测试确认失败**

```bash
cd /Users/zty/Documents/Playground
python3 -m pytest career_checker/tests/test_check_level_cli.py -v
```

预期：`ModuleNotFoundError` 或导入失败。

- [ ] **步骤 4：补最小实现**

`career_checker/check_level.py`：

```python
from __future__ import annotations

import argparse


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Run the PHP fullstack level checker.")
    parser.add_argument("--base-dir", default=None, help="Override the career_checker base directory.")
    parser.add_argument("--date", default=None, help="Override report date in YYYY-MM-DD format.")
    return parser


def main() -> int:
    build_parser().parse_args()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
```

`career_checker/core/__init__.py`：

```python
"""Core modules for career checker."""
```

`career_checker/core/review_manager.py`：

```python
from __future__ import annotations

import csv
import json
from pathlib import Path


def initialize_progress_files(progress_dir: Path) -> None:
    progress_dir.mkdir(parents=True, exist_ok=True)
    weak_points_path = progress_dir / "weak_points.json"
    state_path = progress_dir / "state.json"
    score_history_path = progress_dir / "score_history.csv"
    todo_path = progress_dir / "todo.md"

    if not weak_points_path.exists():
        weak_points_path.write_text("[]\n", encoding="utf-8")
    if not state_path.exists():
        state_path.write_text(json.dumps({"last_mode": None, "last_run_date": None}, indent=2) + "\n", encoding="utf-8")
    if not score_history_path.exists():
        with score_history_path.open("w", encoding="utf-8", newline="") as handle:
            writer = csv.writer(handle)
            writer.writerow(["date", "mode", "total_score", "failed_count", "category_scores_json"])
    if not todo_path.exists():
        todo_path.write_text("# Weak Points Todo\n\n", encoding="utf-8")
```

- [ ] **步骤 5：再次运行测试**

```bash
cd /Users/zty/Documents/Playground
python3 -m pytest career_checker/tests/test_check_level_cli.py -v
```

预期：两个测试通过。

- [ ] **步骤 6：提交**

```bash
cd /Users/zty/Documents/Playground
git add career_checker/requirements-dev.txt career_checker/check_level.py career_checker/core/__init__.py career_checker/core/review_manager.py career_checker/tests/test_check_level_cli.py
git commit -m "chore: bootstrap career checker workspace"
```

## 任务 2：实现题库数据模型与加载校验

**涉及文件：**
- 新增：`career_checker/core/models.py`
- 新增：`career_checker/core/question_loader.py`
- 测试：`career_checker/tests/test_question_loader.py`

- [ ] **步骤 1：写失败测试（分类读取、题目读取、重复 ID 拦截）**

`career_checker/tests/test_question_loader.py`：

```python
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
```

- [ ] **步骤 2：运行测试确认失败**

```bash
python3 -m pytest career_checker/tests/test_question_loader.py -v
```

- [ ] **步骤 3：实现数据模型**

`career_checker/core/models.py`：

```python
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any


@dataclass(slots=True)
class AnswerSlot:
    slot: str
    label: str
    required: bool = True


@dataclass(slots=True)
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


@dataclass(slots=True)
class ScoreResult:
    total_score: int
    passed: bool
    weak_reasons: list[str]
    matched_keywords: dict[str, list[str]] = field(default_factory=dict)


@dataclass(slots=True)
class QuestionResult:
    question_id: str
    category: str
    subcategory: str
    score_result: ScoreResult


@dataclass(slots=True)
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
```

- [ ] **步骤 4：实现题库加载器**

`career_checker/core/question_loader.py`：

```python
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
```

- [ ] **步骤 5：运行测试**

```bash
python3 -m pytest career_checker/tests/test_question_loader.py -v
```

- [ ] **步骤 6：提交**

```bash
git add career_checker/core/models.py career_checker/core/question_loader.py career_checker/tests/test_question_loader.py
git commit -m "feat: add question models and loader validation"
```

## 任务 3：实现判分引擎（客观题 + 结构化简答）

**涉及文件：**
- 新增：`career_checker/core/scorer.py`
- 测试：`career_checker/tests/test_scorer.py`

- [ ] **步骤 1：写失败测试**

`career_checker/tests/test_scorer.py`（与设计一致，覆盖单选、多选扣分、结构化简答槽位/扣分）：

```python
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
```

- [ ] **步骤 2：运行失败测试**

```bash
python3 -m pytest career_checker/tests/test_scorer.py -v
```

- [ ] **步骤 3：实现判分器**

`career_checker/core/scorer.py`：

```python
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
    raw_score -= int((wrong_count / total_slots) * question.scoring["total"])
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
            total_score += int(slot_rule["weight"] * len(slot_hits) / len(slot_rule["keywords"]))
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
```

- [ ] **步骤 4：运行测试**

```bash
python3 -m pytest career_checker/tests/test_scorer.py -v
```

- [ ] **步骤 5：提交**

```bash
git add career_checker/core/scorer.py career_checker/tests/test_scorer.py
git commit -m "feat: add scoring engine"
```

## 任务 4：实现弱项池状态机与模式切换

**涉及文件：**
- 修改：`career_checker/core/review_manager.py`
- 测试：`career_checker/tests/test_review_manager.py`

- [ ] **步骤 1：写失败测试（模式、抽题、状态读写、流转）**

`career_checker/tests/test_review_manager.py`：

```python
from pathlib import Path

from career_checker.core.models import Question, QuestionResult, ScoreResult, WeakPointRecord
from career_checker.core.review_manager import (
    apply_results_to_weak_points,
    determine_session_mode,
    load_state_bundle,
    save_state_bundle,
    select_questions,
)


def test_determine_session_mode_returns_review_when_weak_points_exist():
    weak_points = [
        WeakPointRecord(
            question_id="ssh_001",
            category="ssh_deploy",
            subcategory="publickey",
            status="reviewing",
            fail_count=2,
            last_score=70,
            first_failed_at="2026-05-20",
            last_reviewed_at="2026-05-20",
            priority="high",
        )
    ]
    assert determine_session_mode(weak_points) == "review"


def test_select_questions_uses_all_categories_when_no_weak_points():
    questions = [
        Question("php_001", "php", "array-functions", "junior", "single_choice", "Q1", None, reference_answer={"correct_options": ["count"]}, scoring={"total": 100, "pass_score": 85}, review_rules={}),
        Question("db_001", "database", "indexes", "junior_plus", "single_choice", "Q2", None, reference_answer={"correct_options": ["EXPLAIN"]}, scoring={"total": 100, "pass_score": 85}, review_rules={}),
    ]
    selected = select_questions("new", questions, [])
    assert [item.id for item in selected] == ["db_001", "php_001"]


def test_apply_results_to_weak_points_adds_failed_questions_and_removes_passed_ones():
    existing = [
        WeakPointRecord("ssh_001", "ssh_deploy", "publickey", "reviewing", 1, 60, "2026-05-20", "2026-05-20", "high")
    ]
    results = [
        QuestionResult("ssh_001", "ssh_deploy", "publickey", ScoreResult(90, True, [])),
        QuestionResult("db_001", "database", "indexes", ScoreResult(70, False, ["遗漏了关键点"])),
    ]
    updated = apply_results_to_weak_points(existing, results, today="2026-05-21")
    assert [item.question_id for item in updated] == ["db_001"]


def test_load_and_save_state_bundle_round_trip(tmp_path: Path):
    progress_dir = tmp_path / "progress"
    progress_dir.mkdir()
    weak_points = [
        WeakPointRecord("ssh_001", "ssh_deploy", "publickey", "reviewing", 2, 70, "2026-05-20", "2026-05-21", "high")
    ]
    save_state_bundle(progress_dir, weak_points, {"last_mode": "review", "last_run_date": "2026-05-21"})
    loaded_weak_points, loaded_state = load_state_bundle(progress_dir)
    assert loaded_weak_points[0].question_id == "ssh_001"
    assert loaded_state["last_mode"] == "review"
```

- [ ] **步骤 2：运行测试确认失败**

```bash
python3 -m pytest career_checker/tests/test_review_manager.py -v
```

- [ ] **步骤 3：实现 review_manager**

`career_checker/core/review_manager.py`（保留初始化函数，补充下列实现）：

```python
from dataclasses import asdict

# ... initialize_progress_files 保持不变


def load_state_bundle(progress_dir: Path) -> tuple[list[WeakPointRecord], dict]:
    weak_points_raw = json.loads((progress_dir / "weak_points.json").read_text(encoding="utf-8"))
    state = json.loads((progress_dir / "state.json").read_text(encoding="utf-8"))
    weak_points = [WeakPointRecord(**item) for item in weak_points_raw]
    return weak_points, state


def save_state_bundle(progress_dir: Path, weak_points: list[WeakPointRecord], state: dict) -> None:
    (progress_dir / "weak_points.json").write_text(
        json.dumps([asdict(item) for item in weak_points], indent=2, ensure_ascii=False) + "\n",
        encoding="utf-8",
    )
    (progress_dir / "state.json").write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def determine_session_mode(weak_points: list[WeakPointRecord]) -> str:
    return "review" if weak_points else "new"


def select_questions(mode: str, all_questions: list[Question], weak_points: list[WeakPointRecord]) -> list[Question]:
    if mode == "review":
        ranked_weak_ids = [
            item.question_id
            for item in sorted(weak_points, key=lambda item: (-item.fail_count, item.last_score, item.last_reviewed_at, item.priority))
        ]
        question_map = {item.id: item for item in all_questions}
        return [question_map[item_id] for item_id in ranked_weak_ids if item_id in question_map]

    per_category: dict[str, Question] = {}
    for question in sorted(all_questions, key=lambda item: (item.category, item.id)):
        per_category.setdefault(question.category, question)
    return sorted(per_category.values(), key=lambda item: item.category)


def apply_results_to_weak_points(existing: list[WeakPointRecord], results: list[QuestionResult], today: str) -> list[WeakPointRecord]:
    weak_map = {item.question_id: item for item in existing}
    for result in results:
        if result.score_result.passed:
            weak_map.pop(result.question_id, None)
            continue
        prev = weak_map.get(result.question_id)
        weak_map[result.question_id] = WeakPointRecord(
            question_id=result.question_id,
            category=result.category,
            subcategory=result.subcategory,
            status="reviewing" if prev else "learning",
            fail_count=(prev.fail_count + 1) if prev else 1,
            last_score=result.score_result.total_score,
            first_failed_at=prev.first_failed_at if prev else today,
            last_reviewed_at=today,
            priority="high" if result.score_result.total_score < 60 else "medium",
        )
    return sorted(weak_map.values(), key=lambda item: (-item.fail_count, item.last_score, item.question_id))
```

- [ ] **步骤 4：运行测试**

```bash
python3 -m pytest career_checker/tests/test_review_manager.py -v
```

- [ ] **步骤 5：提交**

```bash
git add career_checker/core/review_manager.py career_checker/tests/test_review_manager.py
git commit -m "feat: add weak-point review mode and state persistence"
```

## 任务 5：实现日报、todo 与趋势统计

**涉及文件：**
- 新增：`career_checker/core/report_writer.py`
- 测试：`career_checker/tests/test_report_writer.py`

- [ ] **步骤 1：写失败测试**

`career_checker/tests/test_report_writer.py`：

```python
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
```

- [ ] **步骤 2：运行测试确认失败**

```bash
python3 -m pytest career_checker/tests/test_report_writer.py -v
```

- [ ] **步骤 3：实现 report_writer**

`career_checker/core/report_writer.py`：

```python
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
        lines.append(f"| {result.category} | {result.question_id} | {result.score_result.total_score} | {'是' if result.score_result.passed else '否'} |")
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
```

- [ ] **步骤 4：运行测试**

```bash
python3 -m pytest career_checker/tests/test_report_writer.py -v
```

- [ ] **步骤 5：提交**

```bash
git add career_checker/core/report_writer.py career_checker/tests/test_report_writer.py
git commit -m "feat: add daily report and score trend writer"
```

## 任务 6：实现交互答题会话与 CLI 主流程

**涉及文件：**
- 新增：`career_checker/core/quiz_session.py`
- 修改：`career_checker/check_level.py`
- 测试：`career_checker/tests/test_quiz_session.py`

- [ ] **步骤 1：写失败测试（包含必填槽位重试与非法选项重试）**

`career_checker/tests/test_quiz_session.py`：

```python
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
```

- [ ] **步骤 2：运行测试确认失败**

```bash
python3 -m pytest career_checker/tests/test_quiz_session.py -v
```

- [ ] **步骤 3：实现 quiz_session**

`career_checker/core/quiz_session.py`：

```python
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
```

- [ ] **步骤 4：串联 CLI 主流程**

将 `career_checker/check_level.py` 替换为：

```python
from __future__ import annotations

import argparse
from datetime import date
from pathlib import Path

from career_checker.core.question_loader import load_categories, load_questions
from career_checker.core.quiz_session import run_session
from career_checker.core.report_writer import append_score_history, build_category_scores, build_study_recommendations, update_todo_markdown, write_daily_report
from career_checker.core.review_manager import apply_results_to_weak_points, determine_session_mode, initialize_progress_files, load_state_bundle, save_state_bundle, select_questions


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
```

- [ ] **步骤 5：运行测试**

```bash
python3 -m pytest career_checker/tests/test_quiz_session.py -v
```

- [ ] **步骤 6：提交**

```bash
git add career_checker/check_level.py career_checker/core/quiz_session.py career_checker/tests/test_quiz_session.py
git commit -m "feat: wire interactive session and CLI workflow"
```

## 任务 7：落地 14 类配置与初始题库种子

**涉及文件：**
- 新增：`career_checker/config/categories.json`
- 新增：`career_checker/config/scoring_rules.json`
- 新增：`career_checker/config/study_recommendations.json`
- 新增：`career_checker/question_bank/*.json`
- 测试：`career_checker/tests/test_seed_content.py`

- [ ] **步骤 1：写失败测试（14 类齐全、每类至少一题）**

`career_checker/tests/test_seed_content.py`：

```python
from pathlib import Path

from career_checker.core.question_loader import load_categories, load_questions


def test_seed_content_has_fourteen_categories():
    base_dir = Path("/Users/zty/Documents/Playground/career_checker")
    categories = load_categories(base_dir / "config" / "categories.json")
    assert len(categories) == 14


def test_each_category_has_at_least_one_seed_question():
    base_dir = Path("/Users/zty/Documents/Playground/career_checker")
    categories = load_categories(base_dir / "config" / "categories.json")
    questions = load_questions(base_dir / "question_bank")
    category_ids = {item["id"] for item in categories}
    question_categories = {item.category for item in questions}
    assert question_categories == category_ids
```

- [ ] **步骤 2：运行失败测试**

```bash
python3 -m pytest career_checker/tests/test_seed_content.py -v
```

- [ ] **步骤 3：写入配置文件**

`career_checker/config/categories.json`（14 类）：

```json
[
  {"id": "php", "label": "PHP 语言基础", "template": "bug_analysis"},
  {"id": "engineering", "label": "PHP 工程实践", "template": "risk_plan"},
  {"id": "laravel_yii", "label": "Laravel/Yii 框架能力", "template": "framework_review"},
  {"id": "database", "label": "数据库与 SQL", "template": "risk_plan"},
  {"id": "redis_queue", "label": "缓存/队列/Redis", "template": "risk_plan"},
  {"id": "network_http", "label": "HTTP/网络基础", "template": "cause_steps_fix"},
  {"id": "linux_macos", "label": "Linux/macOS 命令行", "template": "command_use_risk_verify"},
  {"id": "server_ops", "label": "服务器与运行环境", "template": "cause_steps_fix"},
  {"id": "ssh_deploy", "label": "SSH/部署/远程运维", "template": "cause_steps_fix"},
  {"id": "git_collab", "label": "Git 与团队协作", "template": "command_use_risk_verify"},
  {"id": "frontend", "label": "前端基础", "template": "bug_analysis"},
  {"id": "architecture", "label": "架构与设计模式", "template": "scenario_solution_tradeoff_boundary"},
  {"id": "security", "label": "安全", "template": "risk_trigger_fix_verify"},
  {"id": "soft_skills", "label": "软技能与工程思维", "template": "scenario_solution_tradeoff_boundary"}
]
```

`career_checker/config/scoring_rules.json`：

```json
{
  "pass_score": 85,
  "review_score_floor": 60,
  "new_mode_questions_per_category": 1,
  "review_mode_strategy": "only_weak_points",
  "priority_categories": ["database", "security", "server_ops", "ssh_deploy"]
}
```

`career_checker/config/study_recommendations.json`（示例）：

```json
{
  "php:array-functions": [
    "复习 count、array_map、array_filter 的边界行为",
    "写 3 个数组处理练习",
    "阅读一篇 PHP 数组函数误用总结"
  ],
  "database:indexes": [
    "复习联合索引最左匹配",
    "用 EXPLAIN 分析两条 SQL",
    "记录一个索引失效案例"
  ],
  "ssh_deploy:publickey": [
    "演练一次 Permission denied (publickey) 排查",
    "复习 authorized_keys 与 .ssh 权限",
    "使用 ssh -v 观察认证日志"
  ]
}
```

- [ ] **步骤 4：每个类别写至少 1 道题**

在 `career_checker/question_bank/` 下创建 14 个 JSON 文件（`php.json`、`engineering.json` ... `soft_skills.json`），每个文件至少 1 题。  
最低要求：
- 覆盖单选、多选、结构化简答三种类型
- 包含 `id/category/subcategory/difficulty/question_type/prompt/reference_answer/scoring/review_rules`
- 结构化简答题包含 `answer_template` 与 `scoring.slots`

示例（`php.json`）：

```json
[
  {
    "id": "php_001",
    "category": "php",
    "subcategory": "array-functions",
    "difficulty": "junior",
    "question_type": "single_choice",
    "prompt": "下面哪个函数用于统计数组元素个数？",
    "options": ["sort", "count", "implode", "reset"],
    "reference_answer": {"correct_options": ["count"]},
    "scoring": {"total": 100, "pass_score": 85},
    "review_rules": {"retry_until_passed": true, "priority_on_fail": "medium"}
  }
]
```

- [ ] **步骤 5：运行测试**

```bash
python3 -m pytest career_checker/tests/test_seed_content.py -v
```

- [ ] **步骤 6：提交**

```bash
git add career_checker/config career_checker/question_bank career_checker/tests/test_seed_content.py
git commit -m "feat: seed category configs and initial question bank"
```

## 任务 8：开机提醒脚本、使用文档与端到端验证

**涉及文件：**
- 新增：`career_checker/scripts/install_launchd_reminder.sh`
- 新增：`career_checker/scripts/com.zty.career-checker-reminder.plist.template`
- 新增：`career_checker/README.md`

- [ ] **步骤 1：实现 launchd 安装脚本**

`career_checker/scripts/install_launchd_reminder.sh`：

```bash
#!/bin/zsh
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "$0")" && pwd)"
BASE_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"
PLIST_TEMPLATE="${SCRIPT_DIR}/com.zty.career-checker-reminder.plist.template"
PLIST_TARGET="${HOME}/Library/LaunchAgents/com.zty.career-checker-reminder.plist"

if [[ "${1:-install}" == "remove" ]]; then
  launchctl unload "${PLIST_TARGET}" 2>/dev/null || true
  rm -f "${PLIST_TARGET}"
  echo "Removed ${PLIST_TARGET}"
  exit 0
fi

sed "s#__BASE_DIR__#${BASE_DIR}#g" "${PLIST_TEMPLATE}" > "${PLIST_TARGET}"
launchctl unload "${PLIST_TARGET}" 2>/dev/null || true
launchctl load "${PLIST_TARGET}"
echo "Installed ${PLIST_TARGET}"
```

- [ ] **步骤 2：实现 plist 模板**

`career_checker/scripts/com.zty.career-checker-reminder.plist.template`：

```xml
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0">
<dict>
  <key>Label</key>
  <string>com.zty.career-checker-reminder</string>
  <key>ProgramArguments</key>
  <array>
    <string>/usr/bin/osascript</string>
    <string>-e</string>
    <string>display notification "执行 python3 __BASE_DIR__/check_level.py 开始今日检测" with title "PHP 全栈成长检测"</string>
  </array>
  <key>RunAtLoad</key>
  <true/>
</dict>
</plist>
```

- [ ] **步骤 3：补 README（中文）**

`career_checker/README.md`：

````markdown
# PHP 全栈成长检测器

## 环境准备

```bash
cd /Users/zty/Documents/Playground
python3 -m venv .venv
source .venv/bin/activate
pip install -r career_checker/requirements-dev.txt
```

## 手动执行

```bash
cd /Users/zty/Documents/Playground
python3 career_checker/check_level.py
```

## 运行测试

```bash
cd /Users/zty/Documents/Playground
python3 -m pytest career_checker/tests -v
```

## 开机提醒（仅提醒，不自动开考）

安装：

```bash
cd /Users/zty/Documents/Playground
chmod +x career_checker/scripts/install_launchd_reminder.sh
career_checker/scripts/install_launchd_reminder.sh install
```

卸载：

```bash
cd /Users/zty/Documents/Playground
career_checker/scripts/install_launchd_reminder.sh remove
```
````

- [ ] **步骤 4：完整验证**

```bash
cd /Users/zty/Documents/Playground
bash -n career_checker/scripts/install_launchd_reminder.sh
python3 -m pytest career_checker/tests -v
```

预期：脚本语法检查无输出，所有测试通过。

- [ ] **步骤 5：Smoke run（隔离目录，不污染正式进度）**

```bash
cd /Users/zty/Documents/Playground
rm -rf /private/tmp/career_checker_smoke
mkdir -p /private/tmp/career_checker_smoke
cp -R career_checker/config career_checker/question_bank /private/tmp/career_checker_smoke/
python3 career_checker/check_level.py --base-dir /private/tmp/career_checker_smoke --date 2026-05-21
```

预期输出包含：

```text
Mode: new
Questions: 14
Failed:
```

校验产物：

```bash
ls /private/tmp/career_checker_smoke/progress/daily_report_2026-05-21.md /private/tmp/career_checker_smoke/progress/score_history.csv /private/tmp/career_checker_smoke/progress/todo.md
```

- [ ] **步骤 6：提交**

```bash
git add career_checker/scripts career_checker/README.md
git commit -m "docs: add launchd reminder and chinese usage guide"
```

## 自检清单

1. **覆盖性检查**
   14 类能力、错题优先、结构化判分、日报与趋势、开机提醒均有对应任务。
2. **占位词检查**
   无 `TODO`、`TBD`、`implement later`。
3. **一致性检查**
   `Question` / `ScoreResult` / `QuestionResult` / `WeakPointRecord` 在各任务命名一致。

## 执行交接

计划已完成并保存到 `docs/superpowers/plans/2026-05-21-php-fullstack-level-checker.md`。执行有两个选项：

1. **子代理驱动（推荐）**
   我按任务逐个派发子代理实现，每个任务完成后做复核。
2. **当前会话内联执行**
   我在当前会话按此计划直接实现，分阶段汇报与验收。

你选哪一种？
