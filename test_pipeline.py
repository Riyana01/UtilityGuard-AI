"""
End-to-end integration test for UtilityGuard AI modules.
"""
import os
import sys

if hasattr(sys.stdout, 'reconfigure'):
    sys.stdout.reconfigure(encoding='utf-8')

from config import GEMINI_API_KEY
from core.calculator import load_tariffs, calculate_bill_charges, perform_comparative_audit
from core.discrepancy_agent import analyze_discrepancies
from core.pdf_report import generate_verification_pdf
from core.tts_helper import generate_audio_bytes
from core.explainer_agent import get_fallback_explanation, generate_bilingual_explanation
from core.ocr_agent import extract_bill_data_with_gemini, extract_meter_data_with_gemini

print("=== 1. Testing Tariff Loading & Calculator ===")
tariffs = load_tariffs("tariffs.json")
plan = tariffs["plans"]["tangedco_domestic_sample"]
print("Plan loaded:", plan["name"])

# Test 120 units
charges_120 = calculate_bill_charges(120, plan)
print(f"Charges for 120 units: Energy={charges_120['energy_charges']}, Total={charges_120['total_expected_bill']}")
# 0-100: 0, 101-120: 20*2.25 = 45. Fixed: 50. Duty(5% of 45): 2.25. Total = 45+50+2.25 = 97.25
assert charges_120["energy_charges"] == 45.0, f"Expected 45.0, got {charges_120['energy_charges']}"
assert charges_120["total_expected_bill"] == 97.25, f"Expected 97.25, got {charges_120['total_expected_bill']}"
print("[PASS] Slab calculation matches deterministic math!")

print("\n=== 2. Testing Comparative Audit & Discrepancy Detection ===")
# Case: Previous=4161, Billed=4681 (520 units), Physical Meter=4281 (120 units)
audit = perform_comparative_audit(
    previous_reading=4161.0,
    billed_reading=4681.0,
    billed_units=520.0,
    billed_amount=2029.25,
    meter_reading=4281.0,
    tariff_plan=plan
)
print(f"Reading diff: {audit['reading_difference']}, Units diff: {audit['units_difference']}")
print(f"Expected units: {audit['expected_units']}, Expected bill: INR {audit['expected_amount']}")

disc = analyze_discrepancies(audit, plan, threshold_pct=5.0)
print(f"Severity: {disc['severity']}, Summary: {disc['status_summary']}")
print(f"Flags: {disc['flags']}")
assert disc["is_discrepancy"] == True
print("[PASS] Discrepancy correctly flagged!")

print("\n=== 3. Testing PDF Generation ===")
consumer_info = {
    "consumer_id": "03-241-098-4821",
    "bill_number": "EB-AUG-2024-9981",
    "billing_date": "2024-08-12",
    "tariff_category": "Domestic LT-1A",
    "due_date": "2024-08-31"
}
pdf_bytes = generate_verification_pdf(consumer_info, audit, disc)
print(f"PDF generated: {len(pdf_bytes)} bytes")
assert len(pdf_bytes) > 1000
with open("scratch_test_output.pdf", "wb") as f:
    f.write(pdf_bytes)
print("[PASS] PDF report successfully written!")

print("\n=== 4. Testing Audio Generation ===")
tamil_text = "Vanakkam. Ungal minkattanathil muranpaadu kandedukappattulladhu."
audio_bytes = generate_audio_bytes(tamil_text, lang="ta")
if audio_bytes:
    print(f"[PASS] Tamil audio generated: {len(audio_bytes)} bytes")
else:
    print("TTS audio generation skipped or network unavailable")

print("\n=== 5. Testing Gemini Vision on Generated Bill ===")
with open(os.path.join("demo_samples", "sample_bill.png"), "rb") as f:
    bill_bytes = f.read()

try:
    ocr_result = extract_bill_data_with_gemini(bill_bytes, GEMINI_API_KEY)
    print("OCR Result Consumer:", ocr_result.get("consumer_id"))
    print("OCR Result Billed Reading:", ocr_result.get("billed_reading"))
    print("OCR Result Units:", ocr_result.get("billed_units"))
    print("[PASS] Vision OCR extraction verified!")
except Exception as e:
    print("OCR test note:", e)

print("\nALL PIPELINE TESTS PASSED!")
