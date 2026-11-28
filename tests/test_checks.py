"""Tests for repository hygiene checks."""

from pathlib import Path

from repocheck import check_repo
from repocheck.checks import score


def _build_repo(tmp_path: Path) -> Path:
    repo = tmp_path / "demo"
    (repo / ".github" / "workflows").mkdir(parents=True)
    (repo / "tests").mkdir()
    (repo / "src").mkdir()
    (repo / "README.md").write_text("# Demo\n" + "x" * 300, encoding="utf-8")
    (repo / "LICENSE").write_text("MIT", encoding="utf-8")
    (repo / ".github" / "workflows" / "ci.yml").write_text("name: CI\n", encoding="utf-8")
    (repo / "tests" / "test_demo.py").write_text("def test_ok(): pass\n", encoding="utf-8")
    (repo / "pyproject.toml").write_text("[project]\n", encoding="utf-8")
    (repo / ".gitignore").write_text("__pycache__/\n", encoding="utf-8")
    (repo / "CONTRIBUTING.md").write_text("Contribute here.", encoding="utf-8")
    return repo


def test_complete_repo_passes_every_check(tmp_path: Path) -> None:
    checks = check_repo(_build_repo(tmp_path))
    assert score(checks) == 8
    assert all(check.ok for check in checks)


def test_empty_repo_fails_every_check(tmp_path: Path) -> None:
    repo = tmp_path / "empty"
    repo.mkdir()
    checks = check_repo(repo)
    assert score(checks) == 0
    assert not any(check.ok for check in checks)


def test_short_readme_fails(tmp_path: Path) -> None:
    repo = _build_repo(tmp_path)
    (repo / "README.md").write_text("# Demo\n", encoding="utf-8")
    readme = next(c for c in check_repo(repo) if c.name == "readme")
    assert readme.ok is False


def test_test_files_are_counted_recursively(tmp_path: Path) -> None:
    repo = _build_repo(tmp_path)
    (repo / "tests" / "sub").mkdir()
    (repo / "tests" / "sub" / "test_more.py").write_text("def test(): pass\n", encoding="utf-8")
    tests = next(c for c in check_repo(repo) if c.name == "tests")
    assert "2 test file(s)" in tests.detail
