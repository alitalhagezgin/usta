"""Shared helpers for the script tests (standard library only)."""

from __future__ import annotations

import json
import os
import shutil
import stat
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parents[1]
SCRIPTS_DIR = REPO_ROOT / "skills" / "usta" / "scripts"
FIXTURES_DIR = REPO_ROOT / "tests" / "fixtures"
FIXTURES = ("nextjs-app", "spring-boot-api", "express-messy")
CANARY = "USTA_CANARY_MUST_NOT_LEAK"


def run_script(name: str, *args) -> tuple:
    """Run a skill script with the current interpreter. Returns (code, stdout, data)."""
    proc = subprocess.run(
        [sys.executable, str(SCRIPTS_DIR / name), *map(str, args)],
        capture_output=True,
        timeout=120,
    )
    stdout = proc.stdout.decode("utf-8")
    try:
        data = json.loads(stdout)
    except ValueError:
        data = None
    return proc.returncode, stdout, data


def git_available() -> bool:
    return shutil.which("git") is not None


def git(cwd, *args) -> str:
    proc = subprocess.run(
        ["git", "-c", "user.name=usta-tests", "-c", "user.email=tests@example.invalid",
         "-c", "commit.gpgsign=false", "-c", "init.defaultBranch=main", *args],
        cwd=str(cwd), capture_output=True, check=True,
    )
    return proc.stdout.decode("utf-8").strip()


def _force_remove(func, path, _exc):
    os.chmod(path, stat.S_IWRITE)
    func(path)


class TempProject:
    """Copy a fixture (or start empty) in a temp dir; optionally make it a git repo."""

    def __init__(self, fixture: str | None = None, git_init: bool = False):
        self.fixture = fixture
        self.git_init = git_init
        self._tmp = None
        self.path = None

    def __enter__(self) -> "TempProject":
        self._tmp = tempfile.mkdtemp(prefix="usta-test-")
        self.path = Path(self._tmp) / (self.fixture or "project")
        if self.fixture:
            shutil.copytree(FIXTURES_DIR / self.fixture, self.path)
        else:
            self.path.mkdir()
        if self.git_init:
            git(self.path, "init", "-q")
            git(self.path, "add", "-A")
            git(self.path, "commit", "-q", "--allow-empty", "-m", "initial")
        return self

    def __exit__(self, *exc):
        # git marks object files read-only, which breaks rmtree on Windows.
        if sys.version_info >= (3, 12):
            shutil.rmtree(self._tmp, onexc=_force_remove)
        else:
            shutil.rmtree(self._tmp, onerror=_force_remove)

    def write(self, rel: str, content: str = "") -> Path:
        target = self.path / rel
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")
        return target
