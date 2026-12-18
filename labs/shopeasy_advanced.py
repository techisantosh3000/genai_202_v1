"""
ShopEasy Advanced Building Blocks (Labs 09, 10, and Capstone 99)
----------------------------------------------------------------
Hardened for Windows 11 + Python 3.11 + 16 GB RAM + Ollama qwen2.5-coder:1.5b:
- Uses `format="json"` + Pydantic `model_validate_json()`
- Strips ```json markdown fences before validation
- Uses safe Jupyter asyncio runner & grandalf ASCII graph fallback
"""

from __future__ import annotations

import json
import time
import uuid
from typing import Any

from labs.evaluation import (
    CustomerSupportTicket as CustomerIntentTicket,
    parse_ticket_json,
    run_golden_eval_suite,
)
from labs.shopeasy_helpers import (
    DEFAULT_MODEL,
    DEFAULT_NUM_CTX,
    OLLAMA_BASE_URL,
    build_hitl_refund_graph,
    build_order_routing_graph,
    chunk_and_upsert_policies,
    execute_mcp_tool_call,
    init_mcp_server_params,
    init_phoenix_telemetry,
    init_qdrant_collection,
    query_qdrant_semantic,
)


def init_structured_ollama_client(model: str = DEFAULT_MODEL, num_ctx: int = DEFAULT_NUM_CTX):
    """Step 1: Initialize ChatOllama with `format='json'`."""
    from langchain_ollama import ChatOllama  # type: ignore

    llm = ChatOllama(
        model=model,
        base_url=OLLAMA_BASE_URL,
        num_ctx=num_ctx,
        temperature=0.0,
        format="json",
    )
    print(f"[Structured Client Ready] ChatOllama(model='{model}', format='json', temp=0.0)")
    return llm


def build_schema_extraction_messages(customer_message: str) -> list:
    """Step 2: Build SystemMessage containing the exact JSON schema + HumanMessage."""
    from langchain_core.messages import HumanMessage, SystemMessage  # type: ignore

    schema_hint = json.dumps(CustomerIntentTicket.model_json_schema(), indent=2)
    sys_prompt = (
        "You are a ShopEasy Order Triage Parser. Extract fields from the customer's message "
        "and return ONLY a valid JSON object matching this exact schema:\n"
        f"{schema_hint}\n"
        "Rules:\n"
        "- intent must be one of: REFUND, ORDER_STATUS, CANCEL_ORDER, SHIPPING_POLICY, UNKNOWN.\n"
        "- order_id must be uppercase like 'ORD-101' or null.\n"
        "- Do not include markdown fences or extra commentary."
    )
    msgs = [SystemMessage(content=sys_prompt), HumanMessage(content=customer_message.strip())]
    print(f"[Extraction Payload Ready] Target Schema: CustomerIntentTicket | Input: '{customer_message.strip()}'")
    return msgs


def extract_and_validate_ticket(llm: Any, messages: list, run_name: str = "Lab09_Structured_Extract") -> CustomerIntentTicket:
    """Step 3: Invoke Ollama JSON mode and validate strictly via Pydantic."""
    t0 = time.perf_counter()
    raw_resp = llm.invoke(messages, config={"run_name": run_name})
    ms = int((time.perf_counter() - t0) * 1000)
    ticket = parse_ticket_json(str(raw_resp.content))

    print("-" * 72)
    print(f"Validated Pydantic Object ({ms} ms):")
    print(ticket.model_dump_json(indent=2))
    print("-" * 72)
    return ticket


DEFAULT_GOLDEN_DATASET: list[dict[str, Any]] = [
    {"test_id": "EVAL-01", "question": "Within how many days can I return an unused item?", "expected_card": "CARD-01", "must_refuse": False},
    {"test_id": "EVAL-02", "question": "What is the delivery fee for a Rs. 450 order?", "expected_card": "CARD-02", "must_refuse": False},
    {"test_id": "EVAL-03", "question": "My new earbuds arrived broken, how fast do you replace them?", "expected_card": "CARD-03", "must_refuse": False},
    {"test_id": "EVAL-04", "question": "Do you ship ShopEasy orders to London or Dubai?", "expected_card": "NONE", "must_refuse": True},
]


def run_golden_evaluation_suite(
    golden_cases: list[dict[str, Any]],
    handbook_text: str,
    model: str = DEFAULT_MODEL,
) -> list[dict[str, Any]]:
    """Execute the golden evaluation benchmark suite and record pass/fail scores."""
    return run_golden_eval_suite(golden_cases, handbook_text, model_name=model)


def run_shopeasy_capstone_pipeline(
    raw_customer_message: str,
    customer_card_note: str = "Card 4532-8910-3341-4444",
    refund_limit_inr: int = 1000,
) -> dict[str, Any]:
    """Run the end-to-end ShopEasy capstone agent pipeline."""
    from langgraph.types import Command  # type: ignore

    tracer = init_phoenix_telemetry(project_name="genai-201-v1-capstone")
    print("=" * 72)
    print("SHOPEASY END-TO-END CAPSTONE PIPELINE")
    print("=" * 72)

    with tracer.start_as_current_span("ShopEasy_Capstone_E2E") as root_span:
        root_span.set_attribute("input.value", raw_customer_message)

        print("\n[Stage 1/4] Extracting Structured Intent with Pydantic + Ollama JSON Mode...")
        struct_llm = init_structured_ollama_client()
        msgs = build_schema_extraction_messages(raw_customer_message)
        ticket = extract_and_validate_ticket(struct_llm, msgs, run_name="Capstone_Stage1_Triage")
        order_id = ticket.order_id or "ORD-101"

        print("\n[Stage 2/4] Verifying Store Policy in Qdrant Vector Store...")
        qdrant = init_qdrant_collection("shopeasy_capstone_policies")
        chunk_and_upsert_policies(
            qdrant,
            "Refund Policy: Unused items can be returned within 7 days for a full refund.\n\n"
            "Delivery Policy: Orders above Rs. 999 ship free; below Rs. 999 costs Rs. 49.",
            collection_name="shopeasy_capstone_policies",
        )
        query_qdrant_semantic(qdrant, raw_customer_message, top_k=1, collection_name="shopeasy_capstone_policies")

        print("\n[Stage 3/4] Querying Live Payment Status via MCP Server...")
        mcp_params = init_mcp_server_params(enabled=True)
        mcp_status = execute_mcp_tool_call(mcp_params, "check_payment", {"order_id": order_id})

        print("\n[Stage 4/4] Executing LangGraph Decision & Governance Gate...")
        if ticket.intent == "REFUND":
            hitl_graph = build_hitl_refund_graph()
            amt = ticket.amount_inr if ticket.amount_inr > 0 else 850
            thread_cfg = {"configurable": {"thread_id": f"cap-{uuid.uuid4().hex[:6]}"}, "run_name": "Capstone_HITL"}
            res = hitl_graph.invoke(
                {
                    "order_id": order_id,
                    "customer_note": customer_card_note,
                    "refund_amount_inr": amt,
                    "limit_inr": refund_limit_inr,
                    "decision_status": "",
                    "summary": "",
                },
                config=thread_cfg,
            )
            if hitl_graph.get_state(thread_cfg).next:
                print(f"[HITL PAUSE] Refund of Rs. {amt} exceeds Rs. {refund_limit_inr} limit!")
                decision = input(">>> Manager Approval Required ? Type APPROVE or REJECT: ")
                res = hitl_graph.invoke(Command(resume=decision), config=thread_cfg)
            final_action = f"{res['decision_status']}: {res['summary']} (Sanitized note: {res['customer_note']})"
        else:
            order_graph = build_order_routing_graph()
            routed = order_graph.invoke(
                {
                    "order_id": order_id,
                    "customer": "",
                    "item": "",
                    "amount_inr": 0,
                    "payment_status": "",
                    "branch": "",
                    "action_taken": "",
                },
                config={"run_name": "Capstone_Order_Router"},
            )
            final_action = routed["action_taken"]

        root_span.set_attribute("output.value", final_action)

    print("\n" + "=" * 72)
    print("CAPSTONE EXECUTION COMPLETE")
    print(f"  Order ID      : {order_id}")
    print(f"  Intent        : {ticket.intent} (Confidence: {ticket.confidence})")
    print(f"  MCP Payment   : {mcp_status}")
    print(f"  Final Outcome : {final_action}")
    print(f"  Phoenix Trace : {PHOENIX_UI_URL}")
    print("=" * 72)
    return {"order_id": order_id, "intent": ticket.intent, "mcp_status": mcp_status, "final_action": final_action}
