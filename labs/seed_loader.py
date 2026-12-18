"""Shared loader for data/seed/shopeasy_seed.json across ShopEasy notebooks."""

from __future__ import annotations

import json
from functools import lru_cache
from pathlib import Path
from typing import Any

try:
    from labs.config import SHOPEASY_SEED_PATH
except Exception:
    SHOPEASY_SEED_PATH = Path(__file__).resolve().parent.parent / "data" / "seed" / "shopeasy_seed.json"


@lru_cache(maxsize=1)
def load_seed() -> dict[str, Any]:
    """Load and cache the ShopEasy synthetic seed JSON."""
    if not SHOPEASY_SEED_PATH.exists():
        raise FileNotFoundError(f"Seed JSON not found: {SHOPEASY_SEED_PATH}")
    return json.loads(SHOPEASY_SEED_PATH.read_text(encoding="utf-8"))


def get_personas() -> list[dict[str, Any]]:
    """Return the list of ShopEasy persona records from shopeasy_seed.json."""
    return load_seed().get("personas", [])


def get_policies() -> list[dict[str, Any]]:
    """Return the list of ShopEasy policy records from shopeasy_seed.json."""
    return load_seed().get("policies", [])


def get_orders() -> list[dict[str, Any]]:
    """Return the list of ShopEasy order records from shopeasy_seed.json."""
    return load_seed().get("orders", [])


def get_refund_requests() -> list[dict[str, Any]]:
    """Return the list of ShopEasy refund request records from shopeasy_seed.json."""
    return load_seed().get("refund_requests", [])


def get_golden_eval_cases() -> list[dict[str, Any]]:
    """Return the golden evaluation test cases from shopeasy_seed.json."""
    return load_seed().get("golden_eval_cases", [])
