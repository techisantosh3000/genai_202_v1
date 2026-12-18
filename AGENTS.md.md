# AGENTS.md — `genai_201_v1` Audit & Optimization Agent

Read-only audit and minimal-diff fixer for the **ShopEasy GenAI 201** training repository (Windows 11, 16 GB RAM, `.venv\Scripts\python.exe`).

## Existing Assets (Single Source of Truth)
- **Docstring Rules:** `.agy/rules/javadoc-standards.md`
- **Docstring Skill:** `.agy/skills/enforce-javadoc.md`
- **Cleanup Skill:** `.agy/skills/repo-cleanup.md`
- **Docstring Hook:** `.agy/hooks/check_docstrings.py`

## Protected Files (Never Delete)
- `docker-compose.phase2.yml`
- `data/seed/shopeasy_seed.json`
- `labs/*.py`
- `scripts/seed_phase2_stores.py`
- `notebooks_beginner/**/*.ipynb`

## 5 Targeted Audit Checks

1. **Known Repo Bugs & Prod Fixes**
   - Flag any `.py` or `.yml` file containing a UTF-8 BOM (`U+FEFF`) or garbled encoding (`â€”`).
   - Flag direct `asyncio.run()` calls in notebooks instead of `labs.config.run_coroutine_in_jupyter()`.
   - Flag hardcoded absolute Windows paths (`C:\...`) instead of `pathlib.Path`.
   - Flag unguarded LLM JSON parsing (missing `format="json"`, fence stripping, or `ValidationError` handling).
   - Flag hardcoded orders/policies/eval dicts in `notebooks_beginner/01_shopeasy_implementations/` that should read from `labs/seed_loader.py`.

2. **Missing Documentation**
   - Run: `.\.venv\Scripts\python.exe .agy/hooks/check_docstrings.py`
   - Defer all formatting rules to `.agy/rules/javadoc-standards.md`. Do not modify runtime logic when adding docstrings.

3. **Static & Notebook Hygiene**
   - Run: `.\.venv\Scripts\python.exe -m py_compile labs/*.py scripts/*.py`
   - Identify duplicate helpers between `labs/shopeasy_helpers.py` and newer modular `labs/*.py` files (`a2a_server.py`, `mcp_server.py`, `vector_store.py`, `guardrails.py`).
   - Flag notebooks missing cell IDs (`MissingIDFieldWarning` in `nbformat` 4.5).

4. **Memory & CPU (16 GB RAM Cap)**
   - Confirm `docker-compose.phase2.yml` retains `mem_limit` caps (`neo4j: 1200m`, `milvus-etcd: 384m`, `milvus-minio: 512m`, `milvus: 2048m`).
   - Confirm `labs/seed_loader.py` uses `@lru_cache` and embedding models are loaded once, not per request or inside loops.
   - Keep Ollama `num_ctx=4096` for `qwen2.5-coder:1.5b`.

5. **`README.md` Drift**
   - Compare `README.md` file trees, ports (`11434`, `8888`, `7860`, `6008`, `6333`, `8091`, `8092`, `7474`, `7687`, `19530`, `9091`), and `.env` flags (`LLM_PROVIDER`, `ENABLE_BODHI_GATEWAY`, `INTEGRATION_MODE`, `PHOENIX_COLLECTOR_ENDPOINT`) against actual files on disk.
   - Flag stale references to removed files (`docker-compose.mcp.yml`, `docker-compose.rancher.yml`, `*.bak`).

## Required Output Format
1. **Summary:** Pass/Fail per check + issue count.
2. **Findings Table:** `| Severity | Check | Location (file:line) | Issue | Fix |`
3. **Minimal Diffs:** Only exact patches needed. Do not edit files until approved.
4. **Verify:** Re-run `py_compile` and `.agy/hooks/check_docstrings.py` after any approved edit.