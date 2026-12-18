"""One-shot utility script to wire Phoenix logging, normalize notebook IDs, and update README.md."""

from pathlib import Path
import nbformat
from nbformat.validator import normalize

root = Path.cwd()
nb_dir = root / "notebooks_beginner" / "01_shopeasy_implementations"
labs_dir = root / "labs"
labs_dir.mkdir(parents=True, exist_ok=True)

# 1a. Create labs/phoenix_logger.py
phoenix_lines = [
    '"""Optional Arize Phoenix (:6008) tracing & eval logger for ShopEasy Phase 5."""',
    "",
    "from __future__ import annotations",
    "",
    "import os",
    "from typing import Any",
    "",
    "",
    "def log_eval_run(",
    "    dataset_name: str,",
    "    results: list[dict[str, Any]],",
    "    score: float,",
    "    phoenix_endpoint: str | None = None,",
    ") -> bool:",
    '    endpoint = phoenix_endpoint or os.getenv("PHOENIX_COLLECTOR_ENDPOINT", "http://127.0.0.1:6008/v1/traces")',
    "    try:",
    "        from opentelemetry import trace",
    "        from opentelemetry.exporter.otlp.proto.http.trace_exporter import OTLPSpanExporter",
    "        from opentelemetry.sdk.trace import TracerProvider",
    "        from opentelemetry.sdk.trace.export import SimpleSpanProcessor",
    "    except ImportError:",
    '        print("[SKIP] OpenTelemetry not installed. Install: pip install arize-phoenix opentelemetry-sdk opentelemetry-exporter-otlp")',
    "        return False",
    "",
    "    try:",
    "        provider = TracerProvider()",
    "        exporter = OTLPSpanExporter(endpoint=endpoint)",
    "        provider.add_span_processor(SimpleSpanProcessor(exporter))",
    '        tracer = provider.get_tracer("shopeasy.phase5.evals")',
    "",
    '        with tracer.start_as_current_span(f"eval_gate:{dataset_name}") as span:',
    '            span.set_attribute("eval.dataset", dataset_name)',
    '            span.set_attribute("eval.score", float(score))',
    '            span.set_attribute("eval.total_cases", len(results))',
    '            span.set_attribute("eval.passed", int(sum(1 for r in results if r.get("ok"))))',
    '            span.set_attribute("eval.gate_pass", bool(score >= 0.80))',
    "",
    "        provider.force_flush()",
    '        print(f"[OK] Logged eval run ({score:.2f}) to Arize Phoenix at {endpoint}")',
    "        return True",
    "    except Exception as exc:",
    '        print(f"[SKIP] Arize Phoenix unreachable at {endpoint}: {exc}")',
    "        return False",
    "",
]
(labs_dir / "phoenix_logger.py").write_text("\n".join(phoenix_lines), encoding="utf-8")
print("[OK] Step 1a: Created labs/phoenix_logger.py")

# 1b. Wire Arize Phoenix cell into phase5_multi_agent_evals.ipynb
p5_path = nb_dir / "phase5_multi_agent_evals.ipynb"
if p5_path.exists():
    nb = nbformat.read(p5_path, as_version=4)
    already_wired = any("log_eval_run" in c.source for c in nb.cells if c.cell_type == "code")
    if not already_wired:
        cell_src = "\n".join([
            "# Optional: log golden eval regression gate to Arize Phoenix (:6008)",
            "from labs.phoenix_logger import log_eval_run",
            "",
            "eval_records = [",
            "    {",
            '        "id": c["id"],',
            '        "ok": (c["expected_policy"] in concierge_route(c["question"]))',
            '        and (c["must_contain"].lower() in concierge_route(c["question"]).lower()),',
            "    }",
            "    for c in EVAL_CASES",
            "]",
            'log_eval_run("shopeasy-phase5-golden", eval_records, score)',
        ])
        nb.cells.append(nbformat.v4.new_code_cell(cell_src))
        nbformat.write(nb, p5_path)
        print("[OK] Step 1b: Wired Arize Phoenix cell into phase5_multi_agent_evals.ipynb")
    else:
        print("[SKIP] Step 1b: phase5_multi_agent_evals.ipynb already references log_eval_run")
else:
    print(f"[SKIP] Step 1b: {p5_path} not found")

# 2. Normalize all notebooks to add missing cell IDs
normalized_count = 0
if nb_dir.exists():
    for nb_file in sorted(nb_dir.glob("*.ipynb")):
        nb = nbformat.read(nb_file, as_version=4)
        _, nb_norm = normalize(nb, version=4, version_minor=5)
        nbformat.write(nb_norm, nb_file)
        normalized_count += 1
print(f"[OK] Step 2: Normalized cell IDs across {normalized_count} notebook(s)")

# 3. Write finalized README.md
readme_lines = [
    "# ShopEasy GenAI 201 - 5-Phase Progressive Workshop",
    "",
    "Aligned with the **EAMS** 5-day, 5-phase reference architecture using the **ShopEasy (Order & Payment Service)** domain, **Jupyter Notebooks + `labs/` adapters**, and **Rancher Desktop (`dockerd`)** on Windows 11.",
    "",
    "## Architecture Overview",
    "",
    "| Phase | Artifact | Focus |",
    "| :--- | :--- | :--- |",
    "| **Foundation** | `docs/ARCHITECTURE_SPEC.md`, `data/seed/shopeasy_seed.json`, `labs/model_loader.py`, `labs/seed_loader.py` | Unified LLM loader (Ollama default, optional Bodhi Auth V3 behind `ENABLE_BODHI_GATEWAY=false`) & single synthetic seed. |",
    "| **Phase 2** | `docker-compose.phase2.yml`, `scripts/seed_phase2_stores.py` | **Neo4j 5.26** (`bolt://127.0.0.1:7687`, UI `:7474`) & **Milvus 2.5.4** (`127.0.0.1:19530`, health `:9091`). |",
    "| **Phase 3** | `labs/guardrails.py`, `notebooks_beginner/01_shopeasy_implementations/phase3_mcp_guardrails.ipynb` | 3-layer guardrails (Input PII/PAN masking, Tool RBAC allowlist & write cap, Output secret stripping) + simulated MCP tools. |",
    "| **Phase 4** | `notebooks_beginner/01_shopeasy_implementations/phase4_refund_workflow.ipynb` | LangGraph `StateGraph` with **3 HITL `interrupt()` pauses** and parallel `Send` fan-out (`update_ledger` + `notify_warehouse`). |",
    "| **Phase 5** | `labs/phoenix_logger.py`, `notebooks_beginner/01_shopeasy_implementations/phase5_multi_agent_evals.ipynb` | Multi-agent `Concierge` router, golden-eval regression gate (`>= 0.80`), and optional **Arize Phoenix (`:6008`)** trace logging. |",
    "",
    "## Quickstart (Windows 11 + PowerShell)",
    "",
    "```powershell",
    "# 1. Environment config (default: local Ollama, Bodhi gateway disabled)",
    "Copy-Item .\\.env.example .\\.env",
    "",
    "# 2. Start Phase 2 containers (Rancher Desktop)",
    "docker compose -f docker-compose.phase2.yml up -d",
    "docker compose -f docker-compose.phase2.yml ps",
    "",
    "# 3. Seed Neo4j and Milvus from shopeasy_seed.json",
    ".\\.venv\\Scripts\\python.exe scripts/seed_phase2_stores.py",
    "",
    "# 4. Run Phase 3-5 notebooks headlessly",
    ".\\.venv\\Scripts\\python.exe -m jupyter nbconvert --to notebook --execute --inplace `",
    "  notebooks_beginner/01_shopeasy_implementations/phase3_mcp_guardrails.ipynb `",
    "  notebooks_beginner/01_shopeasy_implementations/phase4_refund_workflow.ipynb `",
    "  notebooks_beginner/01_shopeasy_implementations/phase5_multi_agent_evals.ipynb",
    "```",
    "",
    "## Optional Feature Flags (`.env`)",
    "",
    "- `LLM_PROVIDER=ollama` (default) | `bodhi`",
    "- `ENABLE_BODHI_GATEWAY=false` (default) - set to `true` and supply `BODHI_ACCESS_TOKEN` / `BODHI_APP_TOKEN` only when using the Bodhi Auth V3 gateway.",
    "- `INTEGRATION_MODE=simulate` (default) - deterministic mock responses for MCP tools.",
    "- `PHOENIX_COLLECTOR_ENDPOINT=http://127.0.0.1:6008/v1/traces` - Arize Phoenix OTLP endpoint for Phase 5 evals.",
    "",
]
(root / "README.md").write_text("\n".join(readme_lines), encoding="utf-8")
print("[OK] Step 3: Updated README.md")
