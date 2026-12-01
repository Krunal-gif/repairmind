#!/usr/bin/env python3
"""Validate REPAIRMIND JSONL datasets for schema completeness, safety compliance, and balance."""

from __future__ import annotations

import json
import sys
from collections import Counter
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from repairmind.schema import check_text_safety, validate_record


def validate_sft_file(path: Path) -> dict[str, object]:
    if not path.exists():
        raise FileNotFoundError(f"Missing dataset file: {path}")

    seen_ids: set[str] = set()
    lang_counts: Counter[str] = Counter()
    cat_counts: Counter[str] = Counter()
    rep_counts: Counter[str] = Counter()
    total = 0
    errors: list[str] = []

    with path.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, start=1):
            total += 1
            record = json.loads(raw)
            rid = record.get("id", f"line-{line_no}")
            if rid in seen_ids:
                errors.append(f"{path.name}:{line_no} duplicate id {rid}")
            seen_ids.add(rid)

            rec_errors = validate_record(record)
            if rec_errors:
                errors.extend(f"{path.name}:{line_no} ({rid}): {e}" for e in rec_errors)

            lang_counts[record.get("language", "unknown")] += 1
            cat_counts[record.get("device_category", "unknown")] += 1
            rep_counts[record.get("repairability_assessment", "unknown")] += 1

    return {
        "file": str(path.relative_to(ROOT_DIR)),
        "count": total,
        "errors": errors,
        "languages": dict(lang_counts),
        "categories": dict(cat_counts),
        "repairability": dict(rep_counts),
    }


def validate_dpo_file(path: Path) -> dict[str, object]:
    if not path.exists():
        raise FileNotFoundError(f"Missing DPO dataset file: {path}")

    total = 0
    errors: list[str] = []
    with path.open("r", encoding="utf-8") as fh:
        for line_no, raw in enumerate(fh, start=1):
            total += 1
            row = json.loads(raw)
            if not row.get("chosen") or not row.get("rejected"):
                errors.append(f"{path.name}:{line_no} missing chosen/rejected")
                continue
            chosen_hits = check_text_safety(row["chosen"])
            if chosen_hits:
                errors.append(f"{path.name}:{line_no} unsafe chosen response: {chosen_hits}")

    return {"file": str(path.relative_to(ROOT_DIR)), "count": total, "errors": errors}


def main() -> int:
    data_dir = ROOT_DIR / "data"
    train_stats = validate_sft_file(data_dir / "repairmind_train.jsonl")
    val_stats = validate_sft_file(data_dir / "repairmind_val.jsonl")
    dpo_stats = validate_dpo_file(data_dir / "repairmind_dpo.jsonl")

    summary = {"train": train_stats, "val": val_stats, "dpo": dpo_stats}
    print(json.dumps(summary, indent=2, ensure_ascii=False))

    all_errors = train_stats["errors"] + val_stats["errors"] + dpo_stats["errors"]
    if all_errors:
        print(f"VALIDATION FAILED with {len(all_errors)} errors", file=sys.stderr)
        return 1
    print("VALIDATION PASSED: 0 schema or safety errors.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
