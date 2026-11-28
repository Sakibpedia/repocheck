"""Tests for the repocheck CLI."""

import json
from pathlib import Path

from repocheck import cli
from repocheck.checks import check_repo


def test_text_output(tmp_path: Path, capsys) -> None:
    repo = tmp_path / "demo"
    repo.mkdir()
    assert cli.main([str(repo)]) == 0
    out = capsys.readouterr().out
    assert "FAIL" in out and "readme" in out


def test_json_output(tmp_path: Path, capsys) -> None:
    repo = tmp_path / "demo"
    repo.mkdir()
    assert cli.main([str(repo), "--json"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data[0]["score"] == 0
    assert len(data[0]["checks"]) == 8


def test_strict_exits_one_on_failure(tmp_path: Path, capsys) -> None:
    repo = tmp_path / "demo"
    repo.mkdir()
    assert cli.main([str(repo), "--strict"]) == 1
    capsys.readouterr()


def test_strict_exits_zero_when_clean(tmp_path: Path, capsys) -> None:
    repo = tmp_path / "demo"
    (repo / ".github" / "workflows").mkdir(parents=True)
    (repo / "tests").mkdir()
    (repo / "src").mkdir()
    (repo / "README.md").write_text("# Demo\n" + "x" * 300, encoding="utf-8")
    (repo / "LICENSE").write_text("MIT", encoding="utf-8")
    (repo / ".github" / "workflows" / "ci.yml").write_text("name: CI\n", encoding="utf-8")
    (repo / "tests" / "test_demo.py").write_text("def test_ok(): pass\n", encoding="utf-8")
    (repo / "pyproject.toml").write_text("[project]\n", encoding="utf-8")
    (repo / ".gitignore").write_text("x\n", encoding="utf-8")
    (repo / "CONTRIBUTING.md").write_text("x", encoding="utf-8")
    assert len(check_repo(repo)) == 8
    assert cli.main([str(repo), "--strict"]) == 0
    capsys.readouterr()


def test_missing_path_exits_two(capsys) -> None:
    assert cli.main(["does-not-exist"]) == 2
    assert "not a directory" in capsys.readouterr().out
