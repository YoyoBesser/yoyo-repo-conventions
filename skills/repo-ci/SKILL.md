---
name: repo-ci
description: How CI works in YoyoBesser repos - Dagger 1.0 checks as the one gate (dagger check locally and in CI), thin GitHub Actions that only call Dagger, gating and workflow security rules. Use when adding or changing CI, a check, a GitHub Actions workflow, a Pages deploy, or before pushing.
---

# repo-ci

## Dagger is the gate

- All CI logic lives in a Dagger module: `dagger.toml` (workspace) at the root, module in `.dagger/modules/ci/`, TypeScript SDK.
- One `@func() @check()` per area (a project, `tools/` tests, lint, repo policy checks). Fail = throw, or a failing `withExec` before `.sync()`.
- Gate: `dagger check` at the repo root passes before every commit and push. CI runs the exact same command. `dagger check -l` lists checks.
- Checks run real tools in pinned images (uv image for Python, Playwright image for browser tests). Mount caches (`/root/.cache/uv`, `/root/.npm`) with `cacheVolume`.
- Checks that need committed state (LFS, generated files) read the git index: `ws.directory("/.git")`, not the working tree.
- After editing the module: `dagger generate -y`, commit the generated files and `dagger.lock`. Stale files fail `dagger check`.
- Builds that produce output (a Pages site) are a `@func()` returning `Directory`, run as `dagger call ci <func> -o <dir>`.
- Needs a running Docker engine. Locally: `open -a Docker`.

## GitHub Actions are thin

- Workflows only check out and call Dagger. No `run:` steps with logic, no inline scripts, no tool installs.

  ```yaml
  permissions:
    contents: read
  concurrency:
    group: ci-${{ github.ref }}
    cancel-in-progress: true
  jobs:
    dagger-check:
      runs-on: ubuntu-latest
      timeout-minutes: 30
      steps:
        - uses: actions/checkout@v7
        - uses: dagger/dagger-for-github@v8.4.1
          with:
            version: "v1.0.1" # = local Dagger CLI
            check: "**"
  ```

- Triggers: `push` to `main`, `pull_request`, `workflow_dispatch`.
- Deploys (Pages, images) are separate jobs with `needs:` the check job, `if:` push to `main` only.
- Default `permissions: contents: read`. A job adds only what it needs (`pages: write`, `id-token: write`, `packages: write`).
- Actions pinned by exact tag, each with a `# latest: <release URL> (checked YYYY-MM-DD)` comment (see repo-tooling).
- Untrusted values (`head_ref`, PR titles, commit messages, inputs) go through `env:`, never inline `${{ }}` in a command.
- Secrets: GitHub OIDC to the cloud provider, no long-lived keys in repo secrets where OIDC works.

## Gating

- Every check gates. No `continue-on-error`, no "allowed to fail" checks, no skipping on CI.
- A flaky check is a bug: fix it, don't retry it.
- New tool or script: add tests, then a Dagger check so CI runs them in the same change.

## Before pushing

- `dagger check` passes locally.
- `actionlint` clean when workflows changed.
- Changelog entry added (see repo-docs).
