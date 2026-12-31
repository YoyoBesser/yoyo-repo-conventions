---
name: repo-prs
description: How agents open and finish pull requests in YoyoBesser repos - test locally first, open the PR, wait for CI (dagger-check) to go green, fix failures, never merge. There is no AI reviewer, so local testing and green CI are the gate. Use when opening a PR, pushing to an open PR, or when asked whether a PR is ready.
---

# repo-prs

No AI reviewer runs on PRs. Green CI and the testing done in the local session are the whole gate, so neither is optional.

## Before opening

- Branch from the default branch. One topic per PR.
- `dagger check` passes locally. Changelog entry added (see repo-docs).
- Test the change for real in the session, beyond the checks: run the app, script or command it touches, and confirm what it should do. A change with no way to run it says so in the PR body.
- Review your own diff before pushing: secrets, private info, debug leftovers, unrelated changes.
- PR body: what changed and why in a few bullets, how it was tested, anything the owner must do (tag, secret, setting).

## Wait for CI

1. After opening the PR or pushing to it, wait for every check to finish. Don't poll in a tight loop:
   ```sh
   gh pr checks <n> --watch
   ```
2. A failing check: read its log (`gh run view <run-id> --log-failed`), fix the cause, push, wait again. Never skip, retry blindly or weaken a check to get green.
3. Human review comments on the PR: fix each, or reply with why it doesn't apply.

## Never merge

- The owner merges. Report the PR as ready: link, CI result, how it was tested.
- Releases that follow a merge (tags) are listed in the PR body for the owner.
