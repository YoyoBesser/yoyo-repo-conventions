from conftest import write

import check_layout

GOOD = {
    "README.md": "# r\n",
    "AGENTS.md": "# a\n",
    "CLAUDE.md": "@AGENTS.md\n",
    ".github/dependabot.yml": "version: 2\n",
    "docs/changelog/README.md": "# c\n",
    "tools/AGENTS.md": "# t\n",
    "tools/CLAUDE.md": "@AGENTS.md",
}


def test_good_layout(tmp_path, capsys):
    assert check_layout.main([str(write(tmp_path, GOOD))]) == 0
    assert "Layout OK." in capsys.readouterr().out


def test_missing_required_files(tmp_path, capsys):
    write(tmp_path, {"README.md": "x"})
    assert check_layout.main([str(tmp_path)]) == 1
    out, err = capsys.readouterr()
    assert "missing: AGENTS.md" in out and "missing: .github/dependabot.yml" in out
    assert "missing: README.md" not in out
    assert "repo-layout" in err


def test_claude_md_rules(tmp_path):
    write(
        tmp_path,
        GOOD | {"CLAUDE.md": "rules here\n", "a/CLAUDE.md": "@AGENTS.md\n", "b/AGENTS.md": "x"},
    )
    assert check_layout.problems(tmp_path, []) == [
        "CLAUDE.md: must contain only `@AGENTS.md`",
        "a/CLAUDE.md: no AGENTS.md beside it",
        "b/AGENTS.md: no CLAUDE.md beside it",
    ]


def test_runs_as_a_script(tmp_path, run_script):
    assert run_script("check_layout.py", str(write(tmp_path, GOOD))) == 0


def test_exclude(tmp_path):
    write(
        tmp_path, GOOD | {"dotfiles/claude/CLAUDE.md": "global rules\n", "vendor/x/AGENTS.md": "x"}
    )
    assert check_layout.problems(tmp_path, ["dotfiles/claude/CLAUDE.md", "vendor/**"]) == []
