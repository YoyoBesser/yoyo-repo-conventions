"""Every doc link and docs/ pointer resolves: skills/repo-docs/SKILL.md"""

from __future__ import annotations

import re
import sys
from pathlib import Path
from urllib.parse import unquote

MD_LINK = re.compile(r"!?\[[^\]]*\]\(<?([^)\s>]+)>?(?:\s+\"[^\"]*\")?\)")
# Repo-relative pointer in code comments: docs/<area>.md#<heading>
DOCS_POINTER = re.compile(r"(?<![\w./-])(docs/[\w./-]+?\.md)(?:#([\w-]+))?")
FENCE = re.compile(r"^\s*(```|~~~)")
INLINE_CODE = re.compile(r"`[^`]*`")
SCHEME = re.compile(r"^[a-z][a-z0-9+.-]*:", re.IGNORECASE)


def slug(heading: str) -> str:
    """GitHub's heading anchor."""
    return re.sub(r"[^\w\- ]", "", heading.strip().lower()).replace(" ", "-")


def prose_lines(text: str) -> list[tuple[int, str]]:
    """(line number, line) outside fenced code, with inline code removed."""
    out, fenced = [], False
    for n, line in enumerate(text.splitlines(), 1):
        if FENCE.match(line):
            fenced = not fenced
        elif not fenced:
            out.append((n, INLINE_CODE.sub("", line)))
    return out


def anchors(md: Path) -> set[str]:
    names: set[str] = set()
    counts: dict[str, int] = {}
    for _, line in prose_lines(md.read_text()):
        if m := re.match(r"#{1,6}\s+(.*?)\s*#*\s*$", line):
            base = slug(m.group(1))
            n = counts.get(base, 0)
            names.add(f"{base}-{n}" if n else base)  # GitHub suffixes repeats: -1, -2
            counts[base] = n + 1
    return names


def check(target: Path, anchor: str | None) -> str | None:
    if not target.exists():
        return "no such file"
    if anchor and target.suffix == ".md" and anchor not in anchors(target):
        return f"no heading #{anchor}"
    return None


def md_links(root: Path, md: Path) -> list[str]:
    out = []
    for n, line in prose_lines(md.read_text()):
        for raw in MD_LINK.findall(line):
            if SCHEME.match(raw) or raw.startswith("/") or "{{" in raw:
                continue
            path, _, anchor = unquote(raw).split("?")[0].partition("#")
            target = (md.parent / path) if path else md
            if err := check(target, anchor or None):
                out.append(f"{md.relative_to(root)}:{n}: {raw}: {err}")
    return out


def code_pointers(root: Path, file: Path) -> list[str]:
    try:
        text = file.read_text()
    except UnicodeDecodeError:
        return []
    out = []
    for n, line in enumerate(text.splitlines(), 1):
        for path, anchor in DOCS_POINTER.findall(line):
            if err := check(root / path, anchor or None):
                ref = path + (f"#{anchor}" if anchor else "")
                out.append(f"{file.relative_to(root)}:{n}: {ref}: {err}")
    return out


def problems(root: Path, exclude: list[str]) -> list[str]:
    out = []
    for file in sorted(p for p in root.rglob("*") if p.is_file()):
        rel = file.relative_to(root)
        if any(rel.full_match(g) for g in exclude):
            continue
        out += md_links(root, file) if file.suffix == ".md" else code_pointers(root, file)
    return out


def main(argv: list[str]) -> int:
    root, exclude = Path(argv[0]), argv[1:]
    found = problems(root, exclude)
    for p in found:
        print(p)
    if found:
        print("Broken doc links. Rules: skills/repo-docs/SKILL.md", file=sys.stderr)
        return 1
    print("Doc links OK.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
