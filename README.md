# yoyo-repo-conventions

Shared conventions for YoyoBesser repos, written for coding agents and humans. Other repos link here, so every agent follows the same rules.

- [AGENTS.md](AGENTS.md): core rules and how to adopt them in a repo.
- Skills, also installable as a Claude Code plugin:
  - [repo-layout](skills/repo-layout/SKILL.md): files and folders every repo has.
  - [repo-tooling](skills/repo-tooling/SKILL.md): Python uv scripts, tests, version pins.
  - [repo-ci](skills/repo-ci/SKILL.md): Dagger checks and thin GitHub Actions.
  - [repo-docs](skills/repo-docs/SKILL.md): thin comments, `docs/` as link targets, changelog.
  - [repo-prs](skills/repo-prs/SKILL.md): wait for the review agent (Baz), fix every comment, never merge.
- [Dagger module `conventions`](docs/dagger-module.md): the shared checks every repo's `dagger check` runs.
- [templates/](templates/): starter files for a repo's own Dagger `ci` module.

Install the skills in Claude Code:

```
/plugin install yoyo-repo-conventions --marketplace YoyoBesser/yoyo-repo-conventions
```
