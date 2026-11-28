# repocheck

[![CI](https://github.com/Sakibpedia/repocheck/actions/workflows/ci.yml/badge.svg)](https://github.com/Sakibpedia/repocheck/actions/workflows/ci.yml)
![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?logo=python&logoColor=white)
![License](https://img.shields.io/badge/license-MIT-green)

**Audit local repositories for the basics of a credible public project.**

Useful before publishing a new tool: it catches the boring things reviewers and abuse filters notice — missing license, empty README, no CI, no tests.

## Install

```bash
pip install git+https://github.com/Sakibpedia/repocheck.git
```

## Usage

```bash
repocheck .
repocheck ../nullguard ../prwatch --json
repocheck . --strict   # exit 1 if any check fails
```

Eight checks: README (non-trivial), LICENSE, CI workflow, test files, package manifest, `.gitignore`, `CONTRIBUTING`, and a recognizable source layout.

`--strict` makes it usable as a pre-publish or CI gate.

## Development

```bash
pip install -e ".[dev]"
python -m pytest
python -m ruff check src tests
```

MIT licensed. Built by [S M Nazmuz Sakib](https://github.com/Sakibpedia).
