"""Subprocess Python runner used by the sandbox_executor skill."""

from __future__ import annotations

import os
import subprocess
import sys
import tempfile
from pathlib import Path

DEFAULT_TIMEOUT_S = 30
DEFAULT_STDOUT_CAP = 1_000_000
DEFAULT_STDERR_CAP = 1_000_000
DEFAULT_ENV_WHITELIST = ("PATH", "HOME", "LANG", "LC_ALL", "LC_CTYPE")


def _truncate(blob: bytes, cap: int) -> tuple[str, bool]:
    if len(blob) <= cap:
        return blob.decode("utf-8", errors="replace"), False
    head = blob[: max(0, cap - 200)].decode("utf-8", errors="replace")
    return head + f"\n...[truncated; {len(blob) - cap + 200} more bytes]...", True


def run_python(
    code: str,
    *,
    timeout_s: int = DEFAULT_TIMEOUT_S,
    stdout_cap: int = DEFAULT_STDOUT_CAP,
    stderr_cap: int = DEFAULT_STDERR_CAP,
    env_whitelist: tuple[str, ...] = DEFAULT_ENV_WHITELIST,
    extra_env: dict[str, str] | None = None,
) -> dict:
    scrubbed = {key: os.environ[key] for key in env_whitelist if key in os.environ}
    if extra_env:
        scrubbed.update(extra_env)

    with tempfile.TemporaryDirectory(prefix="s8sandbox-") as cwd:
        script_path = Path(cwd) / "main.py"
        script_path.write_text(code, encoding="utf-8")

        timed_out = False
        try:
            completed = subprocess.run(
                [sys.executable, str(script_path)],
                cwd=cwd,
                env=scrubbed,
                input=b"",
                capture_output=True,
                timeout=timeout_s,
            )
            stdout_b, stderr_b = completed.stdout, completed.stderr
            exit_code = completed.returncode
        except subprocess.TimeoutExpired as exc:
            timed_out = True
            stdout_b = exc.stdout or b""
            stderr_b = (exc.stderr or b"") + f"\n[sandbox] killed after {timeout_s}s wall-clock".encode()
            exit_code = -1

        stdout_txt, stdout_truncated = _truncate(stdout_b, stdout_cap)
        stderr_txt, stderr_truncated = _truncate(stderr_b, stderr_cap)

        files_written = []
        for path in sorted(Path(cwd).iterdir()):
            if path.name == "main.py":
                continue
            try:
                files_written.append({"name": path.name, "size_bytes": path.stat().st_size})
            except OSError:
                continue

        return {
            "exit_code": exit_code,
            "stdout": stdout_txt,
            "stdout_truncated": stdout_truncated,
            "stderr": stderr_txt,
            "stderr_truncated": stderr_truncated,
            "files_written": files_written,
            "timed_out": timed_out,
            "cwd": cwd,
        }
