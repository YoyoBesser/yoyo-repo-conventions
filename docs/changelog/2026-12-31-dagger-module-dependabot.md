# Shared Dagger module and Dependabot convention

- **What:** `dagger/` is a Dagger module (`conventions`) with checks every repo installs: layout, doc links, Git LFS, Python projects, actionlint. `templates/ci/index.ts` starts a repo's own module. `repo-ci` describes the boilerplate; `repo-tooling` adds Dependabot. This repo checks itself and has CI and Dependabot. Plugin 0.2.0.
- **Why:** each repo builds its CI on one shared base, and dependencies stay current.
- **Where:** `dagger/`, `dagger.toml`, `templates/`, `.github/`, `docs/dagger-module.md`, `skills/`.
- **Action needed:** `run: claude plugin update yoyo-repo-conventions@yoyo-repo-conventions`
- **Manual:** repo made public on 2026-12-31 so other repos can install the module without a token.
