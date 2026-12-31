---
name: repo-prs
description: How agents open and finish pull requests in YoyoBesser repos - local gate first, then wait for the review agent (currently Baz, baz-reviewer[bot]) to finish, fix or answer every comment, repeat until clean, never merge. Use when opening a PR, pushing to an open PR, or when asked whether a PR is ready.
---

# repo-prs

## Before opening

- Branch from the default branch. One topic per PR.
- `dagger check` passes locally. Changelog entry added (see repo-docs).
- PR body: what changed and why in a few bullets, plus anything the owner must do (tag, secret, setting).

## Wait for the review agent

The review agent is Baz (`baz-reviewer[bot]`). It reviews every push and shows up as the **Baz Reviewer** check run.

1. After opening the PR or pushing to it, wait until the Baz Reviewer check run is `completed`. Don't poll in a tight loop:
   ```sh
   gh pr checks <n> --watch                      # returns when all checks finish
   gh event listen --resource <PR URL> --event com.github.pull_request.review.submitted.v1
   ```
2. Read its review and every inline comment:
   ```sh
   gh api repos/<owner>/<repo>/pulls/<n>/comments --jq '.[] | select(.user.login == "baz-reviewer[bot]")'
   ```
3. For each comment: fix it, or reply on the comment with why it doesn't apply. Never ignore one silently.
4. Push the fixes. Baz reviews again: go back to step 1. Done when Baz's latest run adds no new comments and every earlier one is fixed or answered.
5. CI (`dagger-check`) must be green too.

- Check run concluded `skipped` with title `Baz Reviewer hit rate limits`: Baz has an hourly review limit. Wait for it to reset, then comment `baz review` on the PR to request the review, and wait again.
- No Baz Reviewer check run within 10 minutes of a push: Baz may not be installed on the repo. Say so to the owner, don't wait forever.

## Never merge

- The owner merges. Report the PR as ready: link, what Baz found, what was fixed or answered.
- Releases that follow a merge (tags) are listed in the PR body for the owner.
