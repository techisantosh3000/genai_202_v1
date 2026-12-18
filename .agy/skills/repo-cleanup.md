# Skill: repo-cleanup

## Trigger
Use when asked to clean up obsolete files, backups, caches, or duplicate Docker Compose files in `genai_201_v1`.

## Protected Files (Never Delete)
- `docker-compose.phase2.yml` (active Phase 2 Neo4j + Milvus stack)
- `data/seed/shopeasy_seed.json`
- `labs/*.py`
- `scripts/seed_phase2_stores.py`
- All `notebooks_beginner/**/*.ipynb`

## Safe Cleanup Targets
- Superseded compose files: `docker-compose.mcp.yml`, `docker-compose.rancher.yml`
- Migration backups: `*.bak`, `*.seed.bak`, `*.orig`, `*.tmp`
- Caches: `__pycache__/`, `.ipynb_checkpoints/`, `*.pyc`

## Execution Steps
1. Perform a dry-run audit listing every candidate file and its size.
2. Delete only confirmed safe targets.
3. Verify imports still pass:
   `.\.venv\Scripts\python.exe -c "import labs.model_loader, labs.seed_loader, labs.guardrails; print('OK')"`
