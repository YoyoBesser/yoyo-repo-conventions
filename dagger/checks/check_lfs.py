"""Binary files are committed as Git LFS pointers: skills/repo-layout/SKILL.md#files"""

from __future__ import annotations

import subprocess
import sys
from pathlib import Path, PurePosixPath

BINARY_SUFFIXES = {
    ".stl", ".3mf", ".step", ".png", ".jpg", ".jpeg", ".gif", ".webp",
    ".pdf", ".zip", ".gz", ".tgz", ".mp4", ".mov",
}  # fmt: skip
POINTER_PREFIX = b"version https://git-lfs"


def git(repo: Path, *args: str, stdin: bytes | None = None) -> bytes:
    return subprocess.run(
        ["git", "-C", str(repo), *args], input=stdin, capture_output=True, check=True
    ).stdout


def index(repo: Path) -> dict[str, str]:
    """Path to blob id, for every file in the index."""
    out = {}
    for entry in git(repo, "ls-files", "-s", "-z").split(b"\0"):
        if entry:
            meta, path = entry.decode().split("\t", 1)
            out[path] = meta.split()[1]
    return out


def lfs_paths(repo: Path, paths: list[str]) -> set[str]:
    """Paths whose committed .gitattributes say filter=lfs."""
    out = git(
        repo, "check-attr", "--cached", "-z", "--stdin", "filter", stdin="\0".join(paths).encode()
    )
    fields = out.decode().split("\0")
    return {fields[i] for i in range(0, len(fields) - 2, 3) if fields[i + 2] == "lfs"}


def problems(repo: Path, exclude: list[str]) -> list[str]:
    blobs = index(repo)
    lfs = lfs_paths(repo, list(blobs))
    out = []
    for path, blob in blobs.items():
        if any(PurePosixPath(path).full_match(g) for g in exclude):
            continue
        if path in lfs:
            if not git(repo, "cat-file", "blob", blob).startswith(POINTER_PREFIX):
                out.append(f"{path}: marked LFS in .gitattributes but committed as a raw file")
        elif PurePosixPath(path).suffix.lower() in BINARY_SUFFIXES:
            out.append(f"{path}: binary type not tracked by LFS in .gitattributes")
    return out


def main(argv: list[str]) -> int:
    repo, exclude = Path(argv[0]), argv[1:]
    found = problems(repo, exclude)
    for p in found:
        print(p)
    if found:
        print(
            "Fix: add the type to .gitattributes (git lfs track '*.<ext>'), "
            "then run: git add --renormalize .",
            file=sys.stderr,
        )
        return 1
    print("Git LFS OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
