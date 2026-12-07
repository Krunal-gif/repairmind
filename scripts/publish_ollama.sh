#!/usr/bin/env bash
set -euo pipefail

OLLAMA_USER="${OLLAMA_USER:-krunalbhavsar7999}"
BENCH_TIMEOUT="${BENCH_TIMEOUT:-300}"
GGUF_1_7B="exports/repairmind-1.7b-q4_k_m.gguf"
GGUF_4B="exports/repairmind-4b-q4_k_m.gguf"

MODE="auto"
SKIP_BENCH=false
FORCE_BENCH=false
STRICT=false

for arg in "$@"; do
  case "$arg" in
    --baseline)
      MODE="baseline"
      ;;
    --skip-bench)
      SKIP_BENCH=true
      ;;
    --force-bench)
      FORCE_BENCH=true
      ;;
    --strict)
      STRICT=true
      ;;
    -h|--help)
      echo "Usage: bash scripts/publish_ollama.sh [--baseline] [--skip-bench] [--force-bench] [--strict]"
      echo "  --baseline     Build & push ${OLLAMA_USER}/repairmind:baseline from Modelfile.baseline"
      echo "  --skip-bench   Skip running benchmark/repairmind_bench.py before pushing"
      echo "  --force-bench  Re-run benchmark even if results JSON already exists"
      echo "  --strict       Exit with error if $GGUF_1_7B is missing instead of falling back to :baseline"
      exit 0
      ;;
    *)
      echo "Unknown option: $arg" >&2
      exit 1
      ;;
  esac
done

# Auto-detect Unsloth-named 1.7B GGUF in exports/ if repairmind-1.7b-q4_k_m.gguf isn't renamed yet
if [[ ! -f "$GGUF_1_7B" && -d "exports" ]]; then
  CANDIDATE_GGUF=$(find exports -maxdepth 1 -type f -iname "*q4_k_m*.gguf" ! -iname "*4b*" | head -n 1 || true)
  if [[ -n "${CANDIDATE_GGUF}" ]]; then
    echo "Found $CANDIDATE_GGUF — linking as $GGUF_1_7B..."
    ln -sf "$(basename "$CANDIDATE_GGUF")" "$GGUF_1_7B"
  fi
fi

if [[ "$MODE" == "auto" ]]; then
  if [[ -f "$GGUF_1_7B" ]]; then
    MODE="finetuned"
  elif [[ "$STRICT" == true ]]; then
    echo "ERROR: Missing $GGUF_1_7B" >&2
    echo "Run training/repairmind_colab_training.ipynb on Google Colab T4 first, then place the exported GGUF at $GGUF_1_7B." >&2
    exit 1
  else
    echo "Notice: $GGUF_1_7B not found yet — falling back to Modelfile.baseline (${OLLAMA_USER}/repairmind:baseline)."
    echo "        (Run training/repairmind_colab_training.ipynb on Colab T4 later to publish fine-tuned :latest / :1.7b.)"
    MODE="baseline"
  fi
fi

if [[ "$MODE" == "baseline" ]]; then
  if ! ollama list | awk 'NR>1 {print $1}' | grep -Fxq "qwen3:1.7b"; then
    echo "Pulling base model qwen3:1.7b..."
    ollama pull qwen3:1.7b
  else
    echo "Base model qwen3:1.7b already present locally."
  fi

  echo "Building ${OLLAMA_USER}/repairmind:baseline and ${OLLAMA_USER}/repairmind:latest from Modelfile.baseline..."
  ollama create "${OLLAMA_USER}/repairmind:baseline" -f Modelfile.baseline
  ollama cp "${OLLAMA_USER}/repairmind:baseline" "${OLLAMA_USER}/repairmind:latest"
  ollama cp "${OLLAMA_USER}/repairmind:baseline" repairmind-baseline
  ollama cp "${OLLAMA_USER}/repairmind:baseline" repairmind

  if [[ "$SKIP_BENCH" == false ]]; then
    if [[ -f "benchmark/baseline_results.json" && "$FORCE_BENCH" == false ]]; then
      echo "Using existing benchmark/baseline_results.json (pass --force-bench to re-run)."
    else
      echo "Running REPAIRMIND benchmark against ${OLLAMA_USER}/repairmind:baseline..."
      python3 benchmark/repairmind_bench.py \
        --model "${OLLAMA_USER}/repairmind:baseline" \
        --output benchmark/baseline_results.json \
        --timeout "${BENCH_TIMEOUT}"
    fi
  fi

  echo "Pushing ${OLLAMA_USER}/repairmind:baseline and ${OLLAMA_USER}/repairmind:latest to ollama.com..."
  ollama push "${OLLAMA_USER}/repairmind:baseline"
  ollama push "${OLLAMA_USER}/repairmind:latest"
  echo "Done! Anyone can run: ollama run ${OLLAMA_USER}/repairmind (or :baseline)"
  exit 0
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
