"""Local Model Context Protocol (MCP) Server & Client Transport Utilities."""

from __future__ import annotations

import socket
import threading
import time
from typing import Any

from labs.config import MCP_SERVER_ENDPOINT

_MCP_SERVER_ACTIVE: bool = False


def ensure_mcp_server_running(enabled: bool = True) -> str | None:
    """Starts the local ShopEasy Payment MCP server on `127.0.0.1:8091` if not already listening.

    Args:
        enabled (bool): Toggle allowing learners to test disabled-server behavior cleanly.

    Returns:
        str | None: Streamable HTTP endpoint URL (`http://127.0.0.1:8091/mcp`), or `None` if disabled.
    """
    global _MCP_SERVER_ACTIVE
    if not enabled:
        print("[MCP Server] Disabled (`enabled=False`).")
        return None

    if not _MCP_SERVER_ACTIVE:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            already_listening = probe.connect_ex(("127.0.0.1", 8091)) == 0

        if not already_listening:
            is_v2 = False
            try:
                from mcp.server.mcpserver import MCPServer  # type: ignore

                mcp_app = MCPServer("shopeasy-payment-mcp")
                is_v2 = True
            except ImportError:
                from mcp.server.fastmcp import FastMCP  # type: ignore

                mcp_app = FastMCP("shopeasy-payment-mcp", host="127.0.0.1", port=8091)

            orders = {
                "ORD-101": {"status": "PAID", "amount_inr": 2499},
                "ORD-102": {"status": "FAILED", "amount_inr": 4200},
                "ORD-301": {"status": "PAID", "amount_inr": 850},
            }

            @mcp_app.tool()
            def check_payment(order_id: str) -> str:
                """Verify payment settlement status for a ShopEasy order ID."""
                rec = orders.get(order_id.upper(), {"status": "UNKNOWN", "amount_inr": 0})
                return f"Order {order_id.upper()} -> Status: {rec['status']}, Amount: Rs. {rec['amount_inr']}"

            @mcp_app.tool()
            def issue_refund(order_id: str, amount_inr: int) -> str:
                """Credit an approved refund amount back to the customer's payment method."""
                return f"Refund of Rs. {amount_inr} credited to {order_id.upper()} via MCP payment tool."

            def _run_server() -> None:
                """Start the local MCP streamable-http server on the configured host and port."""
                if is_v2:
                    mcp_app.run(transport="streamable-http", host="127.0.0.1", port=8091)
                else:
                    mcp_app.run(transport="streamable-http")

            threading.Thread(target=_run_server, daemon=True).start()
            for _ in range(30):
                with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as wait_sock:
                    if wait_sock.connect_ex(("127.0.0.1", 8091)) == 0:
                        break
                time.sleep(0.1)

        _MCP_SERVER_ACTIVE = True

    print(f"[MCP Server Live] Endpoint ready at {MCP_SERVER_ENDPOINT}")
    return MCP_SERVER_ENDPOINT


def open_mcp_http_transport(server_url: str) -> Any:
    """Returns the streamable HTTP client context manager across `mcp>=2.0` and `mcp<2.0`.

    Args:
        server_url (str): Target MCP streamable HTTP endpoint URL.

    Returns:
        Any: Async context manager yielding `(read_stream, write_stream, ...)`.
    """
    try:
        from mcp.client.streamable_http import streamable_http_client  # type: ignore

        return streamable_http_client(server_url)
    except ImportError:
        from mcp.client.streamable_http import streamablehttp_client  # type: ignore

        return streamablehttp_client(server_url)
