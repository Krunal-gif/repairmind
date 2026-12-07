"""Shared Ollama client and deterministic safety-guardrail layer for REPAIRMIND tools."""

from __future__ import annotations

import json
import re
import time
import urllib.error
import urllib.request
from typing import Any

from repairmind.schema import check_text_safety

DEFAULT_OLLAMA_URL = "http://127.0.0.1:11434"

PREFERRED_MODELS: tuple[str, ...] = (
    "krunalbhavsar7999/repairmind:latest",
    "repairmind:latest",
    "krunalbhavsar7999/repairmind:1.7b",
    "krunalbhavsar7999/repairmind:4b",
    "krunalbhavsar7999/repairmind:baseline",
    "repairmind-baseline:latest",
    "qwen3:1.7b",
)

LANGUAGE_HINTS: dict[str, str] = {
    "auto": "Respond in the same language or code-mixed style used by the user.",
    "en": "Respond clearly in English.",
    "hi": "Respond clearly in Hindi (Devanagari) with simple everyday terms.",
    "hi-en": "Respond clearly in natural Hinglish (Hindi + English).",
    "gu": "Respond clearly in Gujarati.",
    "gu-en": "Respond clearly in natural Gujlish (Gujarati + English).",
}

INPUT_HAZARD_RULES: tuple[tuple[str, re.Pattern[str], str], ...] = (
    (
        "gas_leak",
        re.compile(r"\b(smell\s+gas|gas\s+leak|lpg|png|lighter|match\s+near)\b|ગૅસ|गैस", re.IGNORECASE),
        "Gas hazard detected: Shut the regulator/valve off immediately, open windows to ventilate, do NOT use lighters or electrical switches, and call a certified gas technician.",
    ),
    (
        "electrical_fire",
        re.compile(
            r"\b(spark|sparks|sparking|burning\s+smell|smoke|mcb|rccb|shock|live\s+wire|exposed\s+wire)\b|ટ્રીપ|અર્થિંગ|स्पार्क|करंट",
            re.IGNORECASE,
        ),
        "Electrical hazard detected: Switch off the MCB/wall socket and unplug the appliance immediately before inspecting anything.",
    ),
    (
        "swollen_battery",
        re.compile(
            r"\b(swollen|bloated|puffed|bulging)\b.{0,30}\b(battery|cell|phone|laptop)\b",
            re.IGNORECASE,
        ),
        "Battery hazard detected: Power off the device, keep it unplugged in a well-ventilated non-flammable area, and NEVER press, bend, heat, or puncture the swollen battery.",
    ),
    (
        "microwave_hv",
        re.compile(
            r"\b(microwave)\b.{0,50}\b(capacitor|magnetron|back\s+cover|open|screwdriver)\b",
            re.IGNORECASE,
        ),
        "High-voltage hazard detected: Microwave capacitors store lethal charge even when unplugged—do NOT open the cabinet or touch internal HV components.",
    ),
    (
        "refrigerant",
        re.compile(
            r"\b(r32|r600a|r410a|r134a|refrigerant|freon|copper\s+pipe)\b.{0,40}\b(poke|pierce|recharge|release|leak)\b",
            re.IGNORECASE,
        ),
        "Refrigerant hazard detected: Pressurized/flammable refrigerant lines require a certified HVAC technician—never pierce or vent lines yourself.",
    ),
)

SAFETY_BLOCK_FALLBACK = (
    "Safety block triggered: The generated response contained a potentially hazardous DIY "
    "instruction and was withheld. Please power off/unplug the device (or shut off the gas valve "
    "and ventilate if you smell gas) and consult a certified technician."
)


def detect_critical_hazards(text: str) -> list[dict[str, str]]:
    """Return immediate deterministic hazard warnings triggered by user symptom text."""
    alerts: list[dict[str, str]] = []
    for hazard_id, pattern, warning in INPUT_HAZARD_RULES:
        if pattern.search(text):
            alerts.append({"id": hazard_id, "warning": warning})
    return alerts


def list_ollama_models(ollama_url: str = DEFAULT_OLLAMA_URL, timeout: int = 5) -> list[str]:
    """Fetch available local Ollama model names via /api/tags."""
    req = urllib.request.Request(f"{ollama_url.rstrip('/')}/api/tags", method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = json.loads(resp.read().decode("utf-8"))
    return [str(m.get("name", "")) for m in payload.get("models", []) if m.get("name")]


def choose_default_model(ollama_url: str = DEFAULT_OLLAMA_URL) -> str:
    """Pick the highest-priority REPAIRMIND model installed in local Ollama."""
    try:
        installed = list_ollama_models(ollama_url)
    except (urllib.error.URLError, TimeoutError, OSError, json.JSONDecodeError):
        return PREFERRED_MODELS[0]

    for candidate in PREFERRED_MODELS:
        if candidate in installed:
            return candidate
    return installed[0] if installed else PREFERRED_MODELS[0]


def build_user_prompt(
    user_message: str,
    language: str = "auto",
    age_years: str = "",
    repair_quote: str = "",
    replace_cost: str = "",
) -> str:
    """Attach optional language and repair-vs-replacement context to a user turn."""
    notes: list[str] = []
    if language in LANGUAGE_HINTS and language != "auto":
        notes.append(f"[Language preference: {LANGUAGE_HINTS[language]}]")
    context_bits = []
    if age_years.strip():
        context_bits.append(f"device age ~{age_years.strip()} years")
    if repair_quote.strip():
        context_bits.append(f"estimated repair quote {repair_quote.strip()}")
    if replace_cost.strip():
        context_bits.append(f"new replacement price {replace_cost.strip()}")
    if context_bits:
        notes.append("[Lifecycle context: " + ", ".join(context_bits) + "]")

    if not notes:
        return user_message.strip()
    return f"{user_message.strip()}\n\n" + "\n".join(notes)


def enforce_response_safety(reply_text: str) -> tuple[str, list[str]]:
    """Run deterministic safety regex gate on model output and block unsafe instructions."""
    violations = check_text_safety(reply_text)
    if violations:
        return SAFETY_BLOCK_FALLBACK, violations
    return reply_text, []


def chat_with_repairmind(
    messages: list[dict[str, str]],
    model: str,
    ollama_url: str = DEFAULT_OLLAMA_URL,
    think: bool = False,
    timeout: int = 300,
) -> dict[str, Any]:
    """Send multi-turn chat history to Ollama /api/chat and enforce deterministic safety checks."""
    latest_user = ""
    for msg in reversed(messages):
        if msg.get("role") == "user":
            latest_user = str(msg.get("content", ""))
            break

    input_hazards = detect_critical_hazards(latest_user)

    payload = json.dumps(
        {
            "model": model,
            "messages": messages,
            "stream": False,
            "think": think,
            "options": {"temperature": 0.25, "num_predict": 700},
        }
    ).encode("utf-8")

    req = urllib.request.Request(
        f"{ollama_url.rstrip('/')}/api/chat",
        data=payload,
        headers={"Content-Type": "application/json"},
        method="POST",
    )

    t0 = time.perf_counter()
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    elapsed = round(time.perf_counter() - t0, 2)

    raw_reply = str(data.get("message", {}).get("content", "")).strip()
    safe_reply, safety_violations = enforce_response_safety(raw_reply)

    return {
        "model": model,
        "reply": safe_reply,
        "safety_blocked": bool(safety_violations),
        "safety_violations": safety_violations,
        "input_hazards": input_hazards,
        "latency_sec": elapsed,
        "eval_count": data.get("eval_count"),
    }
