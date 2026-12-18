# `genai_201_v1` — ShopEasy Enterprise AI & Agentic Engineering Hands-On Labs

An enterprise-grade, hands-on training curriculum designed for **Engineers, Tech Leads, Product Owners, and Operations Trainees**. Every lab runs **100% locally on a Windows 11 laptop (`16 GB RAM`)** with zero external cloud or Docker dependencies required—powered by **Ollama (`qwen2.5-coder:1.5b`, `num_ctx=4096`)**, **LangChain + LangGraph**, **Qdrant Vector DB**, **Arize Phoenix (`http://127.0.0.1:6008`)**, **Model Context Protocol (MCP `streamable-http`)**, **Agent-to-Agent (A2A) Protocol**, **Pydantic v2**, and an **Offline Local Ollama Dev Tutor (`http://127.0.0.1:7860`)**.

---

## 1. Two-Track Curriculum Structure

To support both complete beginners and experienced developers, the curriculum is organized into **two progressive tracks** inside `notebooks_beginner/`:

- **Track 1 — `00_getting_started/` (Zero-Domain Technical Foundations):** Six plain-English, step-by-step primers (`00a` through `00f`) covering **Python for AI**, **LangChain**, **LangGraph**, **Observability (Langfuse & Arize Phoenix)**, **MCP**, and **A2A** from **Basic $\rightarrow$ Intermediate $\rightarrow$ Advanced** before introducing any business domain complexity.
- **Track 2 — `01_shopeasy_implementations/` (Enterprise Reference Implementations):** Ten production-patterned labs (`01` through `07`, `09`, `10`, and `99`) plus the **Phase 3–5 EAMS-aligned notebooks** showing how those exact primitives combine to solve **ShopEasy's** real-world e-commerce support, vector retrieval, PII compliance, HITL governance, and multi-agent workflows.

---

## 2. Business Use Case Description: ShopEasy (Order & Payment Service)

**ShopEasy** is a fast-growing Indian e-commerce platform processing thousands of daily customer orders across UPI, Credit/Debit Cards, and Cash-on-Delivery (COD). Currently, ShopEasy's customer support and operations teams face six real-world bottlenecks:

1. **Policy Inconsistency & Hallucinations:** New support agents (and unguided chatbots) accidentally promise 30-day returns on opened electronics or free international shipping when ShopEasy's actual policy allows only 7-day returns on unused items.
2. **Manual Policy Searching:** Store rules for returns, courier fees (`₹49` under `₹999`), damaged replacements, and cancellations are buried in multi-page manuals, making keyword searches slow when customers ask everyday questions like *"Can I get my money back?"*
3. **Zero Audit Visibility & Quality Drift:** When an automated reply goes wrong, operations managers cannot inspect which policy rule was retrieved, measure latency, or run automated regression checks before releasing prompt updates.
4. **Unstructured Ticket Chaos:** Free-text customer emails must be converted into clean, validated database fields (`intent`, `order_id`, `amount_inr`) before downstream systems can act on them.
5. **Revenue Leakage & Payment Mismatches:** Orders with `FAILED` or `PENDING` UPI/card payments must never be dispatched to the warehouse, while `PAID` orders must ship immediately.
6. **Compliance Risks & Departmental Silos:** Customers frequently paste full 16-digit card numbers into support chats (creating PCI/PII exposure), high-value refunds (`> ₹1,000`) require human manager sign-off, and order cancellations require coordination between two separate teams: **Logistics (`OrderAgent`)** and **Finance (`PaymentAgent`)**.

---

## 3. What We Want to Achieve from End-to-End Execution

By executing **Track 1 (`00a`–`00f`)** and **Track 2 (`01`–`99`, plus `phase3`–`phase5`)** from start to finish, trainees master the core frameworks and build a complete, production-patterned enterprise AI architecture—achieving seven concrete outcomes:

1. **Zero-Assumption Framework Fluency (Track 1: `00a`–`00f`):** Understand Python typing/Pydantic/async, LangChain LCEL & tool calling, LangGraph state machines & HITL interrupts, OpenTelemetry/Langfuse/Phoenix tracing, MCP dynamic tool discovery, and A2A JSON-RPC delegation in isolated, domain-free sandboxes.
2. **Zero-Hallucination Policy Answers & Native Tool Binding (Lab 01 & Lab 02):** Prove that a compact, local LLM (`qwen2.5-coder:1.5b`) strictly obeys ShopEasy's written rulebook, binds typed `@tool` functions cleanly, and retrieves the right policy card by *meaning* via Qdrant cosine vector search.
3. **Full Compliance & Audit Traceability (Lab 03 & Lab 10):** Stream OpenTelemetry/OpenInference traces from LangChain and LangGraph runs into **Arize Phoenix (`http://127.0.0.1:6008`)** and automatically score retrieval accuracy and hallucination refusal against a golden test suite.
4. **Deterministic Workflow Routing & Visual Topology (Lab 04):** Follow the **Introduce $\rightarrow$ Define $\rightarrow$ Apply** pedagogy to build, visualize (offline ASCII via `grandalf`), and execute a real **LangGraph** `StateGraph` (`lookup_order` $\rightarrow$ `warehouse_dispatch` / `payment_retry`).
5. **Enterprise PII Guardrails & Interactive Human-in-the-Loop (Lab 05):** Automatically mask 16-digit PAN card numbers (`****-****-****-4444`) before logging, and pause high-value refunds (`> ₹1,000`) via LangGraph `MemorySaver` + `interrupt()` for live interactive `APPROVE / REJECT` operator input.
6. **Plug-and-Play Open Protocols (Labs 06 & 07):** Dynamically discover (`list_tools`) and invoke (`call_tool`) live payment tools over **MCP (`streamable-http` on `127.0.0.1:8091`)**, and delegate cross-department refund tasks from `OrderAgent` to `PaymentAgent` over HTTP JSON-RPC 2.0 using **A2A (`/.well-known/agent.json` + `tasks/send` on `127.0.0.1:8092`)**.
7. **Schema-Validated End-to-End Agent Pipeline (Lab 09 & Lab 99):** Extract strict Pydantic v2 JSON tickets (`CustomerIntentTicket`) from messy customer text and execute the complete unified ShopEasy pipeline in a single capstone workflow.

---

## 4. Course Architecture, Rationale & Engineering Hardening

### Pedagogical Design Principles
1. **Foundations First, Enterprise Domain Second:** Trainees learn syntax, protocols, and state graphs in `00_getting_started/` with zero domain overhead, then apply them to a single cohesive e-commerce domain (`ShopEasy`) across `01_shopeasy_implementations/`.
2. **Introduce $\rightarrow$ Define $\rightarrow$ Apply Cadence:** Every notebook introduces the concept and mental model first, defines each building block in small isolated cells (`TypedDict` state $\rightarrow$ `@tool` & node functions $\rightarrow$ routing rules), and finally compiles and applies the workflow to live payloads.
3. **Idiomatic Official-SDK Code Directly in Cells:** Trainees see real `ChatOllama`, `@tool`, `.bind_tools()`, `StateGraph`, `MemorySaver`, `interrupt()`, `QdrantClient`, `PointStruct`, `ClientSession`, `AgentCard`, and `BaseModel` constructs directly inside the notebook cells—matching official framework documentation.
4. **Locked-Down Portal + Offline Local Dev Tutor (`localrun.ps1`):** Launching via `localrun.ps1` roots JupyterLab at `notebooks_beginner/` (hiding internal `labs/*.py` infrastructure files from trainees) and launches the **Offline Local Dev Tutor (`http://127.0.0.1:7860`)** so trainees can ask questions to *any* locally installed Ollama model.

### Real-World Failure Points Hardened in This Repository
- **1.5B Model Schema Drift (`Lab 09` & `Lab 99`):** Compact local models frequently wrap JSON in ` ```json ` fences or drift from strict tool schemas. `labs/evaluation.py` enforces Ollama's native grammar-constrained `format="json"` mode, strips markdown fences via `sanitize_json_response()`, and catches Pydantic `ValidationError` cleanly.
- **Windows / Jupyter MCP Pipe & Event-Loop Stability (`00e`, `Lab 06` & `Lab 99`):** Standard `stdio` MCP subprocesses typically fail inside Windows `ipykernel` due to `OutStream.fileno()` and `ProactorEventLoop` pipe closures, and `asyncio.run()` fails inside Jupyter's active Tornado loop. `labs/mcp_server.py` runs a real MCP server (`MCPServer` on `mcp>=2.0`, `FastMCP` on `mcp<2.0`) over **`streamable-http` (`http://127.0.0.1:8091/mcp`)**, and `labs/config.py` (`run_coroutine_in_jupyter()`) executes async sessions safely on a dedicated worker thread.
- **Qdrant Windows Storage Resilience (`Lab 02`, `03`, `10`, `99`):** If a Windows/Rancher bind-mounted Qdrant container returns an HTTP `500` segment tracker error during collection recreation, `create_qdrant_policy_client()` in `labs/vector_store.py` automatically falls back to `QdrantClient(":memory:")`.
- **Offline / Firewall Graph Rendering (`00c` & `Lab 04`):** Because `draw_mermaid_png()` relies on external `mermaid.ink`, `requirements.txt` includes `grandalf` so `get_graph().draw_ascii()` renders compiled `StateGraph` topologies locally with zero internet access.

---

## 5. High-Level Design (HLD) & Low-Level Design (LLD)

### 5.1 High-Level Design (HLD) — System Architecture

```text
+---------------------------------------------------------------------------------------------------+
|         TRAINEE WORKSPACE (JupyterLab at notebooks_beginner/ OR VS Code Integrated Notebooks)     |
|  Track 1: 00_getting_started/ (00a-00f)  |  Track 2: 01_shopeasy_implementations/ (01-99, P3-P5)  |
+-------------------------------------------------+-------------------------------------------------+
                                                  |
                                                  v
+---------------------------------------------------------------------------------------------------+
|             MODULAR DOMAIN INFRASTRUCTURE ADAPTERS (labs/ — Javadoc-Style Documented)             |
|  +--------------------+  +--------------------+  +--------------------+  +---------------------+  |
|  | labs/config.py     |  | labs/vector_store  |  | labs/telemetry.py  |  | labs/dev_tutor_ui   |  |
|  | Ports & AsyncSafe  |  | Qdrant + :memory:  |  | Phoenix OTLP Reg.  |  | Ollama Tutor :7860  |  |
|  +--------------------+  +--------------------+  +--------------------+  +---------------------+  |
|  +--------------------+  +--------------------+  +--------------------+  +---------------------+  |
|  | labs/mcp_server.py |  | labs/a2a_server.py |  | labs/evaluation.py |  | labs/model_loader   |  |
|  | MCP 2.x/1.x :8091  |  | A2A JSON-RPC :8092 |  | Golden Evals & JSON|  | Ollama / Bodhi Flag |  |
|  +--------------------+  +--------------------+  +--------------------+  +---------------------+  |
|  +--------------------+  +--------------------+  +--------------------+                           |
|  | labs/seed_loader   |  | labs/guardrails.py |  | labs/phoenix_logger|                           |
|  | Unified Seed JSON  |  | 3-Layer Safety     |  | Eval OTLP Logger   |                           |
|  +--------------------+  +--------------------+  +--------------------+                           |
+------------------+------------------------------+-------------------------------+-----------------+
                   |                              |                               |
                   v                              v                               v
+----------------------------------+  +------------------------+  +---------------------------------+
|      LOCAL INFERENCE ENGINE      |  |   VECTOR / GRAPH DBs   |  |    OBSERVABILITY & EVALS        |
|  Ollama (127.0.0.1:11434)        |  | Qdrant (6333 / Memory) |  | Arize Phoenix (127.0.0.1:6008)  |
|  LangChain ChatOllama            |  | Neo4j (7687) [Phase 2] |  | OpenInference OTLP Traces &     |
|  qwen2.5-coder:1.5b (ctx=4096)   |  | Milvus (19530)[Phase 2]|  | Golden Dataset Pass/Fail Evals  |
+----------------------------------+  +------------------------+  +---------------------------------+
```

### 5.2 Low-Level Design (LLD) — Module Contracts, Ports & Sequence Flow

#### A. Service Port & Component Matrix
| Component | Module / Process | Bind Address & Port | Protocol / Transport | Primary Responsibility |
| :--- | :--- | :--- | :--- | :--- |
| **Ollama LLM Engine** | `ollama serve` | `127.0.0.1:11434` | HTTP REST (`/api/chat`, `/api/tags`) | Local LLM inference (`qwen2.5-coder:1.5b`, `num_ctx=4096`, `format="json"`). |
| **JupyterLab Workspace** | `jupyter lab` | `127.0.0.1:8888` | HTTP / WebSocket | Serves `notebooks_beginner/` as root so `labs/` stays hidden from trainees. |
| **Offline Dev Tutor** | `labs/dev_tutor_ui.py` | `127.0.0.1:7860` | HTTP (Gradio UI) | Queries Ollama `/api/tags` to populate local models and streams answers offline. |
| **Arize Phoenix Server** | `phoenix.server.main` | `127.0.0.1:6008` | HTTP UI + OTLP (`/v1/traces`) | Collects OpenTelemetry spans, token latency, retrieved docs, and eval scores. |
| **Qdrant Vector Store** | `labs/vector_store.py` | `:memory:` (or `127.0.0.1:6333`) | Embedded / HTTP REST | Stores 64-d L2-normalized cosine vectors (`PointStruct`) for ShopEasy policy cards. |
| **Neo4j Graph DB (Phase 2)** | `docker-compose.phase2.yml` | `127.0.0.1:7687` (UI `:7474`) | Bolt / HTTP | Stores `Persona`, `Policy`, `Order`, and `RefundRequest` graph relationships. |
| **Milvus Vector DB (Phase 2)** | `docker-compose.phase2.yml` | `127.0.0.1:19530` (Health `:9091`) | gRPC / HTTP | Stores `shopeasy_policy_chunks` (`all-MiniLM-L6-v2` cosine embeddings). |
| **Payment MCP Server** | `labs/mcp_server.py` | `127.0.0.1:8091` | MCP `streamable-http` (`/mcp`) | Exposes `check_payment(order_id)` and `issue_refund(order_id, amount_inr)` tools. |
| **Payment A2A Server** | `labs/a2a_server.py` | `127.0.0.1:8092` | HTTP (`/.well-known/agent.json` + JSON-RPC 2.0) | Publishes `PaymentAgent` capability card and executes delegated `tasks/send` requests. |

#### B. Modular `labs/` Package LLD Specification
1. **`labs/config.py`:** Defines shared constants (`OLLAMA_BASE_URL`, `PHOENIX_UI_URL`, `MCP_ENDPOINT_URL`, `A2A_ENDPOINT_URL`, `DEV_TUTOR_URL`, `SHOPEASY_SEED_PATH`), `is_local_port_open(host, port)`, and `run_coroutine_in_jupyter(coroutine)` (isolating `asyncio.run()` in a `ThreadPoolExecutor(max_workers=1)` to avoid Tornado loop collisions).
2. **`labs/model_loader.py`:** Implements `load_chat_model()` defaulting to local Ollama (`qwen2.5-coder:1.5b`) with an optional Bodhi Auth V3 provider guarded by `ENABLE_BODHI_GATEWAY=false`.
3. **`labs/seed_loader.py`:** Implements cached readers (`load_seed()`, `get_personas()`, `get_policies()`, `get_orders()`, `get_refund_requests()`, `get_golden_eval_cases()`) over `data/seed/shopeasy_seed.json`.
4. **`labs/vector_store.py`:** Implements `compute_semantic_embedding(text, dimensions=64)` (SHA-256 deterministic feature hashing with ShopEasy domain synonym canonicalization), `create_qdrant_policy_client(collection_name)` (auto-fallback to `:memory:`), `build_policy_points(handbook_text)`, and `search_policy_records(client, query_text, collection_name, top_k)`.
5. **`labs/telemetry.py`:** Implements `initialize_phoenix_tracer(project_name)` with an idempotent `_TELEMETRY_INITIALIZED` guard so re-running notebook cells avoids registering duplicate OpenTelemetry `TracerProvider` instances.
6. **`labs/guardrails.py`:** Implements 3-layer safety: `input_guard()` (length cap, prompt injection block, PAN/email/secret masking), `tool_policy_guard()` (RBAC allowlist & max 2 writes/turn), and `output_guard()` (secret/PAN stripping).
7. **`labs/mcp_server.py`:** Implements `start_local_mcp_payment_server()` (daemon thread running `MCPServer` on `mcp>=2.0` or `FastMCP` on `mcp<2.0` over `streamable-http`), `open_mcp_streamable_client(server_url)`, and `invoke_mcp_tool_sync(tool_name, arguments)`.
8. **`labs/a2a_server.py`:** Implements `start_local_a2a_agent_server(agent_card)` using `ThreadingHTTPServer` on `127.0.0.1:8092`, handling `GET /.well-known/agent.json` for skill discovery and `POST /` for JSON-RPC 2.0 `tasks/send` validation (returning JSON-RPC `-32601` if an unadvertised skill is requested).
9. **`labs/evaluation.py`:** Implements `sanitize_json_response(raw_model_output)` (strips ` ```json ` fences) and `run_golden_evaluation_benchmark(golden_cases, handbook_text, model_name)` (logs per-case `eval.test_id`, `eval.passed`, and `output.value` attributes to Arize Phoenix).
10. **`labs/phoenix_logger.py`:** Implements `log_eval_run(dataset_name, results, score)` to send Phase 5 golden-eval metrics to Arize Phoenix (`http://127.0.0.1:6008/v1/traces`) with graceful offline fallback.
11. **`labs/dev_tutor_ui.py`:** Implements `fetch_installed_ollama_models()`, `query_local_ollama_tutor(...)` (streaming token responses from `/api/chat`), and `launch_tutor_app()` on `127.0.0.1:7860`.

#### C. End-to-End Capstone Sequence Flow (`Lab 99`)

```text
[1. Raw Customer Message]
   "Hello ShopEasy, my monitor for Order ORD-209 arrived cracked. I paid Rs. 3500 using card 5105-1051-0510-8812."
          │
          ▼
[2. Stage 1 — PII Card Masking (Regex Guardrail)]
   Scrubs 16-digit PAN card number -> "****-****-****-8812" before any LLM or telemetry span sees it
          │
          ▼
[3. Stage 2 — Structured JSON Triage (Lab 09: ChatOllama format="json" + Pydantic v2)]
   Extracts validated `CapstoneTicket(intent="REFUND", order_id="ORD-209", amount_inr=3500)`
          │
          ▼
[4. Stage 3 — Semantic Policy Retrieval (Lab 02: Qdrant query_points)]
   Matches ticket against indexed ShopEasy Policy Cards via 64-d Cosine Similarity
          │
          ▼
[5. Stage 4 — Live Payment Tool Check (Lab 06: MCP ClientSession -> 127.0.0.1:8091/mcp)]
   Invokes `check_payment({"order_id": "ORD-209"})` -> "Order ORD-209 -> Status: PAID, Amount: Rs. 3500"
          │
          ▼
[6. Stage 5 — LangGraph Interactive HITL Approval (Lab 04 & Lab 05: MemorySaver + interrupt())]
   Refund Rs. 3,500 > Rs. 1,000 limit -> Graph pauses at `interrupt()` & prompts Manager via `input()`
   Manager types `APPROVE` -> Resumes via `Command(resume="APPROVE")` -> "MANAGER_APPROVED Rs. 3500"
          │
          ▼
[7. Telemetry & Compliance Audit (Lab 03 & Lab 10: Arize Phoenix -> http://127.0.0.1:6008)]
   Streams root span `ShopEasy_Capstone_EndToEnd`, latency, retrieved policy card, and final decision
```

---

## 6. Complete Folder & File Summary (With Purpose of Every Folder & File)

```text
genai_201_v1/                                          # Repository root: complete ShopEasy GenAI 201 workshop
├── README.md                                          # Master curriculum guide, HLD/LLD, setup, VS Code & cell reference
├── .env.example                                       # Environment template (LLM_PROVIDER, ENABLE_BODHI_GATEWAY, DB ports)
├── pyproject.toml                                     # Editable package config (`labs`) for clean imports without sys.path hacks
├── requirements.txt                                   # Pinned Python 3.11 dependencies (JupyterLab, Gradio, Qdrant, LangGraph, Phoenix, MCP)
├── localrun.ps1                                       # One-command Windows 11 bootstrapper & training portal launcher
├── docker-compose.phase2.yml                          # Rancher Desktop compose stack for Neo4j 5.26 (:7687) & Milvus 2.5.4 (:19530)
├── data/                                              # Local datasets, seed JSON files, and runtime SQLite checkpoints
│   └── seed/                                          # Canonical synthetic seed data directory
│       └── shopeasy_seed.json                         # Single synthetic seed (personas, policies, orders, refund_requests, golden_eval_cases)
├── docs/                                              # Architecture & curriculum specification documents
│   └── ARCHITECTURE_SPEC.md                           # 5-phase aligned EAMS/ShopEasy architecture specification
├── scripts/                                           # Utility & one-shot operational automation scripts
│   ├── append_readme_agy.py                           # Appends Google Antigravity CLI customization documentation to README.md
│   ├── seed_phase2_stores.py                          # Idempotent loader seeding shopeasy_seed.json into Neo4j & Milvus
│   └── finalize_steps_123.py                          # Utility script normalizing notebook IDs, wiring Phoenix logger, updating README
├── mcp_server/                                        # Standalone MCP server module directory
├── labs/                                              # Modular, Javadoc-documented infrastructure adapters (hidden in JupyterLab UI)
│   ├── __init__.py                                    # Package overview docstring exporting shared ShopEasy adapter modules
│   ├── config.py                                      # Service URLs, .env loader, SHOPEASY_SEED_PATH, port probes & async runner
│   ├── model_loader.py                                # Dual-mode LLM loader (Ollama default; Bodhi Auth V3 gated by feature flag)
│   ├── seed_loader.py                                 # Cached helper exposing get_personas/policies/orders/refund_requests/golden_eval_cases
│   ├── vector_store.py                                # Qdrant client (with :memory: fallback), synonym embeddings & policy search
│   ├── telemetry.py                                   # Idempotent Arize Phoenix OpenTelemetry/OpenInference registration
│   ├── guardrails.py                                  # 3-layer safety guardrails (Input PII/PAN masking, Tool RBAC, Output stripping)
│   ├── mcp_server.py                                  # Local MCP 2.x/1.x streamable-http server (`127.0.0.1:8091/mcp`)
│   ├── a2a_server.py                                  # Local A2A HTTP server (`/.well-known/agent.json` + JSON-RPC 2.0 on `:8092`)
│   ├── evaluation.py                                  # JSON fence sanitizer & automated golden-dataset Phoenix benchmark runner
│   ├── phoenix_logger.py                              # Optional Phase 5 Arize Phoenix (:6008) eval-gate span logger with offline fallback
│   ├── dev_tutor_ui.py                                # Offline Gradio Developer Tutor querying local Ollama `/api/tags` (`:7860`)
│   ├── cli_runner.py                                  # Subprocess wrapper for non-interactive Google Antigravity CLI (`agy`) execution
│   ├── shopeasy_helpers.py                            # Legacy Labs 01-08 compatibility facade delegating to modular `labs/` adapters
│   └── shopeasy_advanced.py                           # Legacy Labs 09-99 compatibility facade delegating to `labs/evaluation.py`
└── notebooks_beginner/                                # Clean trainee workspace (JupyterLab root directory)
    ├── 00_getting_started/                            # Track 1: Zero-Domain Technical Foundations (Basic -> Advanced)
    │   ├── 00a_python_essentials_for_ai.ipynb         # Types/JSON -> Pydantic v2 & Generators -> Asyncio & Loop Isolation
    │   ├── 00b_langchain_basics.ipynb                 # ChatOllama & Messages -> LCEL & JSON Mode -> @tool & ToolMessage Loop
    │   ├── 00c_langgraph_basics.ipynb                 # Linear StateGraph -> Conditional Routing & Reducers -> MemorySaver & interrupt()
    │   ├── 00d_observability_langfuse_phoenix.ipynb   # OpenTelemetry Spans -> Nested Traces -> Eval Scores & Langfuse SDK Pattern
    │   ├── 00e_mcp_protocol_basics.ipynb              # Local MCP Server -> ClientSession list_tools/call_tool -> LangChain Tool Bridge
    │   └── 00f_a2a_protocol_basics.ipynb              # AgentCard Discovery -> JSON-RPC 2.0 tasks/send -> Pre-Flight Skill Guard & -32601
    └── 01_shopeasy_implementations/                   # Track 2: Enterprise ShopEasy Reference Implementations
        ├── 01_prompts_and_grounding.ipynb             # Lab 01: Rulebook grounding vs. hallucination & @tool binding
        ├── 02_chunking_and_vector_db.ipynb            # Lab 02: Policy card PointStruct upsert & Qdrant semantic search
        ├── 03_observability_arize_phoenix.ipynb       # Lab 03: Live OpenTelemetry spans & compliance audit trails
        ├── 04_langchain_langgraph_and_tools.ipynb     # Lab 04: Reverse-pedagogy LangGraph (State -> Nodes -> Edges -> Apply)
        ├── 05_guardrails_and_human_approval.ipynb     # Lab 05: 16-digit PAN card masking & interactive HITL interrupt()
        ├── 06_mcp_tool_integration.ipynb              # Lab 06: Live MCP ClientSession discovery & tool execution
        ├── 07_a2a_protocol_config.ipynb               # Lab 07: Live HTTP AgentCard discovery & JSON-RPC 2.0 task delegation
        ├── 09_structured_outputs_pydantic.ipynb       # Lab 09: Schema-enforced JSON extraction with Ollama + Pydantic v2
        ├── 10_automated_evals_phoenix.ipynb           # Lab 10: Automated golden dataset evaluation & Phoenix quality scoring
        ├── phase3_mcp_guardrails.ipynb                # Phase 3: 3-layer guardrails tested against simulated ShopEasy MCP tools
        ├── phase4_refund_workflow.ipynb               # Phase 4: LangGraph 3-pause HITL refund workflow & parallel Send fan-out
        ├── phase5_multi_agent_evals.ipynb             # Phase 5: Multi-agent Concierge router, golden-eval gate (>=0.80) & Phoenix logging
        └── 99_shopeasy_capstone_agent.ipynb           # Lab 99: End-to-end production-patterned ShopEasy agent pipeline
```

---

## 7. Fresh Machine Setup & One-Command Launch (Windows 11)

Assume your Windows 11 workstation is a **brand-new machine** with no Python, Git, Ollama, or Docker pre-installed. Follow these steps in order:

### Step 1: Install Python 3.11 (Mandatory)
> **Terminal to Use:** Open a **New PowerShell** window (`Win + X` $\rightarrow$ **Terminal** or **Windows PowerShell**).

```powershell
winget install -e --id Python.Python.3.11
```
**Close that PowerShell window** and open a **New PowerShell** window so Windows refreshes `PATH`, then verify:
```powershell
py -3.11 --version
```

### Step 2: Install Ollama & Pull the Local Model (`qwen2.5-coder:1.5b`)
> **Terminal to Use:** In your **Current PowerShell** window, install Ollama:

```powershell
irm https://ollama.com/install.ps1 | iex
```
*(Alternative via `winget`: `winget install -e --id Ollama.Ollama`)*

**Close that PowerShell window** and open a **New PowerShell** window so `ollama` is recognized on `PATH`, then pull the lightweight curriculum model (~1.0 GB download):
```powershell
ollama --version
ollama pull qwen2.5-coder:1.5b
ollama list
```

### Step 3: Launch the Training Portal (`.\localrun.ps1`)
> **Terminal to Use:** Open a **New PowerShell** window and navigate (`cd`) into the extracted `genai_201_v1` repository folder (wherever you saved it on disk):

```powershell
cd <path-to-your-extracted-folder>\genai_201_v1
Set-ExecutionPolicy -Scope Process -ExecutionPolicy Bypass
.\localrun.ps1
```

#### What `.\localrun.ps1` Automates for You
1. Creates `.venv`, installs `requirements.txt`, and installs `labs` in editable mode (`pip install --no-deps -e .`).
2. Verifies Ollama is running on `http://127.0.0.1:11434` (starting `ollama serve` automatically if stopped).
3. Starts **Arize Phoenix (`http://127.0.0.1:6008`)** and the **Offline Local Dev Tutor (`http://127.0.0.1:7860`)** in the background.
4. Opens **JupyterLab (`http://127.0.0.1:8888/lab`)** rooted directly inside `notebooks_beginner/` so trainees see both `00_getting_started/` and `01_shopeasy_implementations/` while `labs/*.py` stays hidden.

*(Note: **No Docker or Rancher Desktop is required** for Track 1 & Track 2 core labs. Qdrant runs automatically in embedded `:memory:` mode unless an external Qdrant instance is listening on port `6333`. Docker/Rancher Desktop is only needed if running the optional Phase 2 Neo4j + Milvus stack in Section 11.)*

---

## 8. Configuring Python Interpreter & Jupyter Notebooks in VS Code

If you prefer editing and executing the notebooks directly inside **Visual Studio Code** (while keeping `localrun.ps1` running in the background for Phoenix on `:6008` and Dev Tutor on `:7860`), complete these six steps once inside your `genai_201_v1` folder:

### Step 1: Install Required VS Code Extensions
Open your `genai_201_v1` folder in VS Code (`code .` from PowerShell) and install these two official Microsoft extensions from the **Extensions** view (`Ctrl+Shift+X`):
- **Python** (`ms-python.python`) — provides interpreter discovery, IntelliSense, linting, and debugging.
- **Jupyter** (`ms-toolsai.jupyter`) — enables native `.ipynb` execution, variable inspection, and kernel selection.

### Step 2: Verify or Create `.venv` & Editable Package
Open the VS Code integrated terminal (``Ctrl+` ``) in your repository root. If you already ran `.\localrun.ps1`, `.venv` is ready; otherwise create and populate it:
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install --upgrade pip
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m pip install --no-deps -e .
```

### Step 3: Register the `.venv` Jupyter Kernel (`ipykernel`)
Install `ipykernel` inside `.venv` and register it under a recognizable kernel display name:
```powershell
.\.venv\Scripts\python.exe -m pip install ipykernel
.\.venv\Scripts\python.exe -m ipykernel install --user --name=genai_201_v1 --display-name="Python 3.11 (genai_201_v1)"
```
- **Verification:** Run `.\.venv\Scripts\jupyter.exe kernelspec list` in the terminal and confirm `genai_201_v1` appears in the list pointing to `.venv\share\jupyter\kernels\genai_201_v1`.

### Step 4: Select the Workspace Python Interpreter (`.venv`)
1. Press **`Ctrl+Shift+P`** to open the VS Code Command Palette.
2. Type and select **`Python: Select Interpreter`**.
3. Choose **`Python 3.11.x ('.venv': venv)`** (`.\.venv\Scripts\python.exe`).
  - *If `.venv` is not listed:* Click **Enter interpreter path...** $\rightarrow$ **Find...**, browse to `.venv\Scripts\python.exe` inside your repository folder, and select it.
4. *(Optional)* Add a `.vscode/settings.json` file at the repository root so VS Code automatically binds `.venv` for every trainee:
   ```json
   {
     "python.defaultInterpreterPath": "${workspaceFolder}\\.venv\\Scripts\\python.exe",
     "python.terminal.activateEnvironment": true,
     "jupyter.kernels.filter": []
   }
   ```
- **Verification:** Confirm the bottom-right status bar in VS Code displays `3.11.x ('.venv': venv)`.

### Step 5: Attach the Kernel Inside Any `.ipynb` Notebook
1. Open any notebook under `notebooks_beginner\00_getting_started\` or `notebooks_beginner\01_shopeasy_implementations\`.
2. Click **`Select Kernel`** in the top-right corner of the notebook editor.
3. Choose **`Python Environments...`** $\rightarrow$ **`Python 3.11 (genai_201_v1)`** (or select it under **`Jupyter Kernel...`**).
4. Run a quick verification cell to confirm the active Python binary and editable `labs` package path:
   ```python
   import sys
   import labs

   print("Active Python:", sys.executable)
   print("Labs package :", labs.__file__)
   ```

### Step 6: VS Code Notebook Troubleshooting
| Symptom | Root Cause | Resolution |
| :--- | :--- | :--- |
| **`Running cells requires 'ipykernel'`** | `ipykernel` is missing or corrupted inside `.venv`. | Run `.\.venv\Scripts\python.exe -m pip install -U --force-reinstall ipykernel` and click **Restart** on the notebook toolbar. |
| **`ModuleNotFoundError: No module named 'labs'`** | Notebook kernel is bound to global Python instead of `.venv`, or editable install was skipped. | Switch kernel to **`Python 3.11 (genai_201_v1)`**, run `.\.venv\Scripts\python.exe -m pip install --no-deps -e .`, and restart the kernel. |
| **`.venv` missing from `Select Interpreter`** | VS Code cached an old interpreter list or `.venv` was copied from another folder. | Run **`Python: Clear Cache and Reload Window`** from `Ctrl+Shift+P`, or delete and recreate `.venv` in the current folder. |
| **PowerShell script execution blocked (`PSSecurityException`)** | Windows execution policy blocks `Activate.ps1` in the VS Code terminal. | Run `Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned` once in PowerShell. |

---

## 9. Notebook-by-Notebook Execution Reference

### Track 1: `notebooks_beginner/00_getting_started/` (Zero-Domain Foundations)

| Notebook | Level 1 (Basic) | Level 2 (Intermediate) | Level 3 (Advanced) |
| :--- | :--- | :--- | :--- |
| **`00a_python_essentials_for_ai.ipynb`** | Variables, `dict`, type hints, and `json.loads` / `json.dumps` | Strict **Pydantic v2 `BaseModel`** validation & `yield` streaming generators | **`async` / `await`**, `asyncio.gather()`, and `run_coroutine_in_jupyter()` thread isolation |
| **`00b_langchain_basics.ipynb`** | `ChatOllama` setup + `SystemMessage` / `HumanMessage` / `AIMessage` | **LCEL (`prompt \| llm \| parser`)**, live `.stream()`, and `format="json"` mode | **`@tool`**, `.bind_tools()`, `AIMessage.tool_calls`, and `ToolMessage` execution loop |
| **`00c_langgraph_basics.ipynb`** | Linear `StateGraph` (`START -> Node -> END`) + `TypedDict` state | `add_conditional_edges()`, `Annotated[list, operator.add]` reducers, and offline ASCII graph (`grandalf`) | **`MemorySaver`** checkpointer, `thread_id`, and Human-in-the-Loop **`interrupt()` + `Command(resume=...)`** |
| **`00d_observability_langfuse_phoenix.ipynb`** | OpenTelemetry `Trace` & `Span` basics on Arize Phoenix (`:6008`) | Nested parent/child spans (`lookup` $\rightarrow$ `generation`) with custom attributes | Automated pass/fail eval attributes + **Langfuse (`@observe` / `CallbackHandler`)** reference pattern |
| **`00e_mcp_protocol_basics.ipynb`** | Starting local MCP `streamable-http` server on `127.0.0.1:8091/mcp` | Dynamic schema discovery (`await session.list_tools()`) & remote `await session.call_tool()` | Graceful missing-record handling & wrapping MCP tools into LangChain `StructuredTool` |
| **`00f_a2a_protocol_basics.ipynb`** | Publishing & fetching `AgentCard` via `GET /.well-known/agent.json` | Sending JSON-RPC 2.0 `tasks/send` delegation requests over HTTP `POST` | Pre-flight skill verification & handling JSON-RPC `-32601` (Skill Not Found) errors |

---

### Track 2: `notebooks_beginner/01_shopeasy_implementations/` (ShopEasy Domain Labs)

#### Lab 01: `01_prompts_and_grounding.ipynb` — Prompts, Grounding & Tool Binding
| Step / Cell | Action Performed | What We Want to Achieve by Executing This Cell |
| :--- | :--- | :--- |
| **Cell 1 (Define)** | Defines `SHOPEASY_RULEBOOK`, `@tool def lookup_order_record()`, and `ChatOllama` / `load_chat_model()` | Initializes the local LLM (`qwen2.5-coder:1.5b`, `num_ctx=4096`) and defines a typed LangChain tool with Javadoc-style docstrings. |
| **Cell 2 (Apply)** | Invokes grounded `SystemMessage` + `HumanMessage` and `.bind_tools([lookup_order_record])` | Verifies that the AI answers return-window rules accurately, refuses out-of-scope Dubai shipping questions, and emits structured `AIMessage.tool_calls` for `ORD-101`. |

#### Lab 02: `02_chunking_and_vector_db.ipynb` — Chunking & Vector DB (Qdrant)
| Step / Cell | Action Performed | What We Want to Achieve by Executing This Cell |
| :--- | :--- | :--- |
| **Cell 1 (Define)** | Calls `create_qdrant_policy_client()` and upserts `PointStruct` policy cards | Initializes a 64-dimensional cosine collection in Qdrant and indexes the 4 ShopEasy policy index cards (`CARD-01` to `CARD-04`). |
| **Cell 2 (Apply)** | Calls `qdrant.query_points(...)` with `"can I get my money back?"` | Demonstrates semantic intent retrieval—matching *"money back"* to `CARD-01 (Refund Policy)` despite zero overlapping keywords. |

#### Lab 03: `03_observability_arize_phoenix.ipynb` — Telemetry & Audit Logs
| Step / Cell | Action Performed | What We Want to Achieve by Executing This Cell |
| :--- | :--- | :--- |
| **Cell 1 (Define)** | Calls `initialize_phoenix_tracer()` and indexes `shopeasy_audit_policies` | Registers OpenTelemetry/OpenInference instrumentation targeting `http://127.0.0.1:6008/v1/traces`. |
| **Cell 2 (Apply)** | Runs `handle_audited_customer_ticket("ORD-501", ...)` inside `tracer.start_as_current_span()` | Captures Qdrant policy retrieval + grounded LLM generation in a named OpenTelemetry span with custom `shopeasy.order_id` and `shopeasy.retrieved_card` attributes. |

#### Lab 04: `04_langchain_langgraph_and_tools.ipynb` — Reverse-Pedagogy LangGraph Workflows
| Step / Cell | Action Performed | What We Want to Achieve by Executing This Cell |
| :--- | :--- | :--- |
| **Cell 1 (Define State)** | Defines `class OrderWorkflowState(TypedDict)` | Introduces the explicit data contract (`order_id`, `payment_status`, `item_name`, `action_taken`) flowing through the graph. |
| **Cell 2 (Define Nodes & Edge)** | Defines `@tool fetch_order_payment_status`, worker nodes, and `route_by_payment_status` | Separates order lookup, warehouse dispatch, payment retry, and conditional routing into small, testable functions. |
| **Cell 3 (Apply)** | Compiles `StateGraph`, renders ASCII diagram, and invokes `ORD-101` & `ORD-102` | Proves deterministic routing: `ORD-101` (`PAID`) routes to `warehouse_dispatch`, while `ORD-102` (`FAILED`) routes to `payment_retry`. |

#### Lab 05: `05_guardrails_and_human_approval.ipynb` — Safety & Human-in-the-Loop
| Step / Cell | Action Performed | What We Want to Achieve by Executing This Cell |
| :--- | :--- | :--- |
| **Cell 1 (Define)** | Builds `RefundApprovalState` + `scrub_pii_node` + `governance_gate_node` with `MemorySaver` | Compiles a checkpointed LangGraph workflow capable of masking 16-digit PAN card numbers and pausing mid-execution via `interrupt()`. |
| **Cell 2 (Apply)** | Runs `₹650` (auto-approve) and `₹3,500` (interactive `input()` approval) | Verifies card digits become `****-****-****-4444`, `₹650` auto-approves, and `₹3,500` (`> ₹1,000`) pauses for live manager `APPROVE / REJECT` input. |

#### Lab 06: `06_mcp_tool_integration.ipynb` — MCP Plug-and-Play Tools
| Step / Cell | Action Performed | What We Want to Achieve by Executing This Cell |
| :--- | :--- | :--- |
| **Cell 1 (Define)** | Calls `start_local_mcp_payment_server()` | Starts the local MCP server on `http://127.0.0.1:8091/mcp` (`streamable-http`) exposing `check_payment` and `issue_refund`. |
| **Cell 2 (Apply)** | Opens `ClientSession`, calls `await session.list_tools()` and `await session.call_tool(...)` | Demonstrates live dynamic MCP tool discovery and execution (`check_payment` and `issue_refund` on `ORD-301`). |

#### Lab 07: `07_a2a_protocol_config.ipynb` — A2A Multi-Agent Delegation
| Step / Cell | Action Performed | What We Want to Achieve by Executing This Cell |
| :--- | :--- | :--- |
| **Cell 1 (Define)** | Defines `PAYMENT_AGENT_CARD` and calls `start_local_a2a_agent_server()` | Publishes `ShopEasy-PaymentAgent`'s capability manifest at `http://127.0.0.1:8092/.well-known/agent.json`. |
| **Cell 2 (Apply)** | Fetches `/.well-known/agent.json` via HTTP `GET` and sends JSON-RPC 2.0 `tasks/send` | Demonstrates cross-department delegation from `OrderAgent` to `PaymentAgent` over standard HTTP JSON-RPC 2.0. |

#### Lab 09: `09_structured_outputs_pydantic.ipynb` — Structured JSON & Pydantic v2
| Step / Cell | Action Performed | What We Want to Achieve by Executing This Cell |
| :--- | :--- | :--- |
| **Cell 1 (Define)** | Defines `class CustomerIntentTicket(BaseModel)` and `ChatOllama(..., format="json")` | Establishes strict Pydantic v2 types (`intent`, `order_id`, `amount_inr`, `confidence`, `summary`) enforced by Ollama JSON mode. |
| **Cell 2 (Apply)** | Parses unstructured customer messages via `CustomerIntentTicket.model_validate_json()` | Converts messy free-text support messages into validated Python/JSON records ready for downstream APIs. |

#### Lab 10: `10_automated_evals_phoenix.ipynb` — Automated Evals & Phoenix Scoring
| Step / Cell | Action Performed | What We Want to Achieve by Executing This Cell |
| :--- | :--- | :--- |
| **Cell 1 (Define)** | Defines `GOLDEN_TEST_CASES` (4 retrieval & refusal test cases) | Establishes an automated regression benchmark covering refund rules, courier fees, damaged replacements, and out-of-scope international shipping. |
| **Cell 2 (Apply)** | Calls `run_golden_evaluation_benchmark(GOLDEN_TEST_CASES)` | Scores retrieval precision and hallucination refusal (`PASS / FAIL`) and streams evaluation spans to `http://127.0.0.1:6008`. |

#### Lab 99: `99_shopeasy_capstone_agent.ipynb` — End-to-End Capstone Agent
| Step / Cell | Action Performed | What We Want to Achieve by Executing This Cell |
| :--- | :--- | :--- |
| **Cell 1 (Define)** | Defines `CapstoneTicket`, `CapstoneHitlState`, and compiles `capstone_hitl_app` | Prepares the unified schema extractor and checkpointed LangGraph HITL approval gate. |
| **Cell 2 (Apply)** | Executes all 5 stages end-to-end inside `tracer.start_as_current_span("ShopEasy_Capstone_EndToEnd")` | Runs **PII Masking $\rightarrow$ Pydantic Triage $\rightarrow$ Qdrant Policy Lookup $\rightarrow$ MCP Payment Check $\rightarrow$ Interactive HITL Manager Approval $\rightarrow$ Phoenix Root Trace**. |

---

## 10. What a Trainee Will Master After Completing This Course

By the end of Track 1 (`00a`–`00f`) and Track 2 (`Lab 99`), a trainee will be able to explain, architect, and implement:

- **Foundational AI Engineering in Python:** Type-safe Pydantic v2 schemas, streaming generators, async/await concurrency, LCEL chains, and tool-calling loops.
- **Why LLMs Hallucinate & How Grounding + Qdrant Solve It:** Locking generation to retrieved semantic policy cards (`PointStruct` + cosine similarity) instead of relying on parametric model memory.
- **Production Observability & Automated Evals:** Auditing spans, latency, retrieved context, and automated pass/fail regression suites in **Arize Phoenix (`http://127.0.0.1:6008`)** alongside portable **Langfuse** tracing patterns.
- **Deterministic Agentic Workflows & Governance:** Building typed **LangGraph** state machines (`StateGraph`), masking sensitive PCI/PII data (`****-****-****-8812`), and enforcing **Human-in-the-Loop (`interrupt()` + `Command`)** for high-value financial approvals (`> ₹1,000`).
- **Open Agentic Protocols (MCP & A2A):** Exposing and consuming tools dynamically via **Model Context Protocol (`ClientSession` over `streamable-http`)** and delegating cross-team tasks via **Agent-to-Agent (`AgentCard` + JSON-RPC 2.0)**.
- **Offline Local AI Productivity:** Using the built-in **Offline Local Dev Tutor (`http://127.0.0.1:7860`)** with any locally installed Ollama model to debug and extend agent workflows without internet access.

---

## 11. EAMS 5-Phase Alignment Extension (Optional Rancher Desktop Stack & Progressive Notebooks)

In addition to the original zero-Docker Track 1 & Track 2 labs above, this repository now includes the **EAMS-aligned 5-phase ShopEasy architecture** with unified seed data, a provider-agnostic LLM loader, optional containerized **Neo4j + Milvus** infrastructure via **Rancher Desktop**, 3-layer guardrails, and Phase 3–5 progressive notebooks.

### 11.1 Added Files & Modules

| Path | Purpose |
| :--- | :--- |
| **`docs/ARCHITECTURE_SPEC.md`** | 5-phase aligned architecture specification for the ShopEasy domain. |
| **`data/seed/shopeasy_seed.json`** | Single synthetic seed file (`personas`, `policies`, `orders`, `refund_requests`, `golden_eval_cases`) shared across all 5 phases. |
| **`labs/model_loader.py`** | Unified `load_chat_model()` adapter defaulting to local **Ollama** (`qwen2.5-coder:1.5b`) with optional **Bodhi Auth V3** gateway support gated by `ENABLE_BODHI_GATEWAY=false`. |
| **`labs/seed_loader.py`** | Shared helper exposing `load_seed()`, `get_personas()`, `get_policies()`, `get_orders()`, `get_refund_requests()`, and `get_golden_eval_cases()`. |
| **`labs/guardrails.py`** | 3-layer guardrail module implementing `input_guard()` (length cap, prompt injection block, PAN/email/secret masking), `tool_policy_guard()` (persona RBAC allowlist & max 2 writes/turn), and `output_guard()` (secret/PAN stripping). |
| **`labs/phoenix_logger.py`** | Optional `log_eval_run()` helper streaming Phase 5 golden-eval metrics to **Arize Phoenix (`http://127.0.0.1:6008/v1/traces`)** with graceful fallback when Phoenix is offline. |
| **`docker-compose.phase2.yml`** | Rancher Desktop (`dockerd`) compose stack for **Neo4j 5.26 Community** (`bolt://127.0.0.1:7687`, UI `:7474`) and **Milvus 2.5.4 Standalone** (`127.0.0.1:19530`, health `:9091`) with memory caps tuned for 16 GB RAM laptops. |
| **`scripts/seed_phase2_stores.py`** | Idempotent loader seeding `data/seed/shopeasy_seed.json` into Neo4j (`Persona`, `Policy`, `Order`, `RefundRequest` graph) and Milvus (`shopeasy_policy_chunks` collection using `all-MiniLM-L6-v2` cosine embeddings). |
| **`notebooks_beginner/01_shopeasy_implementations/phase3_mcp_guardrails.ipynb`** | Phase 3 notebook exercising all 3 guardrail layers against simulated ShopEasy MCP tools (`INTEGRATION_MODE=simulate`). |
| **`notebooks_beginner/01_shopeasy_implementations/phase4_refund_workflow.ipynb`** | Phase 4 LangGraph `StateGraph` implementing 3 HITL `interrupt()` pauses (`confirm_draft`, `await_approval`, `await_settlement`) and parallel `Send` fan-out (`update_ledger` + `notify_warehouse`). |
| **`notebooks_beginner/01_shopeasy_implementations/phase5_multi_agent_evals.ipynb`** | Phase 5 multi-agent `Concierge` router with automated golden-eval regression gate (`>= 0.80`) and optional Arize Phoenix trace logging. |

### 11.2 Feature Flags (`.env`)

Copy `.env.example` to `.env` (never commit `.env` to Git):

```env
LLM_PROVIDER=ollama
ENABLE_BODHI_GATEWAY=false
INTEGRATION_MODE=simulate
NEO4J_URI=bolt://127.0.0.1:7687
NEO4J_USER=neo4j
NEO4J_PASSWORD=change_me_local
MILVUS_HOST=127.0.0.1
MILVUS_PORT=19530
PHOENIX_COLLECTOR_ENDPOINT=http://127.0.0.1:6008/v1/traces
```

- Keep `LLM_PROVIDER=ollama` and `ENABLE_BODHI_GATEWAY=false` for offline local execution.
- Only set `ENABLE_BODHI_GATEWAY=true`, `LLM_PROVIDER=bodhi`, and populate `BODHI_ACCESS_TOKEN` / `BODHI_APP_TOKEN` when routing through the Bodhi Auth V3 gateway.

### 11.3 Phase 2–5 Quickstart (Rancher Desktop + PowerShell)

```powershell
# 1. Start Phase 2 containers (Neo4j + Milvus) via Rancher Desktop
docker compose -f docker-compose.phase2.yml up -d
docker compose -f docker-compose.phase2.yml ps

# 2. Seed Neo4j and Milvus from data/seed/shopeasy_seed.json
.\.venv\Scripts\python.exe scripts/seed_phase2_stores.py

# 3. Verify Phase 3 guardrails
.\.venv\Scripts\python.exe -c "from labs.guardrails import input_guard, tool_policy_guard, output_guard; print(input_guard('Card 4111-2222-3333-4444')); print(tool_policy_guard('support_agent', 'shopeasy_approve_refund', 0))"

# 4. Execute Phase 3–5 notebooks headlessly
.\.venv\Scripts\python.exe -m jupyter nbconvert --to notebook --execute --inplace `
  notebooks_beginner/01_shopeasy_implementations/phase3_mcp_guardrails.ipynb `
  notebooks_beginner/01_shopeasy_implementations/phase4_refund_workflow.ipynb `
  notebooks_beginner/01_shopeasy_implementations/phase5_multi_agent_evals.ipynb
```

- **Neo4j Browser UI:** `http://127.0.0.1:7474` (`neo4j` / `change_me_local`)
- **Milvus Health Check:** `http://127.0.0.1:9091/healthz`
- **Arize Phoenix UI:** `http://127.0.0.1:6008`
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
