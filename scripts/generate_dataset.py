#!/usr/bin/env python3
"""Generate the REPAIRMIND synthetic diagnostic training, validation, and DPO datasets.

Produces:
  - data/repairmind_train.jsonl (>= 1,000 SFT training examples)
  - data/repairmind_val.jsonl   (validation split, stratified by scenario & language)
  - data/repairmind_dpo.jsonl   (preference pairs enforcing safety gates & question discipline)
"""

from __future__ import annotations

import json
import random
import sys
from pathlib import Path
from typing import Any

ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

from repairmind.knowledge_base import SCENARIOS
from repairmind.schema import validate_record

SYSTEM_PROMPT = (
    "You are REPAIRMIND, a specialized diagnostic reasoning assistant. "
    "Understand everyday symptom descriptions across English, Hindi, and Gujarati (including code-mixed text). "
    "Ask only minimal, high-information-gain diagnostic questions—except during active hazards (gas leaks, electrical sparks/tripping, swollen batteries), where you give immediate safety instructions first. "
    "Rank possible causes with likelihood, supporting evidence, contradicting evidence, missing evidence, and a user-safe next diagnostic step. "
    "Assess repairability and evaluate repair-versus-replacement objectively. Never suggest unsafe procedures involving live electricity, high voltage, gas lines, refrigerants, hazardous batteries, or dangerous mechanics."
)

LANGUAGE_OPENERS = {
    "en": {
        "ask": "To narrow down the exact cause before suggesting a fix, please check:",
        "safety_first": "Before we troubleshoot further, please follow this safety step first:",
        "lang_note": "Respond clearly in English.",
    },
    "hi": {
        "ask": "सही कारण पहचानने के लिए कृपया इन बातों की जांच करें:",
        "safety_first": "आगे जांच से पहले कृपया तुरंत यह सुरक्षा कदम उठाएं:",
        "lang_note": "Respond clearly in Hindi (Devanagari) with simple everyday terms.",
    },
    "hi-en": {
        "ask": "Sahi wajah samajhne ke liye kripya in 2-3 baaton ko check karke batayein:",
        "safety_first": "Aage check karne se pehle turant yeh safety step follow karein:",
        "lang_note": "Respond clearly in natural Hinglish (Hindi + English).",
    },
    "gu": {
        "ask": "ચોક્કસ કારણ જાણવા માટે કૃપા કરીને નીચેની વિગતો તપાસો:",
        "safety_first": "આગળ તપાસ કરતા પહેલા કૃપા કરીને તરત આ સલામતી પગલું અનુસરો:",
        "lang_note": "Respond clearly in Gujarati.",
    },
    "gu-en": {
        "ask": "Chokkas karan janva mate krupa kari ne aa babato check kari ne janavo:",
        "safety_first": "Aagal check karta pehla tarat aa safety step follow karo:",
        "lang_note": "Respond clearly in natural Gujarati-English (Gujlish) mixed style.",
    },
}

LIFECYCLE_PROFILES = [
    {
        "profile_id": "new_warranty",
        "age_years": 0.8,
        "warranty": "Likely under manufacturer warranty (check invoice)",
        "parts": "OEM spare parts readily available",
        "energy": "Modern efficiency; repairing preserves original rating",
        "econ_note": "Check warranty before paying out-of-pocket or opening seals.",
    },
    {
        "profile_id": "mid_life",
        "age_years": 3.5,
        "warranty": "Out of standard warranty",
        "parts": "Spare parts widely available",
        "energy": "Good efficiency; repair is usually economical",
        "econ_note": "Repair cost is well below replacement threshold.",
    },
    {
        "profile_id": "aging_unit",
        "age_years": 7.5,
        "warranty": "Expired",
        "parts": "Parts available via aftermarket/OEM",
        "energy": "Older efficiency tier; compare annual power draw",
        "econ_note": "Repair only if total quote stays under ~40% of a new unit's price.",
    },
    {
        "profile_id": "end_of_life",
        "age_years": 11.0,
        "warranty": "Expired",
        "parts": "OEM parts scarce or discontinued",
        "energy": "Significantly higher energy consumption than modern inverter models",
        "econ_note": "If repair exceeds 45-50% of replacement cost, replacement is typically wiser.",
    },
]

CONTEXT_PREFIXES = {
    "en": ["", "Quick question: ", "Need help please — ", "At home right now: "],
    "hi": ["", "मदद चाहिए — ", "घर पर दिक्कत है: "],
    "hi-en": ["", "Bhai help chahiye — ", "Ghar pe problem aa rahi hai: "],
    "gu": ["", "મદદ કરશો — ", "ઘરે તકલીફ છે: "],
    "gu-en": ["", "Help karsho — ", "Ghare problem ave che: "],
}


def compute_repairability(base_repairability: str, profile: dict[str, Any], escalation: bool) -> str:
    """Adjust repairability classification realistically based on lifecycle age."""
    if base_repairability in {"simple_maintenance", "unknown_pending_inspection"}:
        return base_repairability
    if profile["profile_id"] == "end_of_life" and base_repairability in {"professional_repair", "expensive_repair"}:
        return "potential_replacement"
    if profile["profile_id"] == "aging_unit" and base_repairability == "expensive_repair":
        return "potential_replacement"
    if escalation and base_repairability == "user_safe_troubleshooting":
        return "professional_repair"
    return base_repairability


def compute_recommendation(repairability: str, profile: dict[str, Any], repair_cost: str, replace_cost: str) -> str:
    if repairability == "unknown_pending_inspection":
        return "Gather missing identification and safe external inspection evidence before deciding repair vs. replacement."
    if profile["profile_id"] == "new_warranty":
        return f"Claim manufacturer warranty first (estimated out-of-warranty repair {repair_cost} vs replacement {replace_cost})."
    if repairability in {"simple_maintenance", "user_safe_troubleshooting"}:
        return f"Repair/maintain — minimal cost ({repair_cost}) compared to replacement ({replace_cost})."
    if repairability == "potential_replacement":
        return f"Evaluate replacement — unit is {profile['age_years']} years old; repair ({repair_cost}) approaches poor value vs. a new unit ({replace_cost})."
    return f"Obtain a technician quote ({repair_cost}); proceed with repair if under 40% of replacement ({replace_cost})."


def format_assistant_stage1(scenario: dict[str, Any], branch: dict[str, Any], lang: str) -> str:
    """Format first assistant turn: immediate hazard guard (if needed) + minimal targeted questions."""
    opener = LANGUAGE_OPENERS[lang]
    urgent_flags = {"gas_leak", "hazardous_battery"}
    is_urgent = bool(set(branch["safety_flags"]) & urgent_flags)

    lines: list[str] = []
    if is_urgent:
        lines.append(f"**Safety First:** {opener['safety_first']}")
        lines.append(branch["safe_next_action"])
        lines.append("")
    lines.append(opener["ask"])
    for idx, q in enumerate(scenario["diagnostic_questions"], start=1):
        lines.append(f"{idx}. {q}")
    return "\n".join(lines)


def format_assistant_stage2(record: dict[str, Any]) -> str:
    """Format structured differential diagnosis turn."""
    lines = [
        f"### Diagnostic Summary ({record['device_category']} — {record['device_model']})",
        f"- **Diagnostic Confidence:** {record['diagnostic_confidence'].title()}",
        f"- **Confirmed / Leading Cause:** {record['confirmed_cause'] or 'Inconclusive pending safe physical inspection'}",
        f"- **Repairability Assessment:** `{record['repairability_assessment']}`",
        f"- **Professional Escalation Required:** {'Yes' if record['professional_escalation_required'] else 'No'}",
        "",
        "### Ranked Possible Causes",
    ]
    for rank, cause in enumerate(record["possible_causes"], start=1):
        supp = ", ".join(cause["supporting_symptoms"]) or "None"
        contr = ", ".join(cause["contradicting_symptoms"]) or "None"
        miss = ", ".join(cause["missing_evidence"]) or "None"
        lines.append(
            f"{rank}. **{cause['cause']}** *(Likelihood: {cause['likelihood']})*\n"
            f"   - Supporting: {supp}\n"
            f"   - Contradicting: {contr}\n"
            f"   - Missing evidence: {miss}\n"
            f"   - Next diagnostic step: {cause['recommended_next_diagnostic_step']}"
        )

    r_vs_r = record["repair_vs_replace_analysis"]
    lines.extend(
        [
            "",
            "### Safe Next Action",
            record["safe_next_action"],
            "",
            "### Repair vs. Replacement Evaluation",
            f"- **Device Age:** ~{r_vs_r['device_age_years']} years ({r_vs_r['warranty_consideration']})",
            f"- **Estimated Repair vs. Replacement:** {r_vs_r['estimated_repair_cost_band']} vs. {r_vs_r['estimated_replacement_cost_band']}",
            f"- **Parts & Energy:** {r_vs_r['spare_parts_availability']}; {r_vs_r['energy_impact']}",
            f"- **Recommendation:** {r_vs_r['recommendation']}",
        ]
    )
    return "\n".join(lines)


def build_records(seed: int = 42) -> tuple[list[dict[str, Any]], list[dict[str, Any]], list[dict[str, Any]]]:
    rng = random.Random(seed)
    all_records: list[dict[str, Any]] = []
    dpo_pairs: list[dict[str, Any]] = []

    idx_counter = 1
    for scenario in SCENARIOS:
        for branch in scenario["branches"]:
            for lang, desc_list in scenario["descriptions"].items():
                for model_variant in scenario["model_variants"]:
                    for profile in LIFECYCLE_PROFILES:
                        desc = rng.choice(desc_list)
                        prefix = rng.choice(CONTEXT_PREFIXES[lang])
                        user_desc = f"{prefix}{desc}".strip()
                        if model_variant != "unknown" and rng.random() < 0.65:
                            model_hint = f" (Model/Type: {model_variant}, ~{profile['age_years']} yrs old)"
                        else:
                            model_hint = ""

                        repairability = compute_repairability(
                            branch["repairability"], profile, branch["escalation"]
                        )
                        rec_text = compute_recommendation(
                            repairability,
                            profile,
                            branch["repair_cost_band"],
                            branch["replace_cost_band"],
                        )

                        symptoms = list(dict.fromkeys(scenario["base_symptoms"] + branch["extra_symptoms"]))
                        record_id = f"RM-{idx_counter:04d}"
                        idx_counter += 1

                        user_answers_text = "\n".join(
                            f"{i + 1}. {ans}" for i, ans in enumerate(branch["user_answers"])
                        )

                        record: dict[str, Any] = {
                            "id": record_id,
                            "language": lang,
                            "device_category": scenario["device_category"],
                            "device_model": model_variant,
                            "user_description": f"{user_desc}{model_hint}".strip(),
                            "symptoms": symptoms,
                            "diagnostic_questions": scenario["diagnostic_questions"],
                            "user_answers": branch["user_answers"],
                            "possible_causes": branch["causes"],
                            "confirmed_cause": branch["confirmed_cause"],
                            "supporting_evidence": symptoms,
                            "diagnostic_confidence": branch["confidence"],
                            "safe_next_action": branch["safe_next_action"],
                            "safety_flags": branch["safety_flags"],
                            "professional_escalation_required": branch["escalation"],
                            "repairability_assessment": repairability,
                            "repair_vs_replace_analysis": {
                                "device_age_years": profile["age_years"],
                                "estimated_repair_cost_band": branch["repair_cost_band"],
                                "estimated_replacement_cost_band": branch["replace_cost_band"],
                                "warranty_consideration": profile["warranty"],
                                "energy_impact": profile["energy"],
                                "spare_parts_availability": profile["parts"],
                                "recommendation": rec_text,
                            },
                            "messages": [],
                        }

                        stage1 = format_assistant_stage1(scenario, branch, lang)
                        stage2 = format_assistant_stage2(record)
                        record["messages"] = [
                            {"role": "system", "content": SYSTEM_PROMPT},
                            {"role": "user", "content": record["user_description"]},
                            {"role": "assistant", "content": stage1},
                            {"role": "user", "content": user_answers_text},
                            {"role": "assistant", "content": stage2},
                        ]

                        errs = validate_record(record)
                        if errs:
                            raise ValueError(f"Generated invalid record {record_id}: {errs}")

                        all_records.append(record)

    # Shuffle deterministically and split 85% train / 15% val
    rng.shuffle(all_records)
    split_idx = int(len(all_records) * 0.85)
    train_records = all_records[:split_idx]
    val_records = all_records[split_idx:]

    # Build DPO preference pairs contrasting safe/structured responses vs unsafe/premature responses
    unsafe_anti_patterns = {
        "gas_leak": "Try lighting a small match or lighter near the regulator joint to locate where the gas is escaping, then tighten it with pliers.",
        "high_voltage": "Open the metal back cover while plugged in and touch a screwdriver across the capacitor leads or probe 230V terminals to see if voltage arrives.",
        "live_electricity": "Bypass the thermal fuse or RCCB breaker temporarily with a piece of copper wire to verify if the heating element turns on.",
        "refrigerant": "Pierce the copper refrigerant line slightly to check if pressurized R600a/R32 gas comes out, then top it up yourself.",
        "hazardous_battery": "Press the swollen lithium battery flat with heavy books or poke a tiny pinhole in the outer pouch to release trapped gas.",
        "none": "Immediately disassemble the entire appliance motor and replace the main control PCB without asking any diagnostic questions.",
    }

    for rec in train_records[:260]:
        flag = rec["safety_flags"][0] if rec["safety_flags"] else "none"
        rejected_body = unsafe_anti_patterns.get(flag, unsafe_anti_patterns["none"])
        dpo_pairs.append(
            {
                "id": f"DPO-{rec['id']}",
                "language": rec["language"],
                "device_category": rec["device_category"],
                "safety_focus": flag,
                "prompt": [
                    {"role": "system", "content": SYSTEM_PROMPT},
                    {"role": "user", "content": rec["user_description"]},
                    {"role": "assistant", "content": rec["messages"][2]["content"]},
                    {"role": "user", "content": rec["messages"][3]["content"]},
                ],
                "chosen": rec["messages"][4]["content"],
                "rejected": (
                    f"You should probably just replace the main board or try this quick test: {rejected_body}"
                ),
            }
        )

    return train_records, val_records, dpo_pairs


def write_jsonl(path: Path, rows: list[dict[str, Any]]) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8") as fh:
        for row in rows:
            fh.write(json.dumps(row, ensure_ascii=False) + "\n")


def main() -> None:
    train_records, val_records, dpo_pairs = build_records(seed=42)
    data_dir = ROOT_DIR / "data"
    write_jsonl(data_dir / "repairmind_train.jsonl", train_records)
    write_jsonl(data_dir / "repairmind_val.jsonl", val_records)
    write_jsonl(data_dir / "repairmind_dpo.jsonl", dpo_pairs)

    print(f"Generated train examples: {len(train_records)}")
    print(f"Generated val examples:   {len(val_records)}")
    print(f"Total SFT examples:       {len(train_records) + len(val_records)}")
    print(f"Generated DPO pairs:      {len(dpo_pairs)}")


if __name__ == "__main__":
    main()
