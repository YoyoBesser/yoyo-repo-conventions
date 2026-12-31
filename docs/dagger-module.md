# Dagger module: conventions

Shared `dagger check` checks that every repo installs. Code: `dagger/src/index.ts`, scripts in `dagger/checks/`. How a repo's CI is built on it: [repo-ci skill](../skills/repo-ci/SKILL.md).

## Contents

- [Checks](#checks)
- [Settings](#settings)
- [Git LFS](#git-lfs)
- [Install in a repo](#install-in-a-repo)
- [Releases](#releases)
- [Working on the module](#working-on-the-module)

## Checks

| Check | Fails when |
|---|---|
| `layout` | `README.md`, `AGENTS.md`, `CLAUDE.md`, `.github/dependabot.yml` or `docs/changelog/README.md` is missing; a `CLAUDE.md` is not exactly `@AGENTS.md`; an `AGENTS.md` or `CLAUDE.md` has no partner beside it |
| `docLinks` | A relative markdown link, or a `docs/<path>.md#<heading>` pointer in any other file, names a missing file or heading. Code blocks, inline code, URLs and site paths (`/about/`) are skipped |
| `gitLfs` | A file `.gitattributes` marks `filter=lfs` is committed raw, or a binary type (`BINARY_SUFFIXES` in `check_lfs.py`) is not marked LFS |
| `pythonProjects` | For each project in `python`: `pyproject.toml` lacks `--cov-fail-under=100`, `uv sync --locked` fails, ruff check or format fails, or pytest fails |
| `actionlint` | actionlint finds a problem in `.github/workflows/` (skipped when there are no workflows) |

The repo is read with `.gitignore` applied, without `node_modules`, `.venv` and caches.

## Settings

Set in the repo's `dagger.toml`. All default to empty.

```toml
[modules.conventions.settings]
python = ["tools"]                  # uv projects to lint and test
layoutExclude = ["dotfiles/**"]     # CLAUDE.md / AGENTS.md files that are not repo instructions
docLinksExclude = ["vendor/**"]     # on top of **/tests/**, **/test/**, docs/changelog/**
lfsExclude = ["jekyll/assets/**"]   # binaries kept out of LFS on purpose
```

Every exclude needs a reason in the repo's `AGENTS.md`.

## Git LFS

`gitLfs` mounts `ws.git().directory()` at `/src/.git`. That is a self-contained `.git` for HEAD, with history and an index that matches HEAD, so it works in git worktrees and remote workspaces. Dagger's own repo reads git the same way (`ws.Git().Head()` in its release module).

- It checks HEAD, not the staging area: a new binary is checked once committed. CI checks the pushed commit either way.
- `ws.directory("/.git")` is not an option. In a worktree `.git` is a `gitdir:` file, and the read fails with `the parent directory sync reads no files`.
- Attributes come from the committed `.gitattributes` (`git check-attr --cached`), so the check needs git but not git-lfs.

## Install in a repo

```sh
dagger init                         # once, in a git repo
dagger module install github.com/YoyoBesser/yoyo-repo-conventions/dagger@v0.2.0
dagger check -l                     # lists Conventions.* checks
```

Then add settings, the repo's own `ci` module and the workflow: [repo-ci skill](../skills/repo-ci/SKILL.md#start-from-the-boilerplate).

## Releases

Repos pin the module by tag. A tag is `vX.Y.Z` and equals `version` in `.claude-plugin/plugin.json`, so skills and checks release together.

- Release: merge to `main`, then `git tag vX.Y.Z && git push origin vX.Y.Z`.
- Upgrade a repo: change `@vX.Y.Z` in its `dagger.toml` and `ref` in its `.claude/settings.json` together, then `dagger check`. Dependabot sees neither.
- Never point a repo at a branch: tags are reviewed releases.

## Working on the module

- The module checks this repo too (`dagger.toml` installs `./dagger`). Gate: `dagger check` at the root.
- Scripts are a uv project in `dagger/checks/`: `uv run --locked pytest` there, 100% coverage. Ruff runs from the module (`uvx ruff@<RUFF>`), not from the project.
- A generic check belongs here, a repo-specific one in the repo's `ci` module.
- After editing `dagger/src/`: `dagger generate -y`, commit generated files and `dagger.lock`.
