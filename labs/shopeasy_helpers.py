"""
ShopEasy Modular Building Blocks (Labs 01 - 08) for genai_201_v1
-----------------------------------------------------------------
Hardened for Windows 11 + Python 3.11 + 16 GB RAM + Ollama qwen2.5-coder:1.5b:
- 3-Step modular architecture: 1) Init Client/Server -> 2) Form Payload -> 3) Execute & Inspect
- Automatic Phoenix OpenTelemetry tracing with safe fallback if Phoenix server is stopped
- Safe Jupyter asyncio handling for MCP stdio sessions
- Grandalf ASCII fallback for LangGraph diagrams when offline
"""

from __future__ import annotations

import json
import shutil
import subprocess
import time
import urllib.request
import uuid
from pathlib import Path
from typing import Any, Literal, TypedDict

from labs.a2a_server import start_a2a_server
from labs.cli_runner import run_agy_subcommand
from labs.config import (
    DEFAULT_CONTEXT_TOKENS as DEFAULT_NUM_CTX,
    DEFAULT_MODEL_NAME as DEFAULT_MODEL,
    OLLAMA_BASE_URL,
    PHOENIX_TRACES_ENDPOINT as PHOENIX_TRACES_URL,
    PHOENIX_UI_URL,
    QDRANT_BASE_URL as QDRANT_URL,
    REPOSITORY_ROOT as REPO_ROOT,
    run_async_in_notebook,
)
from labs.mcp_server import ensure_mcp_server_running, open_mcp_http_transport
from labs.telemetry import get_phoenix_tracer
from labs.vector_store import (
    compute_policy_embedding,
    get_qdrant_client,
    search_policies,
    upsert_policy_chunks,
)


def _run_coro_safe(coro: Any) -> Any:
    """Runs an async coroutine safely inside Jupyter even when an event loop is already running."""
    return run_async_in_notebook(coro)


def init_phoenix_telemetry(project_name: str = "genai-201-v1-labs") -> Any:
    """Connects OpenTelemetry + LangChain auto-instrumentation to Arize Phoenix."""
    return get_phoenix_tracer(project_name=project_name)


def init_ollama_client(model: str = DEFAULT_MODEL, num_ctx: int = DEFAULT_NUM_CTX):
    """Step 1: Initialize a deterministic LangChain ChatOllama client."""
    from langchain_ollama import ChatOllama  # type: ignore

    llm = ChatOllama(
        model=model,
        base_url=OLLAMA_BASE_URL,
        num_ctx=num_ctx,
        temperature=0.0,
    )
    print(f"[Client Ready] ChatOllama initialized -> model='{model}', num_ctx={num_ctx}, temp=0.0")
    return llm


def build_grounded_messages(rulebook: str, customer_question: str, strict_grounding: bool = True) -> list:
    """Step 2: Build explicit SystemMessage (policy fence) + HumanMessage (query)."""
    from langchain_core.messages import HumanMessage, SystemMessage  # type: ignore

    if strict_grounding:
        sys_text = (
            "You are the ShopEasy Customer Support Assistant.\n"
            "STRICT RULE: Answer ONLY using the facts in the SHOPEASY RULEBOOK below.\n"
            "If the answer is NOT in the rulebook, reply ONLY with:\n"
            "'I cannot answer that from the current ShopEasy Rulebook. Please check with a ShopEasy Support Manager.'\n\n"
            f"=== SHOPEASY RULEBOOK ===\n{rulebook.strip()}\n========================="
        )
    else:
        sys_text = "You are a general e-commerce assistant. Answer the customer's question freely."

    messages = [SystemMessage(content=sys_text), HumanMessage(content=customer_question.strip())]
    print(f"[Payload Ready] Built {len(messages)} LangChain messages (strict_grounding={strict_grounding})")
    return messages


def invoke_llm_with_metrics(llm: Any, messages: list, run_name: str = "Lab01_Grounding") -> str:
    """Step 3: Execute the LangChain payload against local Ollama and print latency."""
    t0 = time.perf_counter()
    try:
        response = llm.invoke(messages, config={"run_name": run_name})
        content = response.content
    except Exception as exc:
        content = f"[Ollama Connection Error: {exc}] Ensure 'ollama serve' is running with '{DEFAULT_MODEL}'."
    ms = int((time.perf_counter() - t0) * 1000)
    print("-" * 72)
    print(f"Latency: {ms} ms | Run Name: {run_name}")
    print(f"AI Response:\n{content}")
    print("-" * 72)
    return content


def _embed_text_64d(text: str) -> list[float]:
    """Compute a deterministic 64-dimensional L2-normalized embedding vector for text."""
    return compute_policy_embedding(text)


def init_qdrant_collection(collection_name: str = "shopeasy_policies"):
    """Step 1: Initialize QdrantClient & create a 64d cosine similarity collection."""
    return get_qdrant_client(collection_name=collection_name)


def chunk_and_upsert_policies(client: Any, handbook_text: str, collection_name: str = "shopeasy_policies") -> list[dict]:
    """Step 2: Split handbook into policy chunks, compute vectors, and upsert PointStructs."""
    records = upsert_policy_chunks(client, handbook_text, collection_name=collection_name)
    print(f"[Upserted] Stored {len(records)} policy index cards in Qdrant:")
    for r in records:
        print(f"  - [{r['card_id']}] {r['title']}")
    return records


def query_qdrant_semantic(client: Any, query: str, top_k: int = 2, collection_name: str = "shopeasy_policies") -> list[dict]:
    """Step 3: Convert user query to vector and run cosine similarity search."""
    hits = search_policies(client, query, top_k=top_k, collection_name=collection_name)
    print(f"Query: '{query}'")
    out = []
    for rank, h in enumerate(hits, start=1):
        score = h.get("score", 0.0)
        p = {k: v for k, v in h.items() if k != "score"}
        print(f"  #{rank} (Score={score:.3f}) [{p.get('card_id')}] {p.get('title')}: {p.get('text')}")
        out.append(p)
    return out


def execute_traced_rag_span(tracer: Any, qdrant_client: Any, llm: Any, order_id: str, question: str) -> str:
    """Executes a parent OpenTelemetry span wrapping Retrieval + LangChain LLM Inference."""
    from langchain_core.messages import HumanMessage, SystemMessage  # type: ignore

    with tracer.start_as_current_span(f"ShopEasy_RAG_{order_id}") as span:
        span.set_attribute("shopeasy.order_id", order_id)
        span.set_attribute("input.value", question)

        hits = qdrant_client.query_points(
            collection_name="shopeasy_policies",
            query=_embed_text_64d(question),
            limit=1,
        ).points
        card = hits[0].payload if hits else {"card_id": "NONE", "text": "No policy matched."}
        span.set_attribute("shopeasy.retrieved_card", card["card_id"])

        prompt = f"Answer Order {order_id} using ONLY this ShopEasy policy:\n{card['text']}"
        resp = llm.invoke(
            [SystemMessage(content=prompt), HumanMessage(content=question)],
            config={"run_name": f"LLM_Answer_{order_id}"},
        )
        span.set_attribute("output.value", resp.content)

    print(f"[Trace Published] Order={order_id} | Card={card['card_id']} -> View at {PHOENIX_UI_URL}")
    print(f"Answer: {resp.content}\n")
    return resp.content


ORDER_LEDGER = {
    "ORD-101": {"customer": "Ananya Sharma", "item": "Wireless Earbuds", "amount_inr": 2499, "payment_status": "PAID"},
    "ORD-102": {"customer": "Rohan Verma", "item": "Mechanical Keyboard", "amount_inr": 4200, "payment_status": "FAILED"},
    "ORD-103": {"customer": "Meera Nair", "item": "USB-C Hub", "amount_inr": 899, "payment_status": "PENDING"},
}


class OrderWorkflowState(TypedDict):
    """TypedDict state schema passed between nodes in the order workflow graph."""
    order_id: str
    customer: str
    item: str
    amount_inr: int
    payment_status: str
    branch: str
    action_taken: str


def build_order_routing_graph():
    """Step 1: Define @tool lookup + LangGraph nodes & conditional edges, then compile."""
    from langchain_core.tools import tool  # type: ignore
    from langgraph.graph import END, START, StateGraph  # type: ignore

    @tool
    def fetch_order_from_db(order_id: str) -> dict[str, Any]:
        """Look up order details and payment status from ShopEasy ledger."""
        return dict(ORDER_LEDGER.get(order_id.upper(), {"customer": "Guest", "item": "Bundle", "amount_inr": 1000, "payment_status": "PAID"}))

    def lookup_node(state: OrderWorkflowState) -> dict[str, Any]:
        """LangGraph node that retrieves order and payment status details."""
        rec = fetch_order_from_db.invoke({"order_id": state["order_id"]})
        status = state["payment_status"] or rec["payment_status"]
        return {"customer": rec["customer"], "item": rec["item"], "amount_inr": rec["amount_inr"], "payment_status": status}

    def payment_router(state: OrderWorkflowState) -> Literal["dispatch_order", "retry_payment", "hold_pending"]:
        """Conditional edge router directing orders based on payment status."""
        st = state["payment_status"].upper()
        if st == "PAID":
            return "dispatch_order"
        if st == "FAILED":
            return "retry_payment"
        return "hold_pending"

    def dispatch_node(state: OrderWorkflowState) -> dict[str, Any]:
        """LangGraph node that marks a paid order for warehouse dispatch."""
        return {"branch": "dispatch_order", "action_taken": f"Ship '{state['item']}' to {state['customer']} (PAID Rs. {state['amount_inr']})."}

    def retry_node(state: OrderWorkflowState) -> dict[str, Any]:
        """LangGraph node that triggers a payment retry for failed orders."""
        return {"branch": "retry_payment", "action_taken": f"Hold shipment & send UPI retry link to {state['customer']} (Rs. {state['amount_inr']})."}

    def hold_node(state: OrderWorkflowState) -> dict[str, Any]:
        """LangGraph node that places pending orders on hold."""
        return {"branch": "hold_pending", "action_taken": f"Wait 15 mins for bank confirmation on Rs. {state['amount_inr']}."}

    wf = StateGraph(OrderWorkflowState)
    wf.add_node("lookup_order", lookup_node)
    wf.add_node("dispatch_order", dispatch_node)
    wf.add_node("retry_payment", retry_node)
    wf.add_node("hold_pending", hold_node)

    wf.add_edge(START, "lookup_order")
    wf.add_conditional_edges(
        "lookup_order",
        payment_router,
        {"dispatch_order": "dispatch_order", "retry_payment": "retry_payment", "hold_pending": "hold_pending"},
    )
    wf.add_edge("dispatch_order", END)
    wf.add_edge("retry_payment", END)
    wf.add_edge("hold_pending", END)

    compiled = wf.compile()
    print("[LangGraph Compiled] Nodes: ['lookup_order', 'dispatch_order', 'retry_payment', 'hold_pending']")
    return compiled


def render_langgraph_diagram(compiled_graph: Any) -> None:
    """Step 2: Render the compiled LangGraph visually (ASCII via grandalf or Mermaid text)."""
    g = compiled_graph.get_graph()
    try:
        print(g.draw_ascii())
        return
    except Exception:
        pass
    print(g.draw_mermaid())


class RefundApprovalState(TypedDict):
    """TypedDict state schema passed between nodes in the refund HITL workflow."""
    order_id: str
    customer_note: str
    refund_amount_inr: int
    limit_inr: int
    decision_status: str
    summary: str


def build_hitl_refund_graph():
    """Step 1: Compile a LangGraph with MemorySaver checkpointer & interrupt() governance gate."""
    from langgraph.checkpoint.memory import MemorySaver  # type: ignore
    from langgraph.graph import END, START, StateGraph  # type: ignore
    from langgraph.types import interrupt  # type: ignore

    def scrub_card_node(state: RefundApprovalState) -> dict[str, Any]:
        """LangGraph node that masks 16-digit PAN card numbers for PII compliance."""
        masked = re.sub(r"\b(?:\d{4}[-\s]?){3}(\d{4})\b", r"****-****-****-\1", state["customer_note"])
        return {"customer_note": masked}

    def approval_gate_node(state: RefundApprovalState) -> dict[str, Any]:
        """LangGraph HITL node that pauses high-value refunds for manager approval."""
        if state["refund_amount_inr"] <= state["limit_inr"]:
            return {
                "decision_status": "AUTO_APPROVED",
                "summary": f"Auto-approved Rs. {state['refund_amount_inr']} refund for {state['order_id']}.",
            }
        human_input = interrupt(
            f"Refund of Rs. {state['refund_amount_inr']} for {state['order_id']} exceeds Rs. {state['limit_inr']} limit."
        )
        choice = str(human_input).strip().upper()
        if choice == "APPROVE":
            return {"decision_status": "MANAGER_APPROVED", "summary": f"Manager APPROVED Rs. {state['refund_amount_inr']} for {state['order_id']}."}
        return {"decision_status": "MANAGER_REJECTED", "summary": f"Manager REJECTED Rs. {state['refund_amount_inr']} for {state['order_id']}."}

    builder = StateGraph(RefundApprovalState)
    builder.add_node("scrub_card", scrub_card_node)
    builder.add_node("approval_gate", approval_gate_node)
    builder.add_edge(START, "scrub_card")
    builder.add_edge("scrub_card", "approval_gate")
    builder.add_edge("approval_gate", END)

    graph = builder.compile(checkpointer=MemorySaver())
    print("[HITL Graph Ready] Compiled with MemorySaver checkpointer & interrupt() gate.")
    return graph


def run_interactive_hitl_refund(graph: Any, payload: dict[str, Any]) -> dict[str, Any]:
    """Step 3: Invoke graph; if paused at interrupt(), ask live input() and resume via Command(resume=...)."""
    from langgraph.types import Command  # type: ignore

    thread_cfg = {"configurable": {"thread_id": f"hitl-{uuid.uuid4().hex[:6]}"}, "run_name": "Lab05_HITL_Governance"}
    state_out = graph.invoke(payload, config=thread_cfg)
    print(f"Sanitized Log : {state_out['customer_note']}")

    snapshot = graph.get_state(thread_cfg)
    if snapshot.next:
        print(f"[PAUSED AT INTERRUPT] Next node waiting: {snapshot.next}")
        verdict = input(">>> Enter Manager Decision (APPROVE / REJECT): ")
        state_out = graph.invoke(Command(resume=verdict), config=thread_cfg)

    print(f"Final Status  : {state_out['decision_status']}")
    print(f"Outcome       : {state_out['summary']}")
    return state_out


def _ensure_mcp_http_server() -> None:
    """Starts a real MCP server on 127.0.0.1:8091 (streamable-http) compatible with mcp 2.x and 1.x."""
    ensure_mcp_server_running(enabled=True)


def init_mcp_server_params(enabled: bool = True) -> str | None:
    """Step 1: Start local MCP server (streamable-http) and return its MCP endpoint URL."""
    return ensure_mcp_server_running(enabled=enabled)


def _open_streamable_http(server_url: str):
    """Returns the streamable HTTP client context manager across mcp 2.x and 1.x."""
    return open_mcp_http_transport(server_url)


def discover_mcp_tools(server_url: str | None) -> list[dict[str, str]]:
    """Step 2: Open a real MCP ClientSession over streamable-http and call list_tools()."""
    from mcp import ClientSession  # type: ignore

    if not server_url:
        print("[MCP Discovery] 0 tools discovered (server disabled).")
        return []

    async def _list() -> list[dict[str, str]]:
        """Async helper that lists available tools from the local MCP server."""
        async with _open_streamable_http(server_url) as streams:
            read_stream, write_stream = streams[0], streams[1]
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                resp = await session.list_tools()
                return [{"name": t.name, "description": t.description or ""} for t in resp.tools]

    tools = _run_coro_safe(_list())
    print(f"[MCP Discovery] Found {len(tools)} tool(s):")
    for t in tools:
        print(f"  + {t['name']}: {t['description']}")
    return tools


def execute_mcp_tool_call(server_url: str | None, tool_name: str, arguments: dict[str, Any]) -> str:
    """Step 3: Send a real MCP JSON-RPC tools/call request over streamable-http."""
    from mcp import ClientSession  # type: ignore

    if not server_url:
        msg = "Cannot call tool: MCP server is disabled."
        print(msg)
        return msg

    async def _call() -> str:
        """Async helper that invokes a tool on the local MCP server."""
        async with _open_streamable_http(server_url) as streams:
            read_stream, write_stream = streams[0], streams[1]
            async with ClientSession(read_stream, write_stream) as session:
                await session.initialize()
                res = await session.call_tool(tool_name, arguments)
                return "".join(getattr(b, "text", str(b)) for b in res.content)

    output = _run_coro_safe(_call())
    print(f"[MCP Tool Result] {tool_name}({arguments}) -> {output}")
    return output


def start_remote_a2a_agent(agent_card: dict[str, Any], port: int = 8092) -> str:
    """Step 1: Host a specialist agent's AgentCard over HTTP at /.well-known/agent.json."""
    return start_a2a_server(agent_card, port=port)


def fetch_remote_agent_card(agent_base_url: str) -> dict[str, Any]:
    """Step 2: Client agent fetches /.well-known/agent.json over HTTP to inspect skills."""
    with urllib.request.urlopen(f"{agent_base_url}/.well-known/agent.json", timeout=3) as r:
        card = json.loads(r.read().decode("utf-8"))
    skills = [s["id"] for s in card.get("skills", [])]
    print(f"[A2A Discovery] Fetched AgentCard for '{card.get('name')}' -> Advertised skills: {skills}")
    return card


def send_a2a_jsonrpc_task(agent_base_url: str, rpc_payload: dict[str, Any]) -> dict[str, Any]:
    """Step 3: POST a JSON-RPC 2.0 `tasks/send` payload to the remote agent."""
    req = urllib.request.Request(
        url=f"{agent_base_url}/tasks/send",
        data=json.dumps(rpc_payload).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=3) as r:
        result = json.loads(r.read().decode("utf-8"))
    print(f"[A2A JSON-RPC Response]\n{json.dumps(result, indent=2)}")
    return result


def check_agy_cli_status() -> str | None:
    """Step 1: Check if Google Antigravity CLI (`agy`) is installed on PATH and print version."""
    agy_path = shutil.which("agy")
    if not agy_path:
        print("[agy CLI Not Found] 'agy' is not on PATH yet. Run the PowerShell installer in the markdown cell above.")
        return None
    res = subprocess.run([agy_path, "--version"], capture_output=True, text=True, timeout=15)
    version_out = (res.stdout or res.stderr).strip()
    print(f"[agy CLI Ready] Binary: {agy_path} | Version: {version_out}")
    return agy_path


def run_agy_command(args: list[str], timeout_sec: int = 30) -> str:
    """Step 2/3: Execute a non-interactive `agy` CLI command inside Jupyter."""
    print(f"Executing: agy {' '.join(args)}")
    output = run_agy_subcommand(args, timeout_seconds=timeout_sec)
    print("-" * 72)
    print(output)
    print("-" * 72)
    return output
