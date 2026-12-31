"""Files every repo has: skills/repo-layout/SKILL.md"""

from __future__ import annotations

import sys
from pathlib import Path, PurePosixPath

REQUIRED = [
    "README.md",
    "AGENTS.md",
    "CLAUDE.md",
    ".github/dependabot.yml",
    "docs/changelog/README.md",
]
CLAUDE_MD = "@AGENTS.md"


def problems(root: Path, exclude: list[str]) -> list[str]:
    def kept(path: Path) -> bool:
        return not any(PurePosixPath(path.relative_to(root)).full_match(g) for g in exclude)

    out = [f"missing: {p}" for p in REQUIRED if not (root / p).exists()]
    for claude in filter(kept, sorted(root.rglob("CLAUDE.md"))):
        rel = claude.relative_to(root)
        if claude.read_text().strip() != CLAUDE_MD:
            out.append(f"{rel}: must contain only `{CLAUDE_MD}`")
        if not (claude.parent / "AGENTS.md").exists():
            out.append(f"{rel}: no AGENTS.md beside it")
    for agents in filter(kept, sorted(root.rglob("AGENTS.md"))):
        if not (agents.parent / "CLAUDE.md").exists():
            out.append(f"{agents.relative_to(root)}: no CLAUDE.md beside it")
    return out


def main(argv: list[str]) -> int:
    found = problems(Path(argv[0]), argv[1:])
    for p in found:
        print(p)
    if found:
        print("Layout rules: skills/repo-layout/SKILL.md in yoyo-repo-conventions", file=sys.stderr)
        return 1
    print("Layout OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
