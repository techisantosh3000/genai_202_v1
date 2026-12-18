"""Shared Runtime Configuration & Event-Loop Utilities for ShopEasy Training Modules."""

from __future__ import annotations

import asyncio
import concurrent.futures
from pathlib import Path
from typing import Any
from dotenv import load_dotenv

REPOSITORY_ROOT: Path = Path(__file__).resolve().parent.parent
OLLAMA_BASE_URL: str = "http://127.0.0.1:11434"
DEFAULT_MODEL_NAME: str = "qwen2.5-coder:1.5b"
DEFAULT_CONTEXT_TOKENS: int = 4096
QDRANT_BASE_URL: str = "http://127.0.0.1:6333"
PHOENIX_UI_URL: str = "http://127.0.0.1:6008"
PHOENIX_TRACES_ENDPOINT: str = "http://127.0.0.1:6008/v1/traces"
DEV_TUTOR_UI_URL: str = "http://127.0.0.1:7860"
MCP_SERVER_ENDPOINT: str = "http://127.0.0.1:8091/mcp"

PROJECT_ROOT = REPOSITORY_ROOT
load_dotenv(PROJECT_ROOT / ".env")

SHOPEASY_SEED_PATH = PROJECT_ROOT / "data" / "seed" / "shopeasy_seed.json"


def run_async_in_notebook(coroutine_task: Any) -> Any:
    """Executes an async coroutine safely inside an active Jupyter Notebook event loop.

    Args:
        coroutine_task (Any): An unawaited Python coroutine object.

    Returns:
        Any: The resolved return value of the awaited coroutine.

    Raises:
        Exception: Propagates any exception raised during coroutine execution.
    """
    try:
        asyncio.get_running_loop()
        with concurrent.futures.ThreadPoolExecutor(max_workers=1) as worker_pool:
            return worker_pool.submit(asyncio.run, coroutine_task).result()
    except RuntimeError:
        return asyncio.run(coroutine_task)
