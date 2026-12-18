"""Offline Local Ollama Dev Tutor Web UI (Gradio) for Self-Learning Trainees."""

from __future__ import annotations

import json
import urllib.error
import urllib.request
from typing import Any

from labs.config import DEFAULT_MODEL_NAME, OLLAMA_BASE_URL

CURRICULUM_SYSTEM_PROMPT = (
    "You are the ShopEasy Offline AI Engineering Tutor. You help developers learn LangChain, "
    "LangGraph, Qdrant vector databases, Arize Phoenix OpenTelemetry tracing, Model Context Protocol (MCP), "
    "Agent-to-Agent (A2A) protocols, and Pydantic structured outputs. Give concise, accurate, runnable Python answers."
)


def _extract_plain_text(content: Any) -> str:
    """Converts Gradio Chatbot message content (str or content-block list) into plain text."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts: list[str] = []
        for item in content:
            if isinstance(item, dict) and "text" in item:
                parts.append(str(item["text"]))
            elif isinstance(item, str):
                parts.append(item)
        return "\n".join(parts)
    return str(content)


def fetch_installed_ollama_models() -> list[str]:
    """Queries local Ollama `/api/tags` to list all downloaded LLM models."""
    try:
        with urllib.request.urlopen(f"{OLLAMA_BASE_URL}/api/tags", timeout=3) as response:
            payload = json.loads(response.read().decode("utf-8"))
            names = [m["name"] for m in payload.get("models", []) if "name" in m]
            return sorted(set(names)) if names else [DEFAULT_MODEL_NAME]
    except Exception:
        return [DEFAULT_MODEL_NAME]


def _refresh_dropdown_choices(current_value: str | None = None) -> dict[str, Any]:
    """Returns a Gradio dropdown update with the latest installed Ollama models."""
    import gradio as gr  # type: ignore

    models = fetch_installed_ollama_models()
    chosen = current_value if (current_value and current_value in models) else (
        DEFAULT_MODEL_NAME if DEFAULT_MODEL_NAME in models else models[0]
    )
    return gr.update(choices=models, value=chosen)


def query_local_ollama_tutor(
    user_question: str,
    chat_history: list[dict[str, Any]],
    selected_model: str,
    tutor_mode: str,
) -> tuple[str, list[dict[str, str]]]:
    """Sends a sanitized chat turn to the selected local Ollama model and appends the reply."""
    if not user_question.strip():
        return "", chat_history

    sys_prompt = (
        CURRICULUM_SYSTEM_PROMPT
        if tutor_mode == "ShopEasy Curriculum Tutor"
        else "You are a helpful senior Python and AI engineering assistant. Provide concise, accurate code examples."
    )

    sanitized_history: list[dict[str, str]] = []
    for msg in chat_history or []:
        role = str(msg.get("role", ""))
        text = _extract_plain_text(msg.get("content", "")).strip()
        if role in {"user", "assistant"} and text:
            sanitized_history.append({"role": role, "content": text})

    ollama_messages = [
        {"role": "system", "content": sys_prompt},
        *sanitized_history,
        {"role": "user", "content": user_question.strip()},
    ]
    request_body = json.dumps(
        {"model": selected_model, "messages": ollama_messages, "stream": False}
    ).encode("utf-8")

    try:
        req = urllib.request.Request(
            url=f"{OLLAMA_BASE_URL}/api/chat",
            data=request_body,
            headers={"Content-Type": "application/json"},
            method="POST",
        )
        with urllib.request.urlopen(req, timeout=180) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            assistant_reply = data.get("message", {}).get("content", "No response returned by Ollama.")
    except urllib.error.HTTPError as http_err:
        err_detail = http_err.read().decode("utf-8", errors="ignore")
        assistant_reply = f"[Ollama HTTP {http_err.code}] {err_detail or http_err.reason}"
    except Exception as exc:
        assistant_reply = f"[Ollama Error: {exc}] Verify local Ollama is running on {OLLAMA_BASE_URL}."

    updated_history = [
        *sanitized_history,
        {"role": "user", "content": user_question.strip()},
        {"role": "assistant", "content": assistant_reply},
    ]
    return "", updated_history


def launch_tutor_app(port: int = 7860) -> None:
    """Builds and launches the Gradio Offline Dev Tutor web interface on `127.0.0.1`."""
    import gradio as gr  # type: ignore

    installed_models = fetch_installed_ollama_models()
    default_choice = DEFAULT_MODEL_NAME if DEFAULT_MODEL_NAME in installed_models else installed_models[0]

    with gr.Blocks(title="ShopEasy Offline Dev Tutor") as demo:
        gr.Markdown("# ShopEasy Offline AI Dev Tutor\nSelect any locally installed Ollama model and ask your question.")
        with gr.Row():
            model_dropdown = gr.Dropdown(
                choices=installed_models,
                value=default_choice,
                allow_custom_value=True,
                label="Installed Local Ollama Model",
            )
            mode_radio = gr.Radio(
                choices=["ShopEasy Curriculum Tutor", "General Python / Coding Help"],
                value="ShopEasy Curriculum Tutor",
                label="Assistant Persona",
            )
            refresh_btn = gr.Button("Refresh Models")

        chatbot = gr.Chatbot(height=420, label="Local Offline Chat")
        question_box = gr.Textbox(placeholder="Ask about LangGraph StateGraph, Qdrant, MCP ClientSession, A2A, or Python...", label="Your Question")
        with gr.Row():
            send_btn = gr.Button("Ask Local LLM", variant="primary")
            clear_btn = gr.Button("Clear Chat")

        demo.load(fn=_refresh_dropdown_choices, inputs=[model_dropdown], outputs=[model_dropdown])
        refresh_btn.click(fn=_refresh_dropdown_choices, inputs=[model_dropdown], outputs=[model_dropdown])
        send_btn.click(fn=query_local_ollama_tutor, inputs=[question_box, chatbot, model_dropdown, mode_radio], outputs=[question_box, chatbot])
        question_box.submit(fn=query_local_ollama_tutor, inputs=[question_box, chatbot, model_dropdown, mode_radio], outputs=[question_box, chatbot])
        clear_btn.click(fn=lambda: [], outputs=chatbot)

    demo.launch(server_name="127.0.0.1", server_port=port, inbrowser=False)


if __name__ == "__main__":
    launch_tutor_app()
