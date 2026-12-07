# Publishing REPAIRMIND to Ollama (And Reaching `ollama.com/library/repairmind`)

## 1. Reality Check: Community Namespace vs. Official Root Library

On `ollama.com`, there are two tiers of listings:
1. **Your Community Namespace (`ollama.com/krunalbhavsar7999/repairmind`):**
   - Self-service, open to every user, works immediately with `ollama push`.
   - Anyone worldwide can download and run your model with:
     ```bash
     ollama run krunalbhavsar7999/repairmind
     ```
2. **Official Curated Library (`ollama.com/library/repairmind` — like `ollama.com/library/bonsai-2`):**
   - Root `library/` models (`ollama run repairmind` without a username prefix) are **curated and promoted by the Ollama team**—there is no automated self-serve upload or GitHub PR form to put arbitrary models into `library/`.
   - Local users can still alias your model right away using:
     ```bash
     ollama cp krunalbhavsar7999/repairmind repairmind
     ollama run repairmind
     ```

---

## 2. Step-by-Step: Publish `krunalbhavsar7999/repairmind` Today

### Step 1: Train & Export GGUF on Free Google Colab T4
1. Open [`training/repairmind_colab_training.ipynb`](../training/repairmind_colab_training.ipynb) in Google Colab (T4 GPU runtime).
2. Run Phase 1 (`train_qlora_unsloth.py`) and Phase 2 (`train_dpo_unsloth.py`).
3. Download the exported `q4_k_m` GGUF file(s) into `./exports/`:
   - `exports/repairmind-1.7b-q4_k_m.gguf`
   - (optional) `exports/repairmind-4b-q4_k_m.gguf`

### Step 2: Create & Test Locally
*(Before running `Modelfile`, verify `./exports/repairmind-1.7b-q4_k_m.gguf` exists! If you only want to test the prompt-only baseline before Colab training, use `Modelfile.baseline` instead.)*

```bash
# Build default 1.7B tag under your namespace
ollama create krunalbhavsar7999/repairmind -f Modelfile
ollama create krunalbhavsar7999/repairmind:1.7b -f Modelfile

# Create local shorthand alias `repairmind`
ollama cp krunalbhavsar7999/repairmind repairmind

# Optional 4B tag
# ollama create krunalbhavsar7999/repairmind:4b -f Modelfile.4b

# Test locally
ollama run repairmind
```

Run the benchmark against your built model:
```bash
python3 benchmark/repairmind_bench.py --model krunalbhavsar7999/repairmind --output benchmark/repairmind_results.json
```

### Step 3: Authenticate Your CLI with `ollama.com`
1. Sign in via CLI:
   ```bash
   ollama signin
   ```
   *(Ollama `0.40+` opens a browser sign-in URL to link your machine to `krunalbhavsar7999` automatically. If asked for an SSH public key manually, copy `~/.ollama/id_ed25519.pub` or `/usr/share/ollama/.ollama/id_ed25519.pub` on Linux — or `C:\Users\<YourName>\.ollama\id_ed25519.pub` on Windows — into `https://ollama.com/settings/keys`. Note: `ollama push` uses the SSH public key, not an API token.)*

### Step 4: Push to the Ollama Registry
Or run the helper script `bash scripts/publish_ollama.sh`:
```bash
ollama push krunalbhavsar7999/repairmind
ollama push krunalbhavsar7999/repairmind:1.7b
# ollama push krunalbhavsar7999/repairmind:4b
```

### Step 5: Polish Your Ollama Model Page (Like `bonsai-2`)
On `https://ollama.com/krunalbhavsar7999/repairmind`:
- Copy [`docs/OLLAMA_MODEL_CARD.md`](OLLAMA_MODEL_CARD.md) (which uses full `https://github.com/Krunal-gif/repairmind/...` URLs so links do not 404 on `ollama.com`) into the **Model README** editor on `ollama.com`.
- Also publish your open-weights GGUF + LoRA adapters + `data/` + `benchmark/` on **Hugging Face** and **GitHub** under Apache 2.0 so Ollama users and researchers can audit weights and benchmark results.

---

## 3. Path to Official `ollama.com/library/repairmind` Inclusion

To earn curation into the root `library/` alongside models like `bonsai-2`:
1. Publish reproducible open weights (Hugging Face) + Apache 2.0 repo (GitHub) + `<username>/repairmind` on Ollama.
2. Publish transparent `REPAIRMIND-Bench` scores comparing fine-tuned `repairmind` vs. base `qwen3:1.7b` / `qwen3:4b`.
3. Build real community pull volume, technician feedback, and v1.0 real-world validated data.
4. Reach out to the Ollama team (via Ollama Discord / GitHub Discussions / partnership channels) presenting pull traction, benchmark differentiation, and clean Apache 2.0 licensing.
