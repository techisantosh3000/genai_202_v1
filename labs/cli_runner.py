"""Subprocess Wrapper for Non-Interactive Google Antigravity CLI (`agy`) Execution."""

from __future__ import annotations

import shutil
import subprocess


def run_agy_subcommand(args: list[str], timeout_seconds: int = 30) -> str:
    """Executes a non-interactive `agy` CLI command and captures combined stdout/stderr.

    Args:
        args (list[str]): CLI arguments passed to `agy` (e.g., `["--version"]` or `["mcp", "list"]`).
        timeout_seconds (int): Maximum execution wait time in seconds.

    Returns:
        str: Captured CLI output or an installation instruction if `agy` is missing from PATH.
    """
    agy_bin = shutil.which("agy")
    if not agy_bin:
        return "[agy CLI Not Found] Install in PowerShell: irm https://antigravity.google/cli/install.ps1 | iex"

    proc = subprocess.run([agy_bin, *args], capture_output=True, text=True, timeout=timeout_seconds)
    output = f"{proc.stdout}\n{proc.stderr}".strip()
    return output if output else f"Command 'agy {' '.join(args)}' succeeded (exit code 0)."
