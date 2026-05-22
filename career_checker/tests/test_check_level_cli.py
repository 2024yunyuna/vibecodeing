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
