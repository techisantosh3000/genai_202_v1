# ShopEasy GenAI 201 — Aligned Reference Architecture Specification

Aligned with the 5-day, 5-phase progressive **EAMS** workshop reference architecture while keeping **ShopEasy (Order & Payment Service)** as the single domain, **Notebooks + `labs/` adapters** as the delivery format, and **Rancher Desktop (`dockerd` / `docker compose`)** on Windows 11 (`16 GB RAM`) for containerized **Neo4j** and **Milvus** (with zero-container fallbacks built into `labs/`).

## 1. Runtime Footprint (Windows 11 + Rancher Desktop)

| Layer | Default Local (Rancher Desktop) | Zero-Container / Fallback | Port / Endpoint |
| :--- | :--- | :--- | :--- |
| **LLM Inference** | **Ollama** (`qwen2.5-coder:1.5b`, `num_ctx=4096`) | **Bodhi Auth V3 Gateway** (`LLM_PROVIDER=bodhi`) | `127.0.0.1:11434` / Bodhi UAT |
| **Relational / Checkpoints** | **SQLite** (`data/shopeasy.db` + `data/checkpoints.db`) | In-memory SQLite (`:memory:`) | Local file |
| **Vector DB (RAG)** | **Milvus Standalone** (Rancher Desktop `docker compose`) | Qdrant `:memory:` (automatic fallback) | `127.0.0.1:19530` |
| **Graph DB (GraphRAG)** | **Neo4j** (Rancher Desktop `docker compose`) | In-memory graph lookup fallback | Bolt `127.0.0.1:7687` / UI `7474` |
| **Observability & Evals** | **Arize Phoenix** (native Python) | Optional LangSmith / OTLP | `127.0.0.1:6008` |
| **Tool Server (MCP)** | `labs/mcp_server.py` (`streamable-http`) | Simulated mode (`INTEGRATION_MODE=simulate`) | `127.0.0.1:8091/mcp` |
| **Agent-to-Agent (A2A)** | `labs/a2a_server.py` (`/.well-known/agent.json` + JSON-RPC 2.0) | Direct in-process call | `127.0.0.1:8092` |
| **Offline Dev Tutor** | `labs/dev_tutor_ui.py` (Gradio + Ollama) | N/A | `127.0.0.1:7860` |

## 2. Persona Mapping (Role Switch Inside Notebooks)

| EAMS Reference Persona | ShopEasy Persona | Role & Permissions |
| :--- | :--- | :--- |
| Mona (Hiring Manager) | **Priya** (`support_agent`) | Drafts customer tickets and initiates refund workflows. |
| Tariq (Approver) / Sana (Security) | **Rohan** (`refund_manager`) | Approves or rejects refunds `> ₹1,000` and reviews PII redactions. |
| Ivan (IT Admin) | **Vikram** (`ops_lead`) | Triggers final payment settlement and warehouse dispatch. |

## 3. 5-Phase Notebook Progression (Inside `notebooks_beginner/`)

- **`00_getting_started/` (`00a`–`00f`):** Zero-assumption foundations (Python, LangChain, LangGraph, Observability, MCP, A2A).
- **`01_shopeasy_implementations/` (Aligned to Phases 1–5):**
  - **Phase 1 — ShopEasy Core:** Pydantic v2 `RefundRequestDraft`, iterative justification refinement (max 2 retries), SQLite seed & CRUD helpers, `ModelLoader` (Ollama / Bodhi Auth V3).
  - **Phase 2 — Knowledge & Graph RAG:** Policy KB header chunking, Milvus (`19530`) vector search with grounded citations, Neo4j (`7687`) order/payment/policy graph & read-only Text-to-Cypher, SQLite chat memory.
  - **Phase 3 — MCP & 3-Layer Guardrails:** Input guard (prompt injection + 16-digit PAN card masking), Tool-policy guard (role allowlist, max 2 writes/turn), Output guard (secret stripping), MCP `shopeasy_*` / `payment_*` / `warehouse_*` tools (`INTEGRATION_MODE=simulate|live`).
  - **Phase 4 — Stateful Refund Workflow (LangGraph):** `StateGraph` with SQLite checkpointer (`checkpoints.db`), **3 HITL `interrupt()` pauses** (1. Confirm draft -> 2. Manager approval `> ₹1,000` -> 3. Ops settlement), `Send` parallel fan-out (ledger update + warehouse notification), `RetryPolicy`.
  - **Phase 5 — Multi-Agent Concierge & Evals:** `Concierge` router delegating to `KnowledgeAgent`, `RefundWorkflowAgent`, and `PaymentOpsAgent`, `Reviewer` critique loop (max 2 revisions), and golden-dataset regression evals (`>= 0.8` gate) in Arize Phoenix (`:6008`).

## 4. Security & Gateway Authentication (`labs/model_loader.py`)

- **Local Default:** `LLM_PROVIDER=ollama` connects to `http://127.0.0.1:11434` with zero tokens required.
- **Bodhi Auth V3 (Optional):** Set `LLM_PROVIDER=bodhi` in `.env` (git-ignored) and supply both mandatory headers via env vars:
  - `BODHI_ACCESS_TOKEN` -> sent as `Authorization: Bearer <token>`
  - `BODHI_APP_TOKEN` -> sent as `X-App-Authorization: Bearer <token>`
  - `BODHI_BASE_URL` -> defaults to `https://uat.sapientaiproducts.com/api/v1/llm`
  - **No secrets or JWTs are ever hardcoded in source code, notebooks, or documentation.**
