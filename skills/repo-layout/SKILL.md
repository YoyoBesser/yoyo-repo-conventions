---
name: repo-layout
description: Files and folders every YoyoBesser repo has (README, AGENTS.md, CLAUDE.md, docs/, tools/, .dagger/) and how nested AGENTS.md files work. Use when creating a repo, adding a top-level folder or project, or writing or restructuring an AGENTS.md.
---

# repo-layout

## Root

```
README.md        what it is, how to run it
AGENTS.md        rules for agents and humans; table of folders
CLAUDE.md        exactly one line: @AGENTS.md
docs/            reference docs + changelog (see repo-docs)
tools/           Python uv project for repo scripts (see repo-tooling)
dagger.toml      Dagger workspace: conventions module + repo ci module (see repo-ci)
dagger.lock
.dagger/         the repo's own Dagger module, if any
.github/         ci.yml that only calls Dagger, dependabot.yml
.gitignore
```

Add only what the repo needs. A docs-only repo has no `tools/` or `.dagger/`, but still `dagger.toml` with the conventions module. The shared `layout` check enforces the required files.

## AGENTS.md

- Root `AGENTS.md` opens with one line on what the repo is, then the conventions link (see this repo's `AGENTS.md#adopt-in-a-repo`), then repo-specific rules.
- A folder with its own rules (a project, `tools/`, `.dagger/`, `.github/workflows/`) gets its own `AGENTS.md` + `CLAUDE.md` (`@AGENTS.md`). First line links back up: `Repo-wide rules: [../AGENTS.md](../AGENTS.md)`.
- Root `AGENTS.md` has a table of those folders:

  ```markdown
  | Folder | What | Details |
  |---|---|---|
  | `tools/` | Repo checks, Python uv project | [AGENTS.md](tools/AGENTS.md) |
  ```

- Never put rules in `CLAUDE.md`. Other agents read only `AGENTS.md`.
- Bullets, terse. Commands in code blocks. Depth goes to `docs/`, linked.

## Multi-project repos

- One folder per project, each with `README.md`, `AGENTS.md`, `CLAUDE.md`.
- Its docs go in `docs/<project>/`, where `<project>` is the folder name. Repo-wide CI docs go in `docs/ci/`.
- New project: folder, row in the root `AGENTS.md` table and `README.md`, a Dagger check.

## Files

- Binaries (`.stl .3mf .png .jpg .jpeg .gif .webp .pdf`, archives) go through Git LFS. Declare them in `.gitattributes`.
- Generated files are not edited by hand. Change the source and regenerate.
- No `.env`, keys or local state committed. Add them to `.gitignore`.
- `docs/plans/` holds implementation plans, written only when asked for. Code never links to plans.
