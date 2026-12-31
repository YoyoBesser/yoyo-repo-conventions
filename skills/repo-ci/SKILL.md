---
name: repo-ci
description: How CI works in YoyoBesser repos - Dagger 1.0 checks as the one gate (dagger check locally and in CI), built on the shared conventions Dagger module plus a repo's own ci module, thin GitHub Actions that only call Dagger, gating and workflow security rules. Use when setting up CI in a repo, adding or changing a check, a GitHub Actions workflow or a Pages deploy, or before pushing.
---

# repo-ci

## Dagger is the gate

- `dagger check` at the repo root passes before every commit and push. CI runs the exact same command. `dagger check -l` lists checks.
- Every repo's workspace (`dagger.toml`) has two layers:
  - **`conventions`**: the shared module from yoyo-repo-conventions. Layout, doc links, Git LFS, Python projects, actionlint. Configured by settings, never copied. Detail: yoyo-repo-conventions `docs/dagger-module.md`.
  - **`ci`**: the repo's own TypeScript module in `.dagger/modules/ci/`, only for what is specific to the repo (app tests, builds, deploy artifacts). Repos with nothing specific have no `ci` module.
- A check that every repo could use goes into the shared module, not into a repo's `ci`.

## Start from the boilerplate

Order matters. Run from the repo root with Docker running (`open -a Docker`):

1. `dagger init`
2. `dagger module install github.com/YoyoBesser/yoyo-repo-conventions/dagger@v0.2.0` (latest tag: the conventions repo's releases)
3. Add `[modules.conventions.settings]` to `dagger.toml` (`python = ["tools"]`, excludes with reasons in `AGENTS.md`).
4. Repo-specific checks only:
   ```sh
   dagger module install dagger.io/sdk/typescript
   dagger module init typescript --name ci -y
   ```
   Replace `.dagger/modules/ci/src/index.ts` with yoyo-repo-conventions `templates/ci/index.ts`, then `dagger generate -y`.
5. Copy yoyo-repo-conventions `.github/workflows/ci.yml` as is. Add deploy jobs below it if the repo deploys.
6. Add `.github/dependabot.yml` (see repo-tooling).
7. `dagger check` passes. Commit `dagger.toml`, `dagger.lock`, `.dagger/` with its generated files.

## Writing checks in the ci module

- One `@func() @check()` per area. Fail = throw, or a failing `withExec` before `.sync()`.
- Read the repo in the constructor: `ws.directory("/", { exclude: [...], gitignore: true })`. A module can't keep a `Workspace` as a field.
- Need git? `ws.git().directory()` (a `.git` for HEAD) or `ws.git().head()`. Never `ws.directory("/.git")`: it breaks in worktrees.
- Checks run real tools in pinned images (uv image for Python, Playwright image for browser tests). Mount caches (`/root/.cache/uv`, `/root/.npm`) with `cacheVolume`.
- Builds that produce output (a Pages site) are a `@func()` returning `Directory`, run as `dagger call ci <func> -o <dir>`.
- After editing a module: `dagger generate -y`, commit the generated files and `dagger.lock`. Stale files fail `dagger check`.

## GitHub Actions are thin

- Workflows only check out and call Dagger. No `run:` steps with logic, no inline scripts, no tool installs.
- `ci.yml` is the shared one: `push` to `main`, `pull_request`, `workflow_dispatch`; `permissions: contents: read`; one `dagger-check` job running `dagger/dagger-for-github` with `check: "**"` and `version` equal to the local Dagger CLI.
- Deploys (Pages, images) are separate jobs with `needs: dagger-check` and `if:` push to `main` only. They get their output from `dagger call`, not from build steps.
- A job adds only the permissions it needs (`pages: write`, `id-token: write`, `packages: write`).
- Untrusted values (`head_ref`, PR titles, commit messages, inputs) go through `env:`, never inline `${{ }}` in a command.
- Secrets: GitHub OIDC to the cloud provider, no long-lived keys in repo secrets where OIDC works.

## Gating

- Every check gates. No `continue-on-error`, no "allowed to fail" checks, no skipping on CI.
- A flaky check is a bug: fix it, don't retry it.
- New tool or script: add tests, then make sure a check runs them (list the uv project in `python`, or add a `ci` check) in the same change.

## Before pushing

- `dagger check` passes locally.
- Changelog entry added (see repo-docs).
