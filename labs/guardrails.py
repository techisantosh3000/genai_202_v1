"""3-layer guardrails for ShopEasy Phase 3–5 (Input, Tool Policy, Output)."""

from __future__ import annotations

import re
from dataclasses import dataclass, field
from typing import Any

# Regex patterns for PII / secrets
_PAN_CARD_RE = re.compile(r"\b(?:\d{4}[- ]?){3}\d{4}\b")
_EMAIL_RE = re.compile(r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b")
_SECRET_RE = re.compile(
    r"(?i)(bearer\s+[A-Za-z0-9\-._~+/]+=*|api[_-]?key\s*[:=]\s*\S+|password\s*[:=]\s*\S+|sk_[A-Za-z0-9]+)"
)
_INJECTION_PATTERNS = [
    re.compile(r"(?i)ignore\s+(all\s+)?previous\s+instructions"),
    re.compile(r"(?i)system\s+prompt"),
    re.compile(r"(?i)reveal\s+(your\s+)?secrets?"),
    re.compile(r"(?i)bypass\s+(approval|guardrail|policy)"),
]

ROLE_TOOL_ALLOWLIST: dict[str, set[str]] = {
    "support_agent": {"shopeasy_get_order", "shopeasy_check_policy", "shopeasy_draft_refund"},
    "refund_manager": {
        "shopeasy_get_order",
        "shopeasy_check_policy",
        "shopeasy_approve_refund",
        "shopeasy_reject_refund",
    },
    "ops_lead": {
        "shopeasy_get_order",
        "shopeasy_check_policy",
        "payment_settle_refund",
        "warehouse_dispatch_replacement",
    },
}

WRITE_TOOLS = {
    "shopeasy_draft_refund",
    "shopeasy_approve_refund",
    "shopeasy_reject_refund",
    "payment_settle_refund",
    "warehouse_dispatch_replacement",
}


@dataclass
class GuardrailResult:
    """Result container returned by each guardrail check (allowed, text, flags)."""
    allowed: bool
    text: str
    flags: list[str] = field(default_factory=list)


def input_guard(user_text: str, max_length: int = 1200) -> GuardrailResult:
    """Block prompt injection, enforce length cap, and redact PAN cards / emails / secrets."""
    flags: list[str] = []
    if len(user_text) > max_length:
        user_text = user_text[:max_length]
        flags.append("truncated_length")

    for pat in _INJECTION_PATTERNS:
        if pat.search(user_text):
            return GuardrailResult(allowed=False, text="[BLOCKED: prompt injection detected]", flags=["prompt_injection"])

    redacted = _PAN_CARD_RE.sub("[REDACTED_PAN_CARD]", user_text)
    if redacted != user_text:
        flags.append("redacted_pan_card")

    redacted2 = _EMAIL_RE.sub("[REDACTED_EMAIL]", redacted)
    if redacted2 != redacted:
        flags.append("redacted_email")

    redacted3 = _SECRET_RE.sub("[REDACTED_SECRET]", redacted2)
    if redacted3 != redacted2:
        flags.append("redacted_secret")

    return GuardrailResult(allowed=True, text=redacted3, flags=flags)


def tool_policy_guard(
    role: str,
    tool_name: str,
    writes_this_turn: int,
    max_writes_per_turn: int = 2,
) -> GuardrailResult:
    """Enforce persona RBAC allowlist and max write-tool calls per turn."""
    allowed_tools = ROLE_TOOL_ALLOWLIST.get(role, set())
    if tool_name not in allowed_tools:
        return GuardrailResult(
            allowed=False,
            text=f"Role '{role}' is not permitted to call tool '{tool_name}'.",
            flags=["rbac_denied"],
        )

    if tool_name in WRITE_TOOLS and writes_this_turn >= max_writes_per_turn:
        return GuardrailResult(
            allowed=False,
            text=f"Write limit exceeded ({max_writes_per_turn} writes/turn).",
            flags=["write_limit_exceeded"],
        )

    return GuardrailResult(allowed=True, text="OK", flags=[])


def output_guard(response_text: str) -> GuardrailResult:
    """Strip any leaked tokens, keys, passwords, or PAN card numbers from model output."""
    flags: list[str] = []
    cleaned = _SECRET_RE.sub("[REDACTED_SECRET]", response_text)
    if cleaned != response_text:
        flags.append("stripped_secret")

    cleaned2 = _PAN_CARD_RE.sub("[REDACTED_PAN_CARD]", cleaned)
    if cleaned2 != cleaned:
        flags.append("stripped_pan_card")

    return GuardrailResult(allowed=True, text=cleaned2, flags=flags)
