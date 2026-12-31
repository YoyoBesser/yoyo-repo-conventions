# AGENTS.md

Single source of truth for how YoyoBesser repos look and work. Other repos link here instead of repeating these rules.

## Contents

- [Core rules](#core-rules)
- [Skills](#skills)
- [Adopt in a repo](#adopt-in-a-repo)
- [Editing this repo](#editing-this-repo)

## Core rules

Apply to every repo. Detail lives in the skills.

- Root has `README.md`, `AGENTS.md`, `CLAUDE.md` (only `@AGENTS.md`), `docs/`. Nested folders with their own rules get the same `AGENTS.md` + `CLAUDE.md` pair. ([repo-layout](skills/repo-layout/SKILL.md))
- Scripts are Python uv scripts with pytest at 100% coverage. No bash scripts. ([repo-tooling](skills/repo-tooling/SKILL.md))
- CI is Dagger: `dagger check` at the repo root is the gate, locally and in GitHub Actions. Every repo installs the shared [`conventions` module](docs/dagger-module.md) and adds its own `ci` module for the rest. Workflow YAML only calls Dagger. ([repo-ci](skills/repo-ci/SKILL.md))
- Dependabot keeps dependencies and actions current: weekly, one grouped PR per ecosystem. ([repo-tooling](skills/repo-tooling/SKILL.md#dependabot))
- Code comments are 1 line max. The why goes in `docs/<file>.md#<heading>` and the comment links it. ([repo-docs](skills/repo-docs/SKILL.md))
- Every change that affects behaviour, tooling, CI or infra adds a changelog entry in the same commit. ([repo-docs](skills/repo-docs/SKILL.md#changelog))
- After opening or pushing to a PR, wait for the review agent (currently Baz) to finish, then fix or answer every comment. Repeat until clean. Never merge: the owner does. ([repo-prs](skills/repo-prs/SKILL.md))
- Treat every repo as possibly public: no secrets, tokens, account ids or private info, history included. Check the diff before every commit.
- Repo-local `AGENTS.md` rules win over these on conflict. Write the exception down there, with the reason.

## Skills

| Skill | Use when |
|---|---|
| [repo-layout](skills/repo-layout/SKILL.md) | Creating a repo, adding a top-level folder or project, writing `AGENTS.md` |
| [repo-tooling](skills/repo-tooling/SKILL.md) | Writing a script, adding a dev tool, pinning a version, Dependabot |
| [repo-ci](skills/repo-ci/SKILL.md) | Setting up CI from the boilerplate, changing checks, GitHub Actions, Pages deploys |
| [repo-docs](skills/repo-docs/SKILL.md) | Writing code comments, docs, changelog entries |
| [repo-prs](skills/repo-prs/SKILL.md) | Opening a PR, pushing to one, deciding if it is ready |

## Adopt in a repo

1. Add to the repo's root `AGENTS.md`, above its own rules:

   ```markdown
   Follows [yoyo-repo-conventions](https://github.com/YoyoBesser/yoyo-repo-conventions)
   (skills `repo-layout`, `repo-tooling`, `repo-ci`, `repo-docs`, `repo-prs`). Rules below are
   specific to this repo and win on conflict.
   ```

2. Add the plugin to the repo's `.claude/settings.json`, so Claude Code offers the skills to anyone working in it:

   ```json
   {
     "extraKnownMarketplaces": {
       "yoyo-repo-conventions": {
         "source": { "source": "github", "repo": "YoyoBesser/yoyo-repo-conventions", "ref": "v0.2.0" }
       }
     },
     "enabledPlugins": { "yoyo-repo-conventions@yoyo-repo-conventions": true }
   }
   ```

   `ref` pins a release tag, so a push to this repo's `main` never reaches other repos' agents unreviewed. Bump it with the Dagger module tag ([releases](docs/dagger-module.md#releases)).

   Manual install: `claude plugin marketplace add YoyoBesser/yoyo-repo-conventions`, then `claude plugin install yoyo-repo-conventions@yoyo-repo-conventions`.

3. Set up CI from the boilerplate: [repo-ci](skills/repo-ci/SKILL.md#start-from-the-boilerplate). Add `.github/dependabot.yml`.
4. Delete rules from the repo's own docs that now live here. Keep only what is specific to that repo.

## Editing this repo

- One skill per area. Each `SKILL.md` stays short: rules as bullets, no essays. Add a new skill only for an area none of the existing ones covers, and list it in [Skills](#skills) and `README.md`.
- Skill `description` says when to use it. Agents pick skills by that line.
- A new rule comes from a real repo. Name it in the changelog entry.
- Bump `version` in `.claude-plugin/plugin.json` on every change, so installed copies update. After merge, tag the same version: repos pin the Dagger module by tag ([releases](docs/dagger-module.md#releases)).
- Gate: `dagger check` at the root. The module checks this repo too.
- Changelog entry per change: [docs/changelog/](docs/changelog/README.md).
