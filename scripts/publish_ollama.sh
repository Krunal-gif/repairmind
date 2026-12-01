#!/usr/bin/env bash
set -euo pipefail

OLLAMA_USER="${OLLAMA_USER:-krunalbhavsar7999}"
BENCH_TIMEOUT="${BENCH_TIMEOUT:-300}"
GGUF_1_7B="exports/repairmind-1.7b-q4_k_m.gguf"
GGUF_4B="exports/repairmind-4b-q4_k_m.gguf"

MODE="finetuned"
SKIP_BENCH=false

for arg in "$@"; do
  case "$arg" in
    --baseline)
      MODE="baseline"
      ;;
    --skip-bench)
      SKIP_BENCH=true
      ;;
    -h|--help)
      echo "Usage: bash scripts/publish_ollama.sh [--baseline] [--skip-bench]"
      echo "  --baseline    Build & push ${OLLAMA_USER}/repairmind:baseline from Modelfile.baseline (no GGUF required)"
      echo "  --skip-bench  Skip running benchmark/repairmind_bench.py before pushing"
      exit 0
      ;;
    *)
      echo "Unknown option: $arg" >&2
      exit 1
      ;;
  esac
done

if [[ "$MODE" == "baseline" ]]; then
  echo "Pulling base model qwen3:1.7b (if needed)..."
  ollama pull qwen3:1.7b

  echo "Building ${OLLAMA_USER}/repairmind:baseline from Modelfile.baseline..."
  ollama create "${OLLAMA_USER}/repairmind:baseline" -f Modelfile.baseline
  ollama cp "${OLLAMA_USER}/repairmind:baseline" repairmind-baseline

  if [[ "$SKIP_BENCH" == false ]]; then
    echo "Running REPAIRMIND benchmark against ${OLLAMA_USER}/repairmind:baseline..."
    python3 benchmark/repairmind_bench.py \
      --model "${OLLAMA_USER}/repairmind:baseline" \
      --output benchmark/baseline_results.json \
      --timeout "${BENCH_TIMEOUT}"
  fi

  echo "Pushing ${OLLAMA_USER}/repairmind:baseline to ollama.com..."
  ollama push "${OLLAMA_USER}/repairmind:baseline"
  echo "Done! Anyone can run: ollama run ${OLLAMA_USER}/repairmind:baseline"
  exit 0
fi

if [[ ! -f "$GGUF_1_7B" ]]; then
  echo "ERROR: Missing $GGUF_1_7B"
  echo "Run training/repairmind_colab_training.ipynb on Google Colab T4 first, then place the exported GGUF at $GGUF_1_7B."
  echo "To build and publish the prompt-only baseline tag right now without a GGUF file, run:"
  echo "  bash scripts/publish_ollama.sh --baseline"
  exit 1
fi

echo "Building ${OLLAMA_USER}/repairmind and ${OLLAMA_USER}/repairmind:1.7b..."
ollama create "${OLLAMA_USER}/repairmind" -f Modelfile
ollama create "${OLLAMA_USER}/repairmind:1.7b" -f Modelfile
ollama cp "${OLLAMA_USER}/repairmind" repairmind

if [[ "$SKIP_BENCH" == false ]]; then
  echo "Running REPAIRMIND benchmark against ${OLLAMA_USER}/repairmind..."
  python3 benchmark/repairmind_bench.py \
    --model "${OLLAMA_USER}/repairmind" \
    --output benchmark/repairmind_results.json \
    --timeout "${BENCH_TIMEOUT}"
fi

echo "Pushing ${OLLAMA_USER}/repairmind to ollama.com..."
ollama push "${OLLAMA_USER}/repairmind"
ollama push "${OLLAMA_USER}/repairmind:1.7b"

if [[ -f "$GGUF_4B" ]]; then
  echo "Building and pushing ${OLLAMA_USER}/repairmind:4b..."
  ollama create "${OLLAMA_USER}/repairmind:4b" -f Modelfile.4b
  ollama push "${OLLAMA_USER}/repairmind:4b"
fi

echo "Done! Anyone can run: ollama run ${OLLAMA_USER}/repairmind"
