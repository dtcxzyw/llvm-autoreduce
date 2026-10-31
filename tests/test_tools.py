"""Tests for the toolchain build manager."""

import subprocess

from llvm_autoreduce import tools


def _git(*args, cwd):
    return subprocess.run(
        ["git", *args], cwd=cwd, check=True, capture_output=True, text=True,
    )


def test_fetch_updates_tags(tmp_path):
    remote = tmp_path / "remote.git"
    _git("init", "--bare", str(remote), cwd=tmp_path)

    seed = tmp_path / "seed"
    _git("clone", str(remote), str(seed), cwd=tmp_path)
    _git("config", "user.email", "test@example.com", cwd=seed)
    _git("config", "user.name", "Test", cwd=seed)
    _git("checkout", "-q", "-b", "main", cwd=seed)
    (seed / "file").write_text("one")
    _git("add", "file", cwd=seed)
    _git("commit", "-qm", "initial", cwd=seed)
    _git("push", "-q", "origin", "main", cwd=seed)

    work = tmp_path / "work"
    _git("clone", str(remote), str(work), cwd=tmp_path)

    (seed / "file").write_text("two")
    _git("commit", "-qam", "second", cwd=seed)
    _git("tag", "-a", "llvmorg-24-init", "-m", "24", cwd=seed)
    _git("push", "-q", "origin", "main", cwd=seed)
    _git("push", "-q", "origin", "llvmorg-24-init", cwd=seed)

    assert "llvmorg-24-init" not in _git("tag", "-l", cwd=work).stdout.splitlines()

    tools._fetch(work, "origin", "main")

    assert "llvmorg-24-init" in _git("tag", "-l", cwd=work).stdout.splitlines()
