from pathlib import Path

from career_checker.core.question_loader import load_categories, load_questions


def test_seed_content_has_fourteen_categories():
    base_dir = Path("/Users/zty/lnmp/local-git/php-high/career_checker")
    categories = load_categories(base_dir / "config" / "categories.json")
    assert len(categories) == 14


def test_each_category_has_at_least_one_seed_question():
    base_dir = Path("/Users/zty/lnmp/local-git/php-high/career_checker")
    categories = load_categories(base_dir / "config" / "categories.json")
    questions = load_questions(base_dir / "question_bank")
    category_ids = {item["id"] for item in categories}
    question_categories = {item.category for item in questions}
    assert question_categories == category_ids
