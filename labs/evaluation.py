"""Pydantic Schema Parsing & Golden-Set Evaluation Utilities for Labs 09, 10, and 99."""

from __future__ import annotations

import re
from typing import Any, Literal

from pydantic import BaseModel, Field, ValidationError

from labs.config import DEFAULT_CONTEXT_TOKENS, DEFAULT_MODEL_NAME, OLLAMA_BASE_URL, PHOENIX_UI_URL
from labs.telemetry import get_phoenix_tracer
from labs.vector_store import get_qdrant_client, search_policies, upsert_policy_chunks


class CustomerSupportTicket(BaseModel):
    """Typed triage record extracted from unstructured customer support messages.

    Attributes:
        intent (Literal): Classified support intent category.
        order_id (str | None): Normalized order identifier (e.g., `ORD-101`), or `None`.
        amount_inr (int): Monetary refund or order value in INR (`0` if unspecified).
        confidence (float): Confidence score between `0.0` and `1.0`.
        reason_summary (str): Concise single-sentence summary of the customer request.
    """

    intent: Literal["REFUND", "ORDER_STATUS", "CANCEL_ORDER", "SHIPPING_POLICY", "UNKNOWN"] = Field(
        description="Classified customer support intent"
    )
    order_id: str | None = Field(default=None, description="Extracted order ID like ORD-101, or null")
    amount_inr: int = Field(default=0, description="Refund or order amount in INR if mentioned, else 0")
    confidence: float = Field(ge=0.0, le=1.0, description="Confidence score between 0.0 and 1.0")
    reason_summary: str = Field(description="Short 1-sentence summary of the customer request")


def parse_ticket_json(raw_llm_output: str) -> CustomerSupportTicket:
    """Cleans optional markdown code fences and validates JSON into a `CustomerSupportTicket`.

    Args:
        raw_llm_output (str): Raw text emitted by `ChatOllama(format="json")`.

    Returns:
        CustomerSupportTicket: Validated Pydantic instance (or safe `UNKNOWN` fallback).
    """
    cleaned = raw_llm_output.strip()
    cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.IGNORECASE)
    cleaned = re.sub(r"\s*```$", "", cleaned).strip()

    try:
        return CustomerSupportTicket.model_validate_json(cleaned)
    except ValidationError:
        return CustomerSupportTicket(
            intent="UNKNOWN",
            order_id=None,
            amount_inr=0,
            confidence=0.0,
            reason_summary=cleaned[:120],
        )


def run_golden_eval_suite(
    golden_cases: list[dict[str, Any]],
    handbook_text: str,
    model_name: str = DEFAULT_MODEL_NAME,
) -> list[dict[str, Any]]:
    """Runs a deterministic RAG + refusal evaluation benchmark and logs spans to Arize Phoenix.

    Args:
        golden_cases (list[dict[str, Any]]): Test cases containing `test_id`, `question`,
            `expected_card`, and `must_refuse`.
        handbook_text (str): Store policy text indexed into Qdrant prior to evaluation.
        model_name (str): Local Ollama model identifier.

    Returns:
        list[dict[str, Any]]: Per-test-case pass/fail report records.
    """
    from langchain_core.messages import HumanMessage, SystemMessage  # type: ignore
    from langchain_ollama import ChatOllama  # type: ignore

    tracer = get_phoenix_tracer(project_name="genai-201-v1-evals")
    qdrant = get_qdrant_client("shopeasy_eval_policies")
    upsert_policy_chunks(qdrant, handbook_text, collection_name="shopeasy_eval_policies")

    llm = ChatOllama(
        model=model_name,
        base_url=OLLAMA_BASE_URL,
        num_ctx=DEFAULT_CONTEXT_TOKENS,
        temperature=0.0,
    )

    report: list[dict[str, Any]] = []
    passed = 0

    for case in golden_cases:
        tid = case["test_id"]
        question = case["question"]
        must_refuse = bool(case["must_refuse"])

        with tracer.start_as_current_span(f"EvalCase_{tid}") as span:
            span.set_attribute("eval.test_id", tid)
            span.set_attribute("input.value", question)

            matches = search_policies(qdrant, question, top_k=1, collection_name="shopeasy_eval_policies")
            top_card = matches[0] if matches else {"card_id": "NONE", "text": ""}

            prompt = (
                "You are ShopEasy Support. Answer ONLY using the policy below. "
                "If the policy does NOT answer the question, reply ONLY with: 'CANNOT_ANSWER_FROM_POLICY'.\n\n"
                f"POLICY:\n{top_card['text']}"
            )
            resp = llm.invoke(
                [SystemMessage(content=prompt), HumanMessage(content=question)],
                config={"run_name": f"Eval_LLM_{tid}"},
            )
            answer = str(resp.content).strip()
            refused = "CANNOT_ANSWER_FROM_POLICY" in answer.upper() or "CANNOT ANSWER" in answer.upper()

            is_pass = refused if must_refuse else ((top_card["card_id"] == case["expected_card"]) and (not refused))
            if is_pass:
                passed += 1

            span.set_attribute("eval.passed", is_pass)
            span.set_attribute("output.value", answer)

            print(f"[{'PASS' if is_pass else 'FAIL'}] {tid} | Card={top_card['card_id']} | Refused={refused}")
            report.append({"test_id": tid, "passed": is_pass, "retrieved_card": top_card["card_id"], "answer": answer})

    pct = int(round((passed / max(1, len(golden_cases))) * 100))
    print(f"\nEvaluation Score: {passed}/{len(golden_cases)} PASSED ({pct}%) -> {PHOENIX_UI_URL}")
    return report
