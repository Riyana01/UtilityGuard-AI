# UtilityGuard AI ⚡
### Public Utility Bill & Meter Discrepancy Verification Assistant

> **Hackathon Prototype** | College AI Hackathon Project  
> Built with: **Google Gemini Vision API**, **Deterministic Python Rule Engines**, **ReportLab PDF Generator**, and **Streamlit**.

---

## 📌 Executive Summary

**UtilityGuard AI** assists electricity and water consumers in detecting **potential discrepancies** between billed utility statements and physical meter dial readings. It provides transparent, slab-wise tariff calculations, pinpoints possible root causes (such as meter-reader keystroke typos, estimated door-lock billing, or tariff slab leaps), explains findings in simple English and Tamil (with audio voice narration), and generates a downloadable PDF verification dossier.

> ⚠️ **IMPORTANT DISCLAIMER**: UtilityGuard AI is an educational verification assistant developed for a hackathon. It identifies possible discrepancies and anomalies for consumer awareness. It is **NOT** an official government auditor, legal determination, or proof of billing error. All tariff rates used are sample estimates and **MUST** be verified with your regional electricity/water utility board.

---

## 🏛️ Architecture: AI vs Rule-Based Division of Responsibility

| Module | Engine Type | Responsibility |
| :--- | :--- | :--- |
| **Vision / OCR Extraction** | **Gemini 2.5 Flash** | Multimodal extraction of consumer ID, bill number, units, and meter LCD digits. |
| **Human Verification** | **UI Form** | User reviews and can correct any OCR field before calculation. |
| **Arithmetic Calculation** | **Pure Python** | Units consumed, slab rates, fixed charges, electricity duty (strictly deterministic). |
| **Discrepancy Detection** | **Rule Engine** | Threshold comparison, digit transposition detection, slab leap detection. |
| **Bilingual Explainer** | **Gemini LLM** | Empathetic English & Tamil text explanations + grievance petition draft. |
| **Tamil Voice Narration** | **gTTS** | Spoken audio for rural/vernacular accessibility. |
| **Dossier Generator** | **ReportLab** | Audit-ready PDF summary with verification sign-off blocks. |
| **Regulatory Search** | **Tavily API** | Live utility gazettes and tariff order lookup. |

---

## 🚀 Quick Setup & Execution

### 1. Install Dependencies
```bash
pip install -r requirements.txt
```

### 2. Generate Demo Assets (Optional)
```bash
python generate_demo_assets.py
```

### 3. Run the Streamlit App
```bash
streamlit run app.py
```
Open [http://localhost:8501](http://localhost:8501) in your browser.

---

## 🎯 Demo Presets for Live Hackathon Pitch

The application comes with 3 built-in 1-click test scenarios in the sidebar:
1. **Sample 1: Digit Transposition Overbilling (4821 vs 4281)**  
   *Scenario:* A meter reader mistyped digits (4821 instead of 4281), artificially inflating consumption by 400 units and overcharging by ~₹1,700 across upper tariff slabs.
2. **Sample 2: Tariff Slab Jump Anomaly**  
   *Scenario:* A 70-unit variance pushed the consumer into the penalty >500 unit slab.
3. **Sample 3: Normal Verified Reading**  
   *Scenario:* Physical meter dial matches billed reading within 1-2% tolerance.

---

## 📊 Sample Tariff Configuration (`tariffs.json`)
The sample rates provided mirror standard domestic multi-slab billing (e.g. TANGEDCO LT-1A):
- **0 – 100 units**: ₹0.00 (Subsidized / Free)
- **101 – 200 units**: ₹2.25 / unit
- **201 – 400 units**: ₹4.50 / unit
- **401 – 500 units**: ₹6.00 / unit
- **Above 500 units**: ₹8.00 / unit
- **Fixed Meter Charge**: ₹50.00 | **Electricity Duty**: 5.0%

---

## 🛡️ Hackathon Deliverables Checklist
- [x] Streamlit App with dual image upload (`app.py`)
- [x] Multimodal Gemini Vision OCR Agent (`core/ocr_agent.py`)
- [x] Human-in-the-loop verification form
- [x] Deterministic calculation engine (`core/calculator.py`)
- [x] Rule-based discrepancy detector (`core/discrepancy_agent.py`)
- [x] Dual-language English & Tamil explanations (`core/explainer_agent.py`)
- [x] Tamil Text-to-Speech audio player (`core/tts_helper.py`)
- [x] Downloadable verification PDF dossier (`core/pdf_report.py`)
- [x] Tavily regulatory search (`core/tariff_research.py`)
- [x] 1-click demo scenario generator (`generate_demo_assets.py`)
- [x] Sample tariff configuration and disclaimers (`tariffs.json`)
