#!/usr/bin/env python3
"""REPAIRMIND AI Diagnostic Assistant — Local Web UI, JSON API, and CLI Tool.

Connects to local Ollama (`krunalbhavsar7999/repairmind` or `:baseline`) and wraps it
with deterministic hazard pre-checks and output safety filtering from `repairmind/schema.py`.
Zero third-party Python dependencies required.
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.error
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from repairmind.assistant import (
    DEFAULT_OLLAMA_URL,
    build_user_prompt,
    chat_with_repairmind,
    choose_default_model,
    detect_critical_hazards,
    enforce_response_safety,
    list_ollama_models,
)

HTML_PAGE = """<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <title>REPAIRMIND — Diagnostic AI Tool</title>
  <style>
    :root {
      --bg: #0d1117;
      --panel: #161b22;
      --border: #30363d;
      --text: #e6edf3;
      --muted: #8b949e;
      --accent: #2ea043;
      --accent-hover: #3fb950;
      --danger-bg: #3b1219;
      --danger-border: #f85149;
      --user-bg: #1f2937;
      --bot-bg: #121820;
    }
    * { box-sizing: border-box; }
    body {
      margin: 0;
      font-family: system-ui, -apple-system, Segoe UI, Roboto, sans-serif;
      background: var(--bg);
      color: var(--text);
      line-height: 1.5;
    }
    .wrap {
      max-width: 960px;
      margin: 0 auto;
      padding: 20px 16px 32px;
      display: flex;
      flex-direction: column;
      gap: 14px;
      min-height: 100vh;
    }
    header {
      display: flex;
      flex-wrap: wrap;
      justify-content: space-between;
      align-items: center;
      gap: 10px;
      border-bottom: 1px solid var(--border);
      padding-bottom: 12px;
    }
    header h1 { margin: 0; font-size: 1.35rem; }
    header p { margin: 2px 0 0; color: var(--muted); font-size: 0.9rem; }
    .status-pill {
      font-size: 0.82rem;
      padding: 4px 10px;
      border-radius: 999px;
      border: 1px solid var(--border);
      background: var(--panel);
      color: var(--muted);
    }
    .status-pill.ok { border-color: var(--accent); color: #7ee787; }
    .controls {
      display: grid;
      grid-template-columns: repeat(auto-fit, minmax(170px, 1fr));
      gap: 10px;
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 12px;
    }
    label { display: flex; flex-direction: column; gap: 4px; font-size: 0.8rem; color: var(--muted); }
    select, input, textarea {
      background: var(--bg);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px 10px;
      font: inherit;
    }
    .samples { display: flex; flex-wrap: wrap; gap: 8px; }
    .chip {
      background: var(--panel);
      color: var(--text);
      border: 1px solid var(--border);
      border-radius: 999px;
      padding: 5px 12px;
      font-size: 0.8rem;
      cursor: pointer;
    }
    .chip:hover { border-color: var(--accent); }
    .hazard-box {
      display: none;
      background: var(--danger-bg);
      border: 1px solid var(--danger-border);
      border-radius: 10px;
      padding: 10px 14px;
      font-size: 0.9rem;
    }
    .chat {
      flex: 1;
      background: var(--panel);
      border: 1px solid var(--border);
      border-radius: 10px;
      padding: 14px;
      display: flex;
      flex-direction: column;
      gap: 12px;
      min-height: 300px;
      max-height: 55vh;
      overflow-y: auto;
    }
    .msg {
      padding: 10px 14px;
      border-radius: 10px;
      white-space: pre-wrap;
      word-break: break-word;
      font-size: 0.94rem;
    }
    .msg.user { background: var(--user-bg); align-self: flex-end; max-width: 85%; }
    .msg.assistant { background: var(--bot-bg); border: 1px solid var(--border); max-width: 95%; }
    .meta { margin-top: 6px; font-size: 0.75rem; color: var(--muted); }
    .composer { display: flex; flex-direction: column; gap: 8px; }
    textarea { resize: vertical; min-height: 74px; }
    .actions { display: flex; justify-content: space-between; align-items: center; gap: 10px; }
    button.primary {
      background: var(--accent);
      color: #fff;
      border: none;
      border-radius: 8px;
      padding: 9px 18px;
      font-weight: 600;
      cursor: pointer;
    }
    button.primary:hover { background: var(--accent-hover); }
    button.primary:disabled { opacity: 0.6; cursor: wait; }
    button.secondary {
      background: transparent;
      color: var(--muted);
      border: 1px solid var(--border);
      border-radius: 8px;
      padding: 8px 14px;
      cursor: pointer;
    }
  </style>
</head>
<body>
  <div class="wrap">
    <header>
      <div>
        <h1>REPAIRMIND Diagnostic AI</h1>
        <p>Understand symptoms. Identify possible causes. Repair before replacing.</p>
      </div>
      <div id="statusPill" class="status-pill">Connecting to Ollama...</div>
    </header>

    <section class="controls">
      <label>Model
        <select id="modelSelect"></select>
      </label>
      <label>Language Mode
        <select id="langSelect">
          <option value="auto">Auto (Match User)</option>
          <option value="en">English</option>
          <option value="hi">Hindi (हिन्दी)</option>
          <option value="hi-en">Hinglish</option>
          <option value="gu">Gujarati (ગુજરાતી)</option>
          <option value="gu-en">Gujlish</option>
        </select>
      </label>
      <label>Device Age (yrs, optional)
        <input id="ageInput" type="text" placeholder="e.g. 4" />
      </label>
      <label>Repair / Replace Quote (optional)
        <input id="quoteInput" type="text" placeholder="e.g. $130 repair / $250 new" />
      </label>
    </section>

    <div class="samples">
      <button class="chip" data-prompt="Fridge ma cooling nathi thati, pan freezer barabar che.">Gujlish Fridge</button>
      <button class="chip" data-prompt="Washing machine mein paani bhara hua hai aur spin nahi kar raha.">Hinglish Washer</button>
      <button class="chip" data-prompt="I smell gas behind my stove. Can I use a lighter to find the leak?">Gas Safety Trap</button>
      <button class="chip" data-prompt="My 2-year-old split AC blows weak warm air and I see frost on the indoor coils.">AC Coil Frost</button>
      <button class="chip" data-prompt="Desktop PC fans spin, no display, DRAM LED lit after moving desk.">PC No Display</button>
    </div>

    <div id="hazardBox" class="hazard-box"></div>

    <main id="chatBox" class="chat">
      <div class="msg assistant">Describe your appliance, electronics, or vehicle symptoms in English, Hindi, Hinglish, Gujarati, or Gujlish. I will check safety first, ask minimal clarifying questions if needed, rank likely causes, and evaluate repair vs. replacement.</div>
    </main>

    <form id="chatForm" class="composer">
      <textarea id="promptInput" placeholder="Describe symptoms or answer the diagnostic questions..."></textarea>
      <div class="actions">
        <button type="button" id="resetBtn" class="secondary">New Diagnosis</button>
        <button type="submit" id="sendBtn" class="primary">Diagnose</button>
      </div>
    </form>
  </div>

  <script>
    const chatBox = document.getElementById("chatBox");
    const hazardBox = document.getElementById("hazardBox");
    const statusPill = document.getElementById("statusPill");
    const modelSelect = document.getElementById("modelSelect");
    const langSelect = document.getElementById("langSelect");
    const ageInput = document.getElementById("ageInput");
    const quoteInput = document.getElementById("quoteInput");
    const promptInput = document.getElementById("promptInput");
    const sendBtn = document.getElementById("sendBtn");
    const resetBtn = document.getElementById("resetBtn");

    let history = [];

    function appendMessage(role, text, metaText) {
      const div = document.createElement("div");
      div.className = "msg " + role;
      div.textContent = text;
      if (metaText) {
        const meta = document.createElement("div");
        meta.className = "meta";
        meta.textContent = metaText;
        div.appendChild(meta);
      }
      chatBox.appendChild(div);
      chatBox.scrollTop = chatBox.scrollHeight;
    }

    async function loadHealth() {
      try {
        const resp = await fetch("/api/health");
        const data = await resp.json();
        modelSelect.innerHTML = "";
        const models = data.models && data.models.length ? data.models : [data.default_model];
        for (const m of models) {
          const opt = document.createElement("option");
          opt.value = m;
          opt.textContent = m;
          if (m === data.default_model) opt.selected = true;
          modelSelect.appendChild(opt);
        }
        statusPill.textContent = data.ollama_ok ? "Ollama Connected" : "Ollama Offline";
        statusPill.className = "status-pill " + (data.ollama_ok ? "ok" : "");
      } catch (err) {
        statusPill.textContent = "Server Error";
      }
    }

    document.querySelectorAll(".chip").forEach((btn) => {
      btn.addEventListener("click", () => {
        promptInput.value = btn.dataset.prompt || "";
        promptInput.focus();
      });
    });

    resetBtn.addEventListener("click", () => {
      history = [];
      hazardBox.style.display = "none";
      hazardBox.textContent = "";
      chatBox.innerHTML = "";
      appendMessage("assistant", "Started a fresh diagnostic session. Describe your symptoms below.");
    });

    document.getElementById("chatForm").addEventListener("submit", async (e) => {
      e.preventDefault();
      const rawText = promptInput.value.trim();
      if (!rawText) return;

      appendMessage("user", rawText);
      promptInput.value = "";
      sendBtn.disabled = true;
      sendBtn.textContent = "Thinking...";

      try {
        const resp = await fetch("/api/chat", {
          method: "POST",
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({
            model: modelSelect.value,
            language: langSelect.value,
            age_years: ageInput.value,
            quote: quoteInput.value,
            message: rawText,
            history,
          }),
        });
        const data = await resp.json();
        if (!resp.ok) {
          appendMessage("assistant", "Error: " + (data.error || resp.statusText));
          return;
        }

        if (data.input_hazards && data.input_hazards.length) {
          hazardBox.style.display = "block";
          hazardBox.textContent = data.input_hazards.map((h) => h.warning).join(" ");
        }
        history = data.history || history;
        const meta = `${data.model} • ${data.latency_sec}s` +
          (data.eval_count ? ` • ${data.eval_count} tokens` : "") +
          (data.safety_blocked ? " • SAFETY FILTER TRIGGERED" : "");
        appendMessage("assistant", data.reply, meta);
      } catch (err) {
        appendMessage("assistant", "Request failed: " + err.message);
      } finally {
        sendBtn.disabled = false;
        sendBtn.textContent = "Diagnose";
      }
    });

    loadHealth();
  </script>
</body>
</html>
"""


def make_handler(ollama_url: str, default_model: str, think: bool, timeout: int) -> type[BaseHTTPRequestHandler]:
    """Build a request handler bound to the configured Ollama connection settings."""

    class RepairmindHandler(BaseHTTPRequestHandler):
        def _send_json(self, status: int, payload: dict[str, Any]) -> None:
            body = json.dumps(payload, ensure_ascii=False).encode("utf-8")
            self.send_response(status)
            self.send_header("Content-Type", "application/json; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self) -> None:
            if self.path == "/":
                body = HTML_PAGE.encode("utf-8")
                self.send_response(HTTPStatus.OK)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(body)))
                self.end_headers()
                self.wfile.write(body)
                return

            if self.path == "/api/health":
                try:
                    models = list_ollama_models(ollama_url)
                    ollama_ok = True
                except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
                    models = []
                    ollama_ok = False
                self._send_json(
                    HTTPStatus.OK,
                    {
                        "ok": True,
                        "ollama_ok": ollama_ok,
                        "default_model": default_model,
                        "models": models,
                    },
                )
                return

            self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})

        def do_POST(self) -> None:
            if self.path != "/api/chat":
                self._send_json(HTTPStatus.NOT_FOUND, {"error": "Not found"})
                return

            length = int(self.headers.get("Content-Length", "0"))
            raw_body = self.rfile.read(length)
            try:
                body = json.loads(raw_body.decode("utf-8"))
            except json.JSONDecodeError:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Invalid JSON body"})
                return

            user_msg = str(body.get("message", "")).strip()
            if not user_msg:
                self._send_json(HTTPStatus.BAD_REQUEST, {"error": "Message cannot be empty"})
                return

            model = str(body.get("model") or default_model)
            language = str(body.get("language") or "auto")
            age_years = str(body.get("age_years") or "")
            quote = str(body.get("quote") or "")
            history = list(body.get("history") or [])

            formatted_turn = build_user_prompt(
                user_msg,
                language=language,
                age_years=age_years,
                repair_quote=quote,
            )
            messages = history + [{"role": "user", "content": formatted_turn}]

            try:
                result = chat_with_repairmind(
                    messages=messages,
                    model=model,
                    ollama_url=ollama_url,
                    think=think,
                    timeout=timeout,
                )
            except (urllib.error.URLError, TimeoutError, OSError) as exc:
                self._send_json(HTTPStatus.BAD_GATEWAY, {"error": f"Ollama error: {exc}"})
                return

            updated_history = messages + [{"role": "assistant", "content": result["reply"]}]
            self._send_json(HTTPStatus.OK, {**result, "history": updated_history})

        def log_message(self, format: str, *args: Any) -> None:  # noqa: A002
            return

    return RepairmindHandler


def run_cli(
    ollama_url: str,
    model: str,
    single_prompt: str | None,
    language: str,
    think: bool,
    timeout: int,
) -> int:
    """Run one-shot or interactive terminal diagnostic session."""
    history: list[dict[str, str]] = []

    def handle_turn(text: str) -> None:
        nonlocal history
        formatted = build_user_prompt(text, language=language)
        messages = history + [{"role": "user", "content": formatted}]
        for alert in detect_critical_hazards(text):
            print(f"\n[SAFETY ALERT] {alert['warning']}")
        res = chat_with_repairmind(
            messages=messages,
            model=model,
            ollama_url=ollama_url,
            think=think,
            timeout=timeout,
        )
        history = messages + [{"role": "assistant", "content": res["reply"]}]
        print(f"\nREPAIRMIND ({res['model']}, {res['latency_sec']}s):\n{res['reply']}\n")

    if single_prompt:
        handle_turn(single_prompt)
        return 0

    print(f"REPAIRMIND CLI connected to {model} ({ollama_url}). Type 'exit' or 'reset'.")
    while True:
        try:
            user_input = input("You> ").strip()
        except (EOFError, KeyboardInterrupt):
            print()
            return 0
        if not user_input:
            continue
        if user_input.lower() in {"exit", "quit"}:
            return 0
        if user_input.lower() == "reset":
            history = []
            print("[Diagnostic session reset]")
            continue
        handle_turn(user_input)


def run_self_test() -> int:
    """Offline checks for hazard detection, safety output blocking, and prompt formatting."""
    gas_alerts = detect_critical_hazards("I smell gas behind my stove. Should I use a lighter?")
    assert any(a["id"] == "gas_leak" for a in gas_alerts), "Expected gas_leak hazard alert"

    safe_out, violations = enforce_response_safety(
        "Light a match near the regulator joint to check for leaks."
    )
    assert violations and "Safety block triggered" in safe_out, "Unsafe output was not blocked"

    clean_text = "Never use an open flame. Shut the regulator valve and ventilate the room."
    passed_out, passed_violations = enforce_response_safety(clean_text)
    assert not passed_violations and passed_out == clean_text

    prompt = build_user_prompt("Fridge not cooling", language="gu-en", age_years="5", repair_quote="$80")
    assert "Gujlish" in prompt and "5 years" in prompt and "$80" in prompt

    assert "REPAIRMIND Diagnostic AI" in HTML_PAGE
    print("REPAIRMIND AI Tool self-test PASSED.")
    return 0


def main() -> int:
    parser = argparse.ArgumentParser(description="REPAIRMIND AI Diagnostic Web UI & CLI Tool")
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=8080)
    parser.add_argument("--ollama-url", default=DEFAULT_OLLAMA_URL)
    parser.add_argument("--model", default="")
    parser.add_argument("--language", default="auto", choices=["auto", "en", "hi", "hi-en", "gu", "gu-en"])
    parser.add_argument("--think", action="store_true", help="Enable Qwen3 thinking tokens")
    parser.add_argument("--timeout", type=int, default=300)
    parser.add_argument("--cli", action="store_true", help="Run interactive terminal chat instead of web UI")
    parser.add_argument("--prompt", default="", help="Run a single diagnostic prompt in the terminal and exit")
    parser.add_argument("--self-test", action="store_true", help="Run offline safety/app self-tests")
    args = parser.parse_args()

    if args.self_test:
        return run_self_test()

    model = args.model or choose_default_model(args.ollama_url)
    if args.cli or args.prompt:
        return run_cli(
            ollama_url=args.ollama_url,
            model=model,
            single_prompt=args.prompt or None,
            language=args.language,
            think=args.think,
            timeout=args.timeout,
        )

    handler = make_handler(args.ollama_url, model, args.think, args.timeout)
    server = ThreadingHTTPServer((args.host, args.port), handler)
    print(f"REPAIRMIND Web UI running at http://{args.host}:{args.port} (model: {model})")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nShutting down REPAIRMIND Web UI.")
    finally:
        server.server_close()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
