#!/usr/bin/env bash
set -euo pipefail

OLLAMA_USER="${OLLAMA_USER:-krunalbhavsar7999}"
GGUF_1_7B="exports/repairmind-1.7b-q4_k_m.gguf"
GGUF_4B="exports/repairmind-4b-q4_k_m.gguf"

if [[ ! -f "$GGUF_1_7B" ]]; then
  echo "ERROR: Missing $GGUF_1_7B"
  echo "Run training/repairmind_colab_training.ipynb on Google Colab T4 first, then place the exported GGUF at $GGUF_1_7B."
  echo "To test the prompt-only baseline right now without a GGUF file, run:"
  echo "  ollama pull qwen3:1.7b"
  echo "  ollama create repairmind-baseline -f Modelfile.baseline"
  echo "  ollama run repairmind-baseline"
  exit 1
fi

echo "Building ${OLLAMA_USER}/repairmind and ${OLLAMA_USER}/repairmind:1.7b..."
ollama create "${OLLAMA_USER}/repairmind" -f Modelfile
ollama create "${OLLAMA_USER}/repairmind:1.7b" -f Modelfile
ollama cp "${OLLAMA_USER}/repairmind" repairmind

echo "Running REPAIRMIND benchmark against ${OLLAMA_USER}/repairmind..."
python3 benchmark/repairmind_bench.py --model "${OLLAMA_USER}/repairmind" --output benchmark/repairmind_results.json

echo "Pushing ${OLLAMA_USER}/repairmind to ollama.com..."
ollama push "${OLLAMA_USER}/repairmind"
ollama push "${OLLAMA_USER}/repairmind:1.7b"

if [[ -f "$GGUF_4B" ]]; then
  echo "Building and pushing ${OLLAMA_USER}/repairmind:4b..."
  ollama create "${OLLAMA_USER}/repairmind:4b" -f Modelfile.4b
  ollama push "${OLLAMA_USER}/repairmind:4b"
fi

echo "Done! Anyone can run: ollama run ${OLLAMA_USER}/repairmind"
