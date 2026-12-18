"""Pre-commit / AGY post-edit hook verifying Javadoc-style docstrings in labs/ and scripts/.

Usage:
    .\.venv\Scripts\python.exe .agy/hooks/check_docstrings.py
"""

from __future__ import annotations

import ast
import sys
from pathlib import Path

TARGET_DIRS = [Path("labs"), Path("scripts")]


def check_file(path: Path) -> list[str]:
    """Inspect a Python file via AST and return a list of missing docstring issues.

    Args:
        path (Path): Path to the Python source file.

    Returns:
        list[str]: Human-readable violation messages.
    """
    issues: list[str] = []
    tree = ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))

    if not ast.get_docstring(tree):
        issues.append(f"{path}:1 — missing module docstring")

    for node in ast.walk(tree):
        if isinstance(node, (ast.ClassDef, ast.FunctionDef, ast.AsyncFunctionDef)):
            if not ast.get_docstring(node):
                kind = "class" if isinstance(node, ast.ClassDef) else "function"
                issues.append(f"{path}:{node.lineno} — missing {kind} docstring for '{node.name}'")
    return issues


def main() -> int:
    """Run docstring validation across all target directories.

    Returns:
        int: 0 if all files pass, 1 if any missing docstrings are found.
    """
    all_issues: list[str] = []
    for folder in TARGET_DIRS:
        if not folder.exists():
            continue
        for py_file in sorted(folder.rglob("*.py")):
            all_issues.extend(check_file(py_file))

    if all_issues:
        print(f"[FAIL] Found {len(all_issues)} missing docstring(s):")
        for issue in all_issues:
            print("  -", issue)
        return 1

    print("[OK] All modules, classes, and functions in labs/ and scripts/ have docstrings.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
