"""Pure repository hygiene checks."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

_MANIFESTS = ("pyproject.toml", "package.json", "go.mod", "Cargo.toml", "pom.xml")
_SOURCE_DIRS = ("src", "lib", "app", "internal", "pkg")


@dataclass(frozen=True)
class Check:
    """One hygiene check result."""

    name: str
    ok: bool
    detail: str

    def __str__(self) -> str:
        mark = "PASS" if self.ok else "FAIL"
        return f"{mark}  {self.name:<18} {self.detail}"


def check_repo(path: Path) -> list[Check]:
    """Audit a local repository for the basics of a credible public project."""
    results: list[Check] = []

    def add(name: str, ok: bool, detail: str) -> None:
        results.append(Check(name, ok, detail))

    readme = next((p for p in path.glob("README*") if p.is_file()), None)
    add(
        "readme",
        readme is not None and readme.stat().st_size >= 200,
        f"{readme.name} ({readme.stat().st_size} bytes)" if readme else "missing",
    )

    license_file = next((p for p in path.glob("LICENSE*") if p.is_file()), None)
    add("license", license_file is not None, license_file.name if license_file else "missing")

    workflow = path / ".github" / "workflows"
    workflows = (
        list(workflow.glob("*.yml")) + list(workflow.glob("*.yaml")) if workflow.is_dir() else []
    )
    add("ci", bool(workflows), f"{len(workflows)} workflow(s)" if workflows else "no workflow")

    tests = [p for p in (path / "tests", path / "test") if p.is_dir()]
    test_files = sum(
        len(list(p.rglob("test_*.py"))) + len(list(p.rglob("*_test.py"))) for p in tests
    )
    add("tests", test_files > 0, f"{test_files} test file(s)" if test_files else "no tests found")

    manifest = next((name for name in _MANIFESTS if (path / name).is_file()), None)
    add("manifest", manifest is not None, manifest or "no package manifest")

    gitignore = path / ".gitignore"
    add("gitignore", gitignore.is_file(), "present" if gitignore.is_file() else "missing")

    contributing = next((p for p in path.glob("CONTRIBUTING*") if p.is_file()), None)
    add(
        "contributing",
        contributing is not None,
        contributing.name if contributing else "missing (recommended)",
    )

    source_dirs = [name for name in _SOURCE_DIRS if (path / name).is_dir()]
    add("source layout", bool(source_dirs), ", ".join(source_dirs) or "no source directory")
    return results


def score(results: list[Check]) -> int:
    """Return the number of passing checks."""
    return sum(1 for check in results if check.ok)
