# REPAIRMIND

> **Understand symptoms. Identify possible causes. Repair before replacing.**

**REPAIRMIND** is an offline, multilingual diagnostic assistant for everyday home appliances, electronics, and light vehicles. Built on **Qwen3 (1.7B)** (`Q4_K_M`, `1.4 GB`) for CPU-friendly local execution via **Ollama**, REPAIRMIND prioritizes **safety gates**, **minimal targeted triage questions**, **evidence-calibrated cause ranking**, and **repair-vs-replacement evaluation**.

## Quickstart

```bash
# Pull & run default (:latest)
ollama pull krunalbhavsar7999/repairmind
ollama run krunalbhavsar7999/repairmind

# Or run the explicit baseline tag
ollama run krunalbhavsar7999/repairmind:baseline
```

## Available Tags

| Tag | Base | Size | Context | Status |
| :--- | :--- | :--- | :--- | :--- |
| `latest` / `baseline` | `qwen3:1.7b` (`Q4_K_M`) | `1.4 GB` | `4096` (40K native) | Published prompt-guided diagnostic model |
| `1.7b` / `4b` | `Qwen3-1.7B` / `4B` (QLoRA + DPO) | — | `4096` / `8192` | Fine-tuned GGUF pipeline in GitHub repo |

## Key Capabilities

1. **Multilingual & Code-Mixed Understanding (5 Language Modes):** English (`en`), Hindi (`hi`), Hinglish (`hi-en`), Gujarati (`gu`), and Gujlish (`gu-en` — e.g., *"Fridge ma cooling nathi thati, pan freezer barabar che"*).
2. **Strict Safety-First Guardrails:** Issues immediate shutdown/ventilation/escalation warnings for gas leaks, electrical sparks/burning odors, tripping MCB/RCCB breakers, swollen lithium batteries, microwave HV capacitors, and pressurized refrigerants.
3. **Minimal Targeted Triage:** Asks 2–3 high-information-gain diagnostic questions when symptoms are incomplete before listing causes.
4. **Evidence-Calibrated Cause Ranking:** Ranks candidate causes with supporting symptoms, contradicting symptoms, missing evidence, and safe next steps.
5. **Repairability & Repair-vs-Replacement Analysis:** Evaluates device age, repair-to-replacement cost ratio, warranty status, energy efficiency, and spare-part availability.

## Local Web UI, CLI & Source Repository

For the full dataset (`1,500` SFT + `260` DPO pairs), zero-dependency local Web UI / CLI safety wrapper (`app/repairmind_web.py`), `REPAIRMIND-Bench` evaluation harness, and Google Colab T4 fine-tuning notebook:

- **GitHub Repository:** https://github.com/Krunal-gif/repairmind
- **Colab QLoRA + DPO Notebook:** https://github.com/Krunal-gif/repairmind/blob/main/training/repairmind_colab_training.ipynb
- **Safety & Schema Rules:** https://github.com/Krunal-gif/repairmind/blob/main/repairmind/schema.py
- **License:** Apache License 2.0 / MIT (https://github.com/Krunal-gif/repairmind/blob/main/LICENSE)
