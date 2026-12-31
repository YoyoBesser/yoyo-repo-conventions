import runpy
import sys
from pathlib import Path

import pytest

CHECKS = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(CHECKS))


def write(root: Path, files: dict[str, str | bytes]) -> Path:
    for name, data in files.items():
        path = root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data) if isinstance(data, bytes) else path.write_text(data)
    return root


@pytest.fixture
def run_script(monkeypatch):
    """Run a check as `python <script> args...`; returns its exit code."""

    def run(script: str, *args: str) -> int:
        monkeypatch.setattr(sys, "argv", [script, *args])
        with pytest.raises(SystemExit) as exit_:
            runpy.run_path(str(CHECKS / script), run_name="__main__")
        return exit_.value.code

    return run
