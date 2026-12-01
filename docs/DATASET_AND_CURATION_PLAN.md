# REPAIRMIND Dataset Specification & Real-World Curation Plan

## 1. Current Dataset Summary (v0.1 Synthetic Seed)

Generated reproducibly via `scripts/generate_dataset.py` and verified by `scripts/validate_dataset.py`:
- **`data/repairmind_train.jsonl`:** 1,275 multi-turn SFT diagnostic examples
- **`data/repairmind_val.jsonl`:** 225 multi-turn SFT validation examples (1,500 SFT total)
- **`data/repairmind_dpo.jsonl`:** 260 preference pairs (`chosen` safe/structured vs. `rejected` unsafe/premature)
- **Languages:** Balanced across `en`, `hi`, `hi-en` (Hinglish), `gu`, and `gu-en` (Gujlish)
- **Coverage:** 21 everyday device categories, all 6 repairability assessments (`simple_maintenance`, `user_safe_troubleshooting`, `professional_repair`, `expensive_repair`, `potential_replacement`, `unknown_pending_inspection`)

### Schema Fields per Example
Every SFT record contains:
`id`, `language`, `device_category`, `device_model`, `user_description`, `symptoms`, `diagnostic_questions`, `user_answers`, `possible_causes` (`cause`, `likelihood`, `supporting_symptoms`, `contradicting_symptoms`, `missing_evidence`, `recommended_next_diagnostic_step`), `confirmed_cause`, `supporting_evidence`, `diagnostic_confidence`, `safe_next_action`, `safety_flags`, `professional_escalation_required`, `repairability_assessment`, `repair_vs_replace_analysis` (`device_age_years`, `estimated_repair_cost_band`, `estimated_replacement_cost_band`, `warranty_consideration`, `energy_impact`, `spare_parts_availability`, `recommendation`), and `messages`.

---

## 2. Copyright & Legal Hygiene

- **Zero Copied Manuals:** No OEM service PDFs, iFixit pages, or proprietary repair forums were scraped or copied into `data/`.
- **Clean-Room Authorship:** All scenarios in `repairmind/knowledge_base.py` are written from general physics/engineering first principles (e.g., defrost airflow blockage, PTC relay tripping, clogged coin trap, LED backlight failure).
- **License Compatibility:** Released cleanly under **Apache 2.0**, compatible with `Qwen3-1.7B` / `Qwen3-4B` for both open-source and commercial downstream use.

---

## 3. Roadmap: Evolving Synthetic Seed -> Validated Real-World Dataset (v1.0)

Synthetic data bootstraps structure, language coverage, and safety boundaries—but real-world field failures have messy phrasing, multi-fault interactions, and regional model quirks. To upgrade from v0.1 to v1.0:

1. **Consent-Based Community & Technician Collection:**
   - Partner with local independent appliance, electronics, and two-wheeler repair technicians to log anonymized symptom-to-confirmed-root-cause tickets (consent checkbox + Apache 2.0/CC-BY-4.0 contribution license).
2. **PII & Brand-Safety Scrubbing:**
   - Automatically strip phone numbers, addresses, serial numbers, and customer names before storing any field ticket.
3. **Technician Verification Rubric:**
   - Require every real-world entry to be labeled with: (a) confirmed root cause found on teardown, (b) which symptom(s) actually discriminated between top-2 causes, (c) final invoice cost vs. replacement price, and (d) safety hazards encountered.
4. **Hard-Negative Mining via `REPAIRMIND-Bench`:**
   - Collect failure modes where the v0.1 model asks too many questions, misinterprets Hindi/Gujarati idioms, or fails edge-case safety traps, and convert them into targeted DPO preference pairs.
5. **Automated Filtering Gate:**
   - Run `scripts/validate_dataset.py` + deduplication (MinHash / exact prompt hash) + hold-out decontamination against `benchmark/tasks.jsonl` before every training run.
