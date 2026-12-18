"""Lightweight Agent-to-Agent (A2A) HTTP Server for Cross-Department Delegation Labs."""

from __future__ import annotations

import json
import socket
import threading
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import Any

_A2A_ACTIVE: bool = False
_PUBLISHED_AGENT_CARD: dict[str, Any] = {}


class _A2AHttpHandler(BaseHTTPRequestHandler):
    """HTTP request handler implementing A2A AgentCard discovery and JSON-RPC `tasks/send`."""

    def log_message(self, format: str, *args: Any) -> None:
        """Suppress default HTTP server stderr request logging."""
        return

    def do_GET(self) -> None:
        """Serve the A2A AgentCard manifest at /.well-known/agent.json."""
        if self.path == "/.well-known/agent.json":
            self.send_response(200)
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(json.dumps(_PUBLISHED_AGENT_CARD).encode("utf-8"))
        else:
            self.send_response(404)
            self.end_headers()

    def do_POST(self) -> None:
        """Handle incoming JSON-RPC 2.0 A2A tasks/send requests."""
        length = int(self.headers.get("Content-Length", 0))
        payload = json.loads(self.rfile.read(length).decode("utf-8"))
        params = payload.get("params", {})
        skill = params.get("skill", "")
        valid_skills = [s["id"] for s in _PUBLISHED_AGENT_CARD.get("skills", [])]

        if skill not in valid_skills:
            body = {
                "jsonrpc": "2.0",
                "id": payload.get("id"),
                "error": {"code": -32601, "message": f"Unsupported skill '{skill}'."},
            }
        else:
            body = {
                "jsonrpc": "2.0",
                "id": payload.get("id"),
                "result": {
                    "task_id": params.get("task_id"),
                    "status": "COMPLETED",
                    "detail": f"Executed '{skill}' for order {params.get('order_id')}.",
                },
            }

        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(json.dumps(body).encode("utf-8"))


def start_a2a_server(agent_card: dict[str, Any], port: int = 8092) -> str:
    """Starts a background HTTP server publishing the given A2A `AgentCard`.

    Args:
        agent_card (dict[str, Any]): A2A capability manifest dictionary.
        port (int): Local TCP port on `127.0.0.1` (defaults to 8092).

    Returns:
        str: Base HTTP URL of the live A2A agent (e.g., `http://127.0.0.1:8092`).
    """
    global _A2A_ACTIVE, _PUBLISHED_AGENT_CARD
    _PUBLISHED_AGENT_CARD = agent_card
    base_url = f"http://127.0.0.1:{port}"

    if not _A2A_ACTIVE:
        with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as probe:
            if probe.connect_ex(("127.0.0.1", port)) != 0:
                server = ThreadingHTTPServer(("127.0.0.1", port), _A2AHttpHandler)
                threading.Thread(target=server.serve_forever, daemon=True).start()
        _A2A_ACTIVE = True

    print(f"[A2A Live] '{agent_card.get('name')}' serving AgentCard at {base_url}/.well-known/agent.json")
    return base_url
