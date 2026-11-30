"""
Rule-Based Discrepancy Detection & Root-Cause Analysis Agent.

Strictly deterministic rule logic (no LLM hallucination).
Identifies mismatch flags, thresholds, digit transposition, and slab-leap anomalies.
"""
from typing import Dict, Any, List


def is_digit_transposition(num1: float, num2: float) -> bool:
    """Detects if two numbers are likely digit transpositions (e.g. 4821 vs 4281)."""
    s1 = str(int(num1))
    s2 = str(int(num2))
    if len(s1) == len(s2) and sorted(s1) == sorted(s2) and s1 != s2:
        return True
    return False


def detect_slab_boundary_crossing(
    billed_units: float,
    expected_units: float,
    tariff_plan: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Determines if the discrepancy pushed the consumer into a higher tariff slab bracket.
    """
    slabs = tariff_plan.get("slabs", [])
    boundaries = [s.get("min_unit", 0) for s in slabs if s.get("min_unit", 0) > 0]

    crossed_boundaries = []
    for b in boundaries:
        if expected_units <= b < billed_units:
            crossed_boundaries.append(b)

    has_crossed = len(crossed_boundaries) > 0
    return {
        "slab_jump_detected": has_crossed,
        "crossed_thresholds": crossed_boundaries,
        "explanation": (
            f"The billed units ({billed_units}) crossed tariff threshold(s) {crossed_boundaries} "
            f"which does not appear reached based on the physical meter ({expected_units} units). "
            f"This triggered higher slab rate brackets!"
            if has_crossed else "No artificial slab jump detected."
        )
    }


def analyze_discrepancies(
    audit_data: Dict[str, Any],
    tariff_plan: Dict[str, Any],
    threshold_pct: float = 5.0
) -> Dict[str, Any]:
    """
    Analyzes comparative audit data and returns categorized flags and diagnostic reasons.
    """
    billed_reading = audit_data["billed_reading"]
    meter_reading = audit_data["meter_reading"]
    reading_diff = audit_data["reading_difference"]
    units_diff = audit_data["units_difference"]
    amount_diff = audit_data["amount_difference"]
    pct_variance = audit_data["percentage_variance_units"]

    flags: List[str] = []
    possible_reasons: List[Dict[str, str]] = []
    severity = "NORMAL"  # NORMAL, INFO, WARNING, CRITICAL

    # 1. Check for physical impossibility (Billed Reading > Meter Reading)
    # If the utility billed 4500, but meter only shows 4200 today, it is impossible for the meter to have reached 4500 in the past!
    if reading_diff > 0 and abs(pct_variance) >= threshold_pct:
        severity = "WARNING" if abs(pct_variance) < 15.0 else "CRITICAL"
        flags.append("POTENTIAL_OVERBILLING")
        possible_reasons.append({
            "category": "Meter Reader Transposition / Typo",
            "title": "Possible Meter Misread or Typo",
            "detail": (
                f"The physical meter currently shows {meter_reading}, but the bill states {billed_reading} "
                f"({reading_diff:+.1f} units higher). Meter readers manual entry typos are common."
            ),
            "likelihood": "High"
        })
        possible_reasons.append({
            "category": "Estimated or Average Billing",
            "title": "Estimated/Door-Lock Billing Cycle",
            "detail": (
                "If the meter reader could not access your premises or skipped physical reading, "
                "the utility board may have applied an estimated average based on past cycles."
            ),
            "likelihood": "Medium"
        })

    # 2. Check for Digit Transposition (e.g. 5214 vs 5124)
    if is_digit_transposition(billed_reading, meter_reading):
        flags.append("DIGIT_TRANSPOSITION_DETECTED")
        severity = "CRITICAL"
        possible_reasons.insert(0, {
            "category": "Typographical Transposition",
            "title": "Probable Digit Swap in Utility Entry",
            "detail": (
                f"Billed reading ({billed_reading}) and Meter reading ({meter_reading}) "
                f"share the exact same digits in a rearranged sequence! "
                f"This strongly suggests a human keystroke transposition."
            ),
            "likelihood": "Very High"
        })

    # 3. Check for Meter Reading Ahead (Meter Photo Taken Subsequent to Bill Date)
    if reading_diff < 0:
        # Physical meter is higher than billed reading.
        # This is natural if photo was taken a few days or weeks after the bill meter reading date!
        severity = "INFO"
        flags.append("METER_AHEAD_NATURAL_CONSUMPTION")
        possible_reasons.append({
            "category": "Subsequent Consumption",
            "title": "Photo Taken After Billing Date",
            "detail": (
                f"The physical meter reading ({meter_reading}) is higher than the billed reading ({billed_reading}). "
                f"If you took the photo after the meter reading date, your household naturally consumed "
                f"{abs(reading_diff):.1f} additional units since the bill was generated."
            ),
            "likelihood": "Expected"
        })

    # 4. Check for Slab Jump Anomaly
    slab_jump = detect_slab_boundary_crossing(
        audit_data["billed_units"],
        audit_data["expected_units"],
        tariff_plan
    )
    if slab_jump["slab_jump_detected"]:
        flags.append("SLAB_JUMP_SURCHARGE")
        if severity == "NORMAL":
            severity = "WARNING"
        possible_reasons.append({
            "category": "Tariff Slab Leap",
            "title": "Unjustified Higher Slab Leap",
            "detail": slab_jump["explanation"],
            "likelihood": "High"
        })

    # 5. Check for Match within threshold
    if abs(pct_variance) < threshold_pct and reading_diff >= 0:
        flags.append("VERIFIED_MATCH")
        severity = "NORMAL"
        possible_reasons.append({
            "category": "Verified Within Tolerance",
            "title": "Readings Consistent",
            "detail": (
                f"The physical meter reading and billed reading match within the {threshold_pct}% "
                f"acceptable tolerance margin."
            ),
            "likelihood": "Confirmed"
        })

    # 6. OCR / Image Quality Check
    possible_reasons.append({
        "category": "Image & OCR Verification",
        "title": "Camera Angle or Glare Review",
        "detail": (
            "Ensure the meter photo shows all digits, decimal places, and the dial clearly. "
            "Always verify extracted values against the image in Step 2."
        ),
        "likelihood": "General Caution"
    })

    status_summary = {
        "NORMAL": "Readings Match Within Tolerance (சீரான அளவீடு)",
        "INFO": "Meter Ahead — Verification Date Offset (நாள் இடைவெளி நுகர்வு)",
        "WARNING": "Possible Discrepancy Detected (சாத்தியமான கட்டண முரண்பாடு)",
        "CRITICAL": "Significant Discrepancy Flagged (கவனிக்கத்தக்க அதிகப்படியான முரண்பாடு)"
    }.get(severity, "Review Required")

    return {
        "severity": severity,
        "status_summary": status_summary,
        "flags": flags,
        "is_discrepancy": severity in ["WARNING", "CRITICAL"],
        "threshold_pct": threshold_pct,
        "percentage_variance": pct_variance,
        "reading_difference": reading_diff,
        "units_difference": units_diff,
        "amount_difference": amount_diff,
        "slab_jump_details": slab_jump,
        "possible_reasons": possible_reasons
    }
