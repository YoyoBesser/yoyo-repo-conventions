---
name: repo-docs
description: How YoyoBesser repos write code comments and docs - thin 1-line comments that link to docs/<file>.md#heading, docs/ as stable link targets, Contents sections, and the per-change changelog. Use when writing or editing code comments, anything in docs/, a README, or a changelog entry.
---

# repo-docs

## Comments are thin pointers

Applies to all code and config: Python, TypeScript, Go, YAML, Dockerfile, HCL.

- 1 line max. No comment blocks, no essays, no docstrings longer than one line.
- Say what, or flag a gotcha. The why goes in a doc, and the comment links it:

  ```yaml
  # Untrusted input via env, never inline: docs/ci.md#script-injection
  ```

- Link format: repo-relative path + heading anchor. The anchor must exist. Adding a link means adding the doc section in the same change. The shared `docLinks` check enforces this.
- No comment that restates the code. Nothing non-obvious, no comment.
- Don't repeat docs in code, or code in docs. Link both ways: the doc section names the file it explains.

## docs/ are link targets

- `docs/README.md` indexes every doc: a table of file and what it covers.
- File names lowercase kebab-case: `ci.md`, `local-testing.md`. Multi-project repos: `docs/<project>/<topic>.md`.
- One `##`/`###` heading per linkable topic. Anchor is GitHub's slug: lowercase, spaces to `-`, punctuation dropped (`## Script injection` is `#script-injection`).
- Headings are an API. Before renaming or deleting one, find inbound links (`grep -rn 'ci.md#script-injection' .`) and fix them in the same change.
- Each section opens with the decision or rule in 1-2 sentences, then the reasoning, then alternatives considered if any.
- Every doc with 3 or more `##` headings has a `## Contents` list before its first section, `###` nested under their parent. Update it with the headings.
- Real-world facts (sizes, limits, prices) cite their source.
- Docs change in the same commit as the code they describe.

## Style

- Short sentences, one idea each, active voice. Bullets over paragraphs.
- No filler, no marketing. Exact commands, paths, versions, errors.

## Changelog

Every change to behaviour, tooling, CI, infra or delivery adds one file in `docs/changelog/`, in the same commit. Hand-made changes (console clicks, manual secrets) count too.

- Name: `YYYY-MM-DD-<slug>.md`, so files sort by date. One file per change, so parallel branches don't conflict.
- `docs/changelog/README.md` holds the format. Entry:

  ```markdown
  # <What changed, one line>

  - **What:** the change, in a line or two.
  - **Why:** one line.
  - **Where:** files, stacks or console pages touched.
  - **Action needed:** what someone must do after pulling (`none`, `run: <cmd>`, `migrate: <scope>`).
  - **Manual:** anything done by hand outside code (or `none`).
  ```

- Never edit past entries, except to fix a link.
