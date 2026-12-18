"""Idempotently append Section 12 (AGY Setup) to README.md.

Usage:
    .\.venv\Scripts\python.exe scripts/append_readme_agy.py
"""

from __future__ import annotations

from pathlib import Path

SECTION_12 = """
---

## 12. AGY (Antigravity) Setup — Javadoc Enforcement, Cleanup Skill & Hooks

This repository ships with **AGY (Antigravity)** configuration under `.agy/` to enforce consistent **Javadoc-style docstrings** across all Python modules, classes, functions, and scripts, and to automate safe repository hygiene.

### 12.1 `.agy/` Folder Layout

```text
.agy/
├── rules/
│   └── javadoc-standards.md     # Enforces module, class, and function Javadoc-style docstrings
├── skills/
│   ├── enforce-javadoc.md       # Audits and backfills missing docstrings across labs/ and scripts/
│   └── repo-cleanup.md          # Dry-run audit and safe removal of obsolete compose files, .bak, and caches
└── hooks/
    └── check_docstrings.py      # AST-based hook failing on any missing module, class, or function docstring
```

### 12.2 Running the Docstring Hook Manually

```powershell
.\.venv\Scripts\python.exe .agy/hooks/check_docstrings.py
```

- Exits `0` (`[OK]`) when every module, class, and function in `labs/` and `scripts/` has a docstring.
- Exits `1` (`[FAIL]`) with exact `file:line` locations for any missing docstring.
- Wired optionally into `.git/hooks/pre-commit` to block undocumented commits automatically.

### 12.3 AGY Prompt Commands

- **Enforce Javadocs:** `Use skill enforce-javadoc to add Javadoc-style docstrings to every module, class, and function in labs/ and scripts/, then run .agy/hooks/check_docstrings.py to verify.`
- **Clean Up Unused Files:** `Use skill repo-cleanup to audit and remove obsolete docker-compose files (keeping docker-compose.phase2.yml), .bak files, and caches.`
"""


def main() -> int:
    """Append Section 12 to README.md if not already present.

    Returns:
        int: Exit code (0 on success).
    """
    readme = Path("README.md")
    if not readme.exists():
        print("[SKIP] README.md not found in current directory.")
        return 1

    text = readme.read_text(encoding="utf-8")
    if "## 12. AGY (Antigravity) Setup" in text:
        print("[SKIP] Section 12 is already present in README.md.")
        return 0

    readme.write_text(text.rstrip() + "\n" + SECTION_12.lstrip("\n"), encoding="utf-8")
    print("[OK] Appended Section 12 to README.md.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
