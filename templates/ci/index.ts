// <Repo> CI checks for `dagger check`: docs/ci.md
// Start from this file after `dagger module init typescript --name ci -y`.
// Shared checks (layout, doc links, LFS, Python, actionlint) come from the
// conventions module: don't repeat them here.
import { dag as core, Workspace, Directory, Container } from "@dagger.io/core"
import { object, func, check } from "@dagger.io/module"

const NODE_IMAGE = "node:24-trixie-slim" // latest: https://hub.docker.com/_/node (checked YYYY-MM-DD)

@object()
export class Ci {
  source: Directory

  constructor(ws: Workspace) {
    this.source = ws.directory("/", { exclude: ["**/node_modules", "**/.git", "**/.venv"], gitignore: true })
  }

  /** The repo with its locked npm packages installed. */
  @func()
  app(): Container {
    return core
      .container()
      .from(NODE_IMAGE)
      .withMountedCache("/root/.npm", core.cacheVolume("npm"))
      .withDirectory("/src", this.source)
      .withWorkdir("/src")
      .withExec(["npm", "ci"])
  }

  /** One @check per area. Fail = throw, or a failing withExec. */
  @func()
  @check()
  async test(): Promise<void> {
    await this.app().withExec(["npm", "test"]).sync()
  }
}
