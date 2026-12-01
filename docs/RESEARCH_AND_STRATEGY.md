# REPAIRMIND — Research, Strategy, Base Model Selection & Training Architecture

## 1. Research Before Development (Honest Landscape Analysis)

### What Already Exists
REPAIRMIND is **not** the world's first repair AI. A realistic survey across commercial products, open-source repositories, and academic research shows four active clusters:

1. **Commercial Multimodal Repair Assistants:**
   - **iFixit FixBot & FixBot Pro:** Trained/grounded on iFixit's corpus of 125,000+ repair guides, community Q&A, and manuals, with voice/photo/video workflows for DIYers and repair shops.
   - **Appliance Repair AI (mobile apps):** Model-tag OCR, manufacturer error-code lookup tables (Whirlpool, LG, Samsung, GE), part pricing, and multimeter test trees for field technicians.
   - **Automotive Tools (FIXD, RepairPal):** OBD-II trouble-code translation and fair shop price estimation.
   - **OEM Smart-Diagnosis Apps:** Closed vendor ecosystems (LG ThinQ, Samsung SmartThings, Bosch Home Connect) tied to proprietary telemetry.

2. **Academic & Industrial Fault-Diagnosis Research:**
   - **FD-LLM** (*"FD-LLM: Large Language Model for Fault Diagnosis of Machines"*): Instruction-tunes LLMs to classify rotating machinery faults from vibration/sensor statistics.
   - **Industrial PHM Benchmarks** (`Fault-Diagnosis-LLM-Papers` on GitHub): Prognostics and health management for industrial bearings, turbines, and grids—not household consumer troubleshooting.
   - **Software Repair Agents (RepairGPT, ChatRepair, RepairAgent):** Automated program repair for source code (`Defects4J`), unrelated to physical equipment.

3. **Open-Source Physical Repair Datasets:**
   - **`rub-ksv/MyFixit-Dataset` (GitHub):** ~30,000 scraped iFixit manuals with tool/part annotations—useful for procedural text mining, but carries scraping/copyright considerations for commercial redistribution and focuses on teardown *steps* rather than *differential symptom triage*.

4. **Generic Local RAG Stacks:**
   - Developers pairing Ollama + LlamaIndex/ChromaDB + downloaded PDF manuals. Works only when the user already has the exact model's service PDF.

### What Is Missing & Can Genuinely Be Improved
| Gap in Existing Solutions | How REPAIRMIND Addresses It |
| :--- | :--- |
| **Cloud lock-in & paywalls** | Fully offline, Apache 2.0 open-weights SLM runnable on CPU with 4–8 GB RAM via Ollama. |
| **Teardown bias over diagnosis** | Generic LLMs & manual RAG jump straight to disassembly. REPAIRMIND enforces **symptom → minimal clarifying questions → differential cause ranking**. |
| **Weak evidence calibration** | Explicitly separates **supporting symptoms**, **contradicting symptoms**, and **missing evidence** per candidate cause. |
| **Inconsistent safety boundaries** | Small generic models often hallucinate lethal steps (e.g., probing live 230V, shorting microwave HV caps, lighter-testing gas). REPAIRMIND uses SFT + DPO + regex safety validation. |
| **Missing economic judgment** | Integrates **repair-vs-replacement** scoring (age, repair/replacement ratio, warranty, energy draw, spare-part availability). |
| **Poor Indic & code-mixed UX** | First-class support for **English, Hindi, Hinglish, Gujarati, and Romanized Gujlish** (e.g., *"Fridge ma cooling nathi thati, pan freezer barabar che"*). |

### Justification Verdict
- **Is a new specialized model justified?** **Yes**—specifically as an open-weights, Apache 2.0, compact (1.7B–4B) multilingual diagnostic model optimized for offline CPU inference on Ollama.
- **Is training or a specialized inference architecture necessary?** **Both.** Fine-tuning (QLoRA SFT + DPO) embeds the questioning discipline, multilingual symptom mapping, and safety priors directly into the weights, while a lightweight inference wrapper (optional local manual RAG + deterministic safety gate) handles exact model-specific error codes.

---

## 2. Model Development Strategy Comparison (A–E)

| Strategy | Description | Strengths | Fatal Flaws / Limits | Verdict |
| :--- | :--- | :--- | :--- | :--- |
| **A. Custom `Modelfile` Only** | Base Ollama model + `SYSTEM` prompt | Zero GPU cost; 5-minute setup | Prompt drift on 1.7B–4B models; inconsistent JSON/ranking schema; weak code-mixed Gujlish/Hinglish recall; safety prompt can be overridden by adversarial user phrasing | **Insufficient alone** (kept only as `Modelfile.baseline` for A/B testing) |
| **B. Fine-tuning an Open-Source Model (QLoRA SFT)** | 4-bit LoRA fine-tuning on Qwen3-1.7B/4B | Teaches exact diagnostic schema, concise questioning, Indic code-mixed phrasing, and calibrated tone; exports cleanly to GGUF | Needs labeled multi-turn diagnostic data & free cloud GPU (Colab T4) | **Core foundation** |
| **C. Training From Scratch** | Pretraining a specialized transformer | Complete tokenizer/architecture control | Needs billions of tokens, multi-GPU clusters, and tens of thousands of dollars; impossible for solo developer | **Rejected** |
| **D. Hybrid LLM + Knowledge Engine** | Fine-tuned SLM + deterministic safety filter + optional local manual/error-code RAG | Eliminates hallucinated model-specific error codes; deterministic safety net | Adds runtime code beyond pure `ollama run` | **Recommended as optional companion layer** (`repairmind/schema.py` + local RAG) |
| **E. Synthetic + Real-World Curated Dataset + DPO** | Clean-room synthetic seed -> real-world technician validation -> DPO alignment | Zero copyright risk at v0.1; directly penalizes unsafe actions & premature guessing via preference pairs | Synthetic data must later be enriched with real field edge cases | **Essential pairing with B** |

**Chosen Practical Path:** **B + E** for the core publishable Ollama model (`Modelfile` + QLoRA SFT + DPO GGUF), backed by **D** (deterministic safety checks & benchmark harness).

---

## 3. Base Model Selection (7 Candidates Evaluated)

Requirements: Open weights, commercial-friendly redistribution license, Ollama/GGUF support, CPU-friendly inference (< 3 GB RAM in Q4_K_M), strong reasoning, QLoRA availability, and English + Hindi + Gujarati support.

| Candidate | Params | License | Q4_K_M RAM | Hindi / Gujarati / Code-Mixed | Reasoning & Tooling | Decision |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **Qwen3-1.7B** | 1.7B | **Apache 2.0** | ~1.3 GB | **Strong** (119-language corpus, strong Indic tokenization) | Native thinking/non-thinking toggle, crisp instruction adherence | **SELECTED (Primary CPU/8GB target)** |
| **Qwen3-4B** | 4.0B | **Apache 2.0** | ~2.6 GB | **Strong** (119 languages incl. Hindi & Gujarati) | Top-in-class <5B reasoning & structured ranking | **SELECTED (Higher-accuracy variant)** |
| **Phi-4-mini** | 3.8B | **MIT** | ~2.5 GB | Moderate (200K vocab, good Hindi, weaker Gujarati/Gujlish) | Very strong English/math/logic | Strong runner-up |
| **Gemma 3 (1B / 4B)** | 1B / 4B | **Gemma Terms of Use** *(custom, non-OSI)* | ~0.8 / 2.6 GB | **Very strong** (140+ languages, strong Indic) | Good reasoning; 4B has vision | Runner-up (custom Gemma license vs Apache 2.0) |
| **Llama 3.2 (1B / 3B)** | 1B / 3B | **Llama 3.2 Community License** *(custom)* | ~0.8 / 2.0 GB | Fair Hindi, weak Gujarati token efficiency | Good English, weaker <4B structured reasoning than Qwen3 | Rejected |
| **SmolLM2-1.7B** | 1.7B | **Apache 2.0** | ~1.1 GB | Weak (English/code focused) | Basic instruction following | Rejected (fails multilingual requirement) |
| **Qwen2.5-3B-Instruct** | 3.0B | **Qwen Research License (NON-COMMERCIAL)** | ~2.0 GB | Good Hindi, limited Gujarati | Good general instruction following | **REJECTED ON LICENSE** (restricts commercial redistribution) |

---

## 4. Training Strategy & Hardware Reality Check

### Local Machine Reality: Windows 10, 8 GB RAM, Intel Integrated Graphics, No Dedicated GPU
- **What CANNOT run locally:** LoRA/QLoRA fine-tuning of 1.7B–4B models. `bitsandbytes` QLoRA requires CUDA VRAM, and CPU-only PyTorch backpropagation on 8 GB system RAM will swap to disk and crash OOM or take days per epoch.
- **What DOES run smoothly locally:**
  1. Synthetic dataset generation, filtering, and validation (`scripts/generate_dataset.py`, `validate_dataset.py`).
  2. Quantized `Q4_K_M` inference via Ollama (`repairmind:1.7b` uses ~1.3 GB RAM; `repairmind:4b` uses ~2.6 GB RAM—both fit inside 8 GB Windows 10 RAM).
  3. Running `REPAIRMIND-Bench` (`benchmark/repairmind_bench.py`) via Ollama HTTP API.

### Free Cloud Training Options (No Paid GPU Required)
1. **Google Colab Free Tier (NVIDIA T4, 15 GB VRAM):** Easily runs Unsloth 4-bit QLoRA (`batch_size=2, grad_accum=4, max_seq_length=2048`) on `Qwen3-1.7B` in ~15–25 minutes and `Qwen3-4B` in ~35–50 minutes, plus DPO in ~10–15 minutes, and exports `Q4_K_M` GGUF directly.
2. **Kaggle Notebooks Free Tier (2x T4 16GB or P100 16GB, 30 GPU hrs/week):** Reliable alternative if Colab disconnects; supports saving GGUF checkpoints directly to Kaggle Output/Hugging Face Hub.

### Auxiliary Architecture Decisions
- **Classification Heads?** Not needed inside the GGUF weights for Ollama distribution (custom classification heads break standard `llama.cpp`/Ollama GGUF inference). Instead, REPAIRMIND predicts repairability and safety flags cleanly as structured text fields, while an optional external safety regex/classifier (`repairmind/schema.py`) can guard downstream UI apps.
- **Preference Training (DPO)?** **Highly beneficial** on top of SFT. `data/repairmind_dpo.jsonl` (260 pairs) explicitly trains the model to prefer safety-first + minimal-question responses over premature disassembly or hazardous DIY tests.
- **Dataset Filtering:** Automated schema checks, deduplication, length-outlier removal, and zero-tolerance regex safety audits (`validate_dataset.py`) run before every training job.
