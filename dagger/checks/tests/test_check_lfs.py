import subprocess

import pytest
from conftest import write

import check_lfs

# A host git-lfs would turn raw test files into pointers on add.
NO_LFS_FILTER = [
    "-c",
    "filter.lfs.clean=cat",
    "-c",
    "filter.lfs.process=",
    "-c",
    "filter.lfs.required=false",
]
POINTER = b"version https://git-lfs.github.com/spec/v1\noid sha256:" + b"0" * 64 + b"\nsize 3\n"


@pytest.fixture
def repo(tmp_path):
    def add(files):
        write(tmp_path, files)
        subprocess.run(["git", "-C", str(tmp_path), *NO_LFS_FILTER, "add", "-A"], check=True)
        return tmp_path

    subprocess.run(["git", "init", "-q", str(tmp_path)], check=True)
    return add


ATTRS = {".gitattributes": "*.stl filter=lfs diff=lfs merge=lfs -text\n*.png filter=lfs\n"}


def test_pointers_pass(repo, capsys):
    root = repo(ATTRS | {"a.stl": POINTER, "img/b.png": POINTER, "README.md": "hi"})
    assert check_lfs.main([str(root)]) == 0
    assert "Git LFS OK." in capsys.readouterr().out


def test_raw_file_marked_lfs_fails(repo, capsys):
    root = repo(ATTRS | {"a.stl": b"solid x\n", "ok.png": POINTER})
    assert check_lfs.main([str(root)]) == 1
    out, err = capsys.readouterr()
    assert out.splitlines() == ["a.stl: marked LFS in .gitattributes but committed as a raw file"]
    assert "git add --renormalize" in err


def test_binary_type_without_lfs_fails(repo):
    root = repo(ATTRS | {"doc/Manual.PDF": b"%PDF", "notes.txt": b"x"})
    assert check_lfs.problems(root, []) == [
        "doc/Manual.PDF: binary type not tracked by LFS in .gitattributes"
    ]


def test_exclude(repo):
    root = repo({"site/assets/logo.png": b"\x89PNG"})
    assert check_lfs.problems(root, ["site/**"]) == []


def test_empty_repo(repo):
    assert check_lfs.problems(repo({}), []) == []


def test_runs_as_a_script(repo, run_script):
    assert run_script("check_lfs.py", str(repo({"a.gif": b"GIF8"}))) == 1
