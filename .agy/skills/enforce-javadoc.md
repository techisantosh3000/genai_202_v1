# Skill: enforce-javadoc

## Trigger
Use when asked to add, audit, or backfill Javadoc-style docstrings across `labs/`, `scripts/`, or `notebooks_beginner/`.

## Execution Steps
1. Scan target `.py` files with Python's `ast` module to find every module, class, and function missing a docstring (or missing `Args:`/`Returns:`).
2. Add Javadoc-style docstrings conforming to `.agy/rules/javadoc-standards.md` without modifying executable logic.
3. Run `.\.venv\Scripts\python.exe -m py_compile <file>` on every edited file.
4. Run the verification check:
   `.\.venv\Scripts\python.exe .agy/hooks/check_docstrings.py`
5. Report exact counts: files scanned, docstrings added, and any remaining gaps.
