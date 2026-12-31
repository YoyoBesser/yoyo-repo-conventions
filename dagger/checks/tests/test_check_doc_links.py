from conftest import write

import check_doc_links as cdl

DOC = """# Title

## Script injection

## Repeat
## Repeat

```md
## Not a heading
[broken](nowhere.md)
```
"""


def problems(tmp_path, files, exclude=()):
    return cdl.problems(write(tmp_path, files), list(exclude))


def test_slug():
    assert cdl.slug("Script injection") == "script-injection"
    assert cdl.slug("`uv` + pytest: 100%!") == "uv--pytest-100"


def test_anchors_skip_code_and_number_repeats(tmp_path):
    write(tmp_path, {"d.md": DOC})
    assert cdl.anchors(tmp_path / "d.md") == {"title", "script-injection", "repeat", "repeat-1"}


def test_markdown_links(tmp_path):
    files = {
        "docs/ci.md": DOC,
        "README.md": (
            "[ok](docs/ci.md#script-injection) [dup](docs/ci.md#repeat-1) [dir](docs/)\n"
            "[self](#readme) ![img](docs/ci.md) [code](`x.md`) `[inline](gone.md)`\n"
            "[web](https://x.y/z.md) [mail](mailto:a@b) [site](/about/) [liquid]({{ site.url }}/a)\n"
            "[query](docs/ci.md?plain=1#L3) [space](docs/a%20b.md) [angle](<docs/ci.md>)\n"
            "# Readme\n"
        ),
        "docs/a b.md": "x",
    }
    assert problems(tmp_path, files) == []


def test_broken_markdown_links(tmp_path):
    files = {"docs/ci.md": DOC, "docs/x.md": "[a](ci.md#nope)\n[b](gone.md)\n[c](#missing)\n"}
    assert problems(tmp_path, files) == [
        "docs/x.md:1: ci.md#nope: no heading #nope",
        "docs/x.md:2: gone.md: no such file",
        "docs/x.md:3: #missing: no heading #missing",
    ]


def test_code_pointers(tmp_path):
    files = {
        "docs/ci.md": DOC,
        "ci.yml": "# Untrusted input via env: docs/ci.md#script-injection\n# docs/ci.md\n",
        "main.ts": "// docs/ci.md#gone\n// docs/none.md\n// see mydocs/ci.md#gone, ../docs/ci.md#x\n",
        "logo.bin": b"\xff\xfe\x00docs/none.md",
    }
    assert problems(tmp_path, files) == [
        "main.ts:1: docs/ci.md#gone: no heading #gone",
        "main.ts:2: docs/none.md: no such file",
    ]


def test_anchor_on_non_markdown_target_is_not_checked(tmp_path):
    assert problems(tmp_path, {"a.py": "x", "README.md": "[l](a.py#L10)\n"}) == []


def test_exclude(tmp_path):
    files = {"tests/test_x.py": "docs/none.md\n", "skills/s.md": "[x](gone.md)\n"}
    assert problems(tmp_path, files, ["tests/**", "skills/*.md"]) == []


def test_main(tmp_path, capsys, run_script):
    write(tmp_path, {"README.md": "[x](gone.md)\n", "tests/a.md": "[y](gone.md)\n"})
    assert cdl.main([str(tmp_path)]) == 1
    out, err = capsys.readouterr()
    assert "README.md:1: gone.md: no such file" in out and "repo-docs" in err
    (tmp_path / "gone.md").write_text("")
    assert run_script("check_doc_links.py", str(tmp_path), "tests/**") == 0
    assert "Doc links OK." in capsys.readouterr().out
