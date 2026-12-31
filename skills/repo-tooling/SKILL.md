---
name: repo-tooling
description: How YoyoBesser repos write scripts and dev tooling - Python uv scripts only (no bash), PEP 723 headers, pytest with 100% coverage, ruff, version pins and Dependabot. Use when writing or changing any script, hook, automation or CI step, adding a dev tool or dependency, pinning a tool or action version, or editing .github/dependabot.yml.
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
- Tests live next to the project (`tools/tests/`). CI runs them through the shared `pythonProjects` check: list the project in `python` in `dagger.toml` (see repo-ci).
- Never weaken or delete a test to make a change pass.

## Lint and format

- `ruff check` and `ruff format --check` clean. The shared `pythonProjects` check runs them with the ruff version pinned in the conventions module, so projects don't list ruff. Locally: `uvx ruff@<that version> check .`.
- Dev deps (`pytest`, `pytest-cov`) in the `dev` dependency group, locked in `uv.lock`.

## Version pins

- Pin every tool, image and action to an exact version, in one place per repo (lockfiles, `pyproject.toml`, workflow `uses:`, Dagger module constants). Never pin the same tool twice.
- Pins Dependabot can't update (Dagger CLI `version:` in workflows, image and tool constants in Dagger modules, Dagger module `@vX.Y.Z` refs, the conventions plugin `ref` in `.claude/settings.json`) carry where to check and when:

  ```ts
  const UV_IMAGE = "ghcr.io/astral-sh/uv:0.14.0-python3.13-trixie" // latest: https://github.com/astral-sh/uv/releases (checked 2026-12-31)
  ```

- When you bump or re-check one of those, update the date.
- Local CLI versions (Dagger, uv) match the versions CI pins.

## Dependabot

Every repo has `.github/dependabot.yml`, and the shared `layout` check requires it.

- One entry per ecosystem the repo has: `github-actions` always, plus `npm`, `uv`, `bundler`, `docker`, `terraform`, `gitsubmodule` as found. `directories:` lists every folder with a manifest.
- `schedule: interval: weekly`, and one group per ecosystem (`groups: all: patterns: ["*"]`), so each week brings one PR per ecosystem, not one per package.
- Leave Dagger module folders out of `npm`. `dagger generate` manages their `@dagger.io/*` packages.
- Dependabot PRs go through `dagger check` like any other. Never merge one that fails.
- Turn on alerts and security updates too: `gh api -X PUT repos/<owner>/<repo>/vulnerability-alerts` and `gh api -X PUT repos/<owner>/<repo>/automated-security-fixes`.

```yaml
version: 2
updates:
  - package-ecosystem: github-actions
    directory: /
    schedule:
      interval: weekly
    groups:
      all:
        patterns: ["*"]
```
