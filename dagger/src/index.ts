// Shared convention checks for every repo: docs/dagger-module.md
import { dag as core, Workspace, Directory, Container } from "@dagger.io/core"
import { object, func, check } from "@dagger.io/module"

const UV_IMAGE = "ghcr.io/astral-sh/uv:0.14.0-python3.13-trixie" // latest: https://github.com/astral-sh/uv/releases (checked 2026-12-31)
const RUFF = "ruff@0.17.8" // latest: https://github.com/astral-sh/ruff/releases (checked 2026-12-31)
const ACTIONLINT_IMAGE = "rhysd/actionlint:1.7.12" // latest: https://github.com/rhysd/actionlint/releases (checked 2026-12-31)
const SKIP = ["**/node_modules", "**/.git", "**/.venv", "**/__pycache__", "**/.pytest_cache", "**/.ruff_cache"]
// Test fixtures and past changelog entries may hold links that are meant not to resolve.
const DOC_LINKS_SKIP = ["**/tests/**", "**/test/**", "docs/changelog/**"]

@object()
export class Conventions {
  source: Directory
  /** Snapshot .git at HEAD (works in worktrees): docs/dagger-module.md#git-lfs */
  git: Directory
  checks: Directory

  /** uv projects to lint and test, as repo-relative paths. */
  @func()
  python: string[]

  /** CLAUDE.md / AGENTS.md globs layout skips: files that are not repo instructions. */
  @func()
  layoutExclude: string[]

  /** Globs skipped by docLinks, on top of tests and docs/changelog. */
  @func()
  docLinksExclude: string[]

  /** Globs skipped by gitLfs: binaries kept out of LFS on purpose. */
  @func()
  lfsExclude: string[]

  constructor(
    ws: Workspace,
    python: string[] = [],
    layoutExclude: string[] = [],
    docLinksExclude: string[] = [],
    lfsExclude: string[] = [],
  ) {
    this.source = ws.directory("/", { exclude: SKIP, gitignore: true })
    this.git = ws.git().directory()
    this.checks = core.currentModule().source().directory("checks")
    this.python = python
    this.layoutExclude = layoutExclude
    this.docLinksExclude = docLinksExclude
    this.lfsExclude = lfsExclude
  }

  /** uv image with git, the convention scripts at /checks and the repo at /src. */
  @func()
  base(): Container {
    return core
      .container()
      .from(UV_IMAGE)
      .withMountedCache("/root/.cache/uv", core.cacheVolume("uv"))
      .withEnvVariable("UV_LINK_MODE", "copy")
      .withDirectory("/checks", this.checks, { exclude: ["tests", ".venv"] })
      .withDirectory("/src", this.source)
      .withWorkdir("/src")
  }

  private script(name: string, args: string[]): Container {
    return this.base().withExec(["uv", "run", "--project", "/checks", "--no-dev", `/checks/${name}`, "/src", ...args])
  }

  /** README, AGENTS.md, CLAUDE.md pairs, dependabot, changelog: skills/repo-layout. */
  @func()
  @check()
  async layout(): Promise<void> {
    await this.script("check_layout.py", this.layoutExclude).sync()
  }

  /** Markdown links and docs/ pointers in code resolve: skills/repo-docs. */
  @func()
  @check()
  async docLinks(): Promise<void> {
    await this.script("check_doc_links.py", [...DOC_LINKS_SKIP, ...this.docLinksExclude]).sync()
  }

  /** Committed binaries are LFS pointers: docs/dagger-module.md#git-lfs */
  @func()
  @check()
  async gitLfs(): Promise<void> {
    await this.base()
      .withDirectory("/src/.git", this.git)
      .withExec(["git", "config", "--global", "--add", "safe.directory", "*"])
      .withExec(["uv", "run", "--project", "/checks", "--no-dev", "/checks/check_lfs.py", "/src", ...this.lfsExclude])
      .sync()
  }

  /** Each uv project in `python`: locked sync, ruff, pytest with the 100% gate. */
  @func()
  @check()
  async pythonProjects(): Promise<void> {
    await Promise.all(
      this.python.map((path) =>
        this.base()
          .withWorkdir(`/src/${path}`)
          .withExec(["sh", "-c", "grep -q -- '--cov-fail-under=100' pyproject.toml || { echo 'pyproject.toml: pytest addopts needs --cov-fail-under=100' >&2; exit 1; }"])
          .withExec(["uv", "sync", "--locked"])
          .withExec(["uvx", RUFF, "check", "."])
          .withExec(["uvx", RUFF, "format", "--check", "."])
          .withExec(["uv", "run", "--locked", "pytest"])
          .sync(),
      ),
    )
  }

  /** actionlint on .github/workflows, if the repo has any. */
  @func()
  @check()
  async actionlint(): Promise<void> {
    const workflows = await this.source.glob(".github/workflows/*.{yml,yaml}")
    if (workflows.length === 0) return
    await core
      .container()
      .from(ACTIONLINT_IMAGE)
      .withDirectory("/src", this.source, { include: [".github/**"] })
      .withWorkdir("/src")
      .withExec(["actionlint"])
      .sync()
  }
}
