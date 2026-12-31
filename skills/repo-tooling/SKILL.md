---
name: repo-tooling
description: How YoyoBesser repos write scripts and dev tooling - Python uv scripts only (no bash), PEP 723 headers, pytest with 100% coverage, ruff, and version pins. Use when writing or changing any script, hook, automation or CI step, adding a dev tool, or pinning a tool or action version.
---

# repo-tooling

## Scripts are Python + uv

- Every script (tooling, automation, hooks, CI steps) is Python run with uv. No bash scripts. Bash only for a trivial one-line command, or where Python can't work. Write down why in a 1-line comment.
- Where Python can't work: bootstrap that runs before uv is installed (machine setup), files sourced into a shell, shell hooks. List them in the repo's `AGENTS.md`.
- Files vendored from upstream (theme starters, generated config) stay as upstream ships them. Say so in `AGENTS.md`.
- Standalone script: PEP 723 header + uv shebang.

  ```python
  #!/usr/bin/env -S uv run --script
  # /// script
  # requires-python = ">=3.13"
  # dependencies = ["httpx"]
  # ///
  ```

- Several scripts, or scripts that share code: one uv project in `tools/` (or `.github/` when only CI uses them) with `pyproject.toml`, `uv.lock`, `.python-version`. Run with `uv run --locked`.
- Scripts take paths and options as arguments (`argparse`). No hard-coded repo paths, no reading from the current directory implicitly.
- Logic in functions with a `main(argv)` entry, so tests call it directly.

## Tests

- Every script has pytest tests. Untested script is not done.
- 100% line + branch coverage, enforced in config, not on the command line:

  ```toml
  [tool.pytest.ini_options]
  addopts = "--cov --cov-branch --cov-report=term-missing --cov-fail-under=100"
  ```

- No `# pragma: no cover`, no coverage excludes, no skipped tests. Hard to test means restructure.
- Tests live next to the project (`tools/tests/`), run in CI through Dagger (see repo-ci).
- Never weaken or delete a test to make a change pass.

## Lint and format

- `ruff check` and `ruff format --check` clean. Both run in CI.
- Dev deps (`pytest`, `pytest-cov`, `ruff`) in the `dev` dependency group, locked in `uv.lock`.

## Version pins

- Pin every tool, image and action to an exact version, in one place per repo (Dagger module constants, `pyproject.toml`, `uv.lock`). Never pin the same tool twice.
- Each pin carries where to check for updates and when it was checked:

  ```ts
  const UV_IMAGE = "ghcr.io/astral-sh/uv:0.14.0-python3.13-trixie" // latest: https://github.com/astral-sh/uv/releases (checked 2026-12-31)
  ```

- When you bump or re-check a pin, update the date.
- Local CLI versions (Dagger, uv) match the versions CI pins.
