# Master Prompt — UtilityGuard AI (Public Utility Bill & Meter Discrepancy Assistant)

You are an AI coding agent. Build a working prototype of **"UtilityGuard AI"** — a college hackathon project. Follow the specification below exactly. This is a **1-day hackathon MVP**, so prioritize a working end-to-end demo over polish.

## Project Summary
UtilityGuard AI helps electricity/water consumers understand why their utility bill increased and detect **possible discrepancies** between the physical meter reading and the billed reading. It is NOT a tool that officially proves government billing errors — always frame results as "possible discrepancy" / "verification assistant," never as legal proof.

## Core User Flow
1. User uploads two images: a utility bill photo and a current meter photo.
2. System extracts structured data from both images using a vision/OCR model.
3. User reviews and can edit/correct the extracted values (OCR is never 100% trusted).
4. System calculates units consumed (current reading − previous reading).
5. System applies a rule-based tariff/slab calculation to compute the expected bill amount.
6. System compares: billed reading vs meter-photo reading vs calculated expected amount.
7. System flags discrepancies (e.g., mismatch beyond a threshold like 5%).
8. System generates possible reasons for the discrepancy (meter misread, estimated billing, OCR error, genuine high consumption, tariff slab miscalculation).
9. System explains the result in simple Tamil/English.
10. System generates a downloadable PDF "verification-ready" summary report.

## Architecture — Build These Modules
- **Input Module**: handles image upload + validation (file type, basic quality check).
- **OCR/Vision Agent**: calls a vision-capable LLM API (or OCR library) to extract fields — bill number, billing period, previous reading, current (billed) reading, units, tariff slab, amount — from the bill photo, and actual current reading from the meter photo.
- **Verification Module**: UI step where the user confirms or edits extracted values before anything downstream uses them.
- **Calculation Engine** (pure Python, rule-based, NOT LLM): computes units consumed and expected charges.
- **Tariff Rule Engine** (pure Python, rule-based, NOT LLM): applies slab-wise tariff rates from a config/dict. Use clearly-labeled SAMPLE rates and include a visible disclaimer that real tariff rates must be verified against the official utility board before production use. Never let the LLM invent tariff numbers.
- **Discrepancy Detection Agent** (rule-based logic, e.g. percentage-mismatch threshold): compares billed reading vs meter-photo reading vs calculated values and flags mismatches.
- **Explanation Agent** (LLM): converts the technical discrepancy result into a plain-language explanation in Tamil and English. The LLM only explains — it never does arithmetic and never asserts an official/legal finding.
- **Tamil/Voice Interface** (optional/stretch): Tamil text output, optionally text-to-speech.
- **Report Generator**: produces a PDF summary (extracted values, calculation table, discrepancy flag, disclaimer) using a Python PDF library.

## Critical Rule: AI vs Rule-Based Split
- **LLM/vision model does**: OCR/field extraction from images, natural-language explanation generation, categorizing possible reasons for a discrepancy in user-friendly terms.
- **Plain Python/rule engine does**: all arithmetic (units consumed, expected bill amount), tariff slab calculation, discrepancy threshold logic, PDF generation.
- **Never let the LLM**: perform the actual billing calculation, invent tariff rates, or claim an "official" or "proven" billing error. All numeric results must come from deterministic code, and all outward claims must be phrased as "possible discrepancy."

## Recommended Tech Stack
- **Python** for all backend logic (calculation engine, rule engine).
- **Streamlit** for a fast, simple UI (image upload widgets, verification form, results display, PDF download button).
- **Vision-capable LLM API** (e.g., Claude or GPT vision) for OCR/field extraction — more robust across varied real-world bill formats than plain OCR libraries; Tesseract OCR as a fallback/offline option.
- **LLM API** for the explanation step (same or separate call from OCR).
- **Rule engine**: plain Python functions + a dict/JSON-based tariff table — deterministic and auditable, no hallucination risk.
- **PDF generation**: `reportlab` or `fpdf2` for the summary report.

## MVP Scope for Demo (build these first, in order)
1. Streamlit app skeleton with two image upload widgets (bill, meter).
2. Vision API call to extract structured fields from each image (return as JSON).
3. Editable verification form pre-filled with extracted values.
4. Calculation engine: units consumed + expected amount via sample tariff table.
5. Discrepancy comparison + flag logic with a configurable threshold.
6. Explanation Agent call: generate a short Tamil + English explanation of the result.
7. Display results clearly in the UI (extracted data, calculation, flag, explanation).

## Stretch Features (only if time remains)
- PDF report download.
- Simple bar/line chart of past months' bills vs current bill.
- OCR confidence score displayed to the user.
- Text-to-speech for the Tamil explanation.

## Hard Constraints
- Do not claim the system officially proves a utility billing error — always use language like "possible discrepancy" or "verification assistant."
- Do not hardcode real/current tariff rates as if they are authoritative — label them as sample data requiring verification against the official utility board.
- Keep the entire build realistic and completable by a small team in ~1 day.
- All monetary/unit calculations must be traceable to deterministic Python code, never to an LLM response.

## Deliverable
A runnable Streamlit app (`app.py` + supporting modules) implementing the MVP scope above, with clear code comments, a sample tariff config file, and a short README explaining setup and the disclaimer about sample tariff data.
