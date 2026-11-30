"""
Calculation & Tariff Rule Engine for UtilityGuard AI.

CRITICAL ARCHITECTURE REQUIREMENT:
All calculations (units consumed, slab charges, fixed fees, duty, differences)
are strictly deterministic pure Python logic. No LLM hallucination risk.
"""
import json
import os
from typing import Dict, Any, List, Tuple


def load_tariffs(json_path: str = "tariffs.json") -> Dict[str, Any]:
    """Load tariff profiles from JSON file."""
    if not os.path.exists(json_path):
        raise FileNotFoundError(f"Tariff configuration file not found at {json_path}")
    with open(json_path, "r", encoding="utf-8") as f:
        return json.load(f)


def calculate_units_consumed(current_reading: float, previous_reading: float) -> Tuple[float, Dict[str, Any]]:
    """
    Computes units consumed: current_reading - previous_reading.
    Also flags potential meter roll-overs or negative consumption errors.
    """
    notes = {}
    if current_reading < previous_reading:
        # Potential meter rollover (e.g. 99999 -> 00012) or misread
        units = current_reading - previous_reading
        notes["negative_consumption_warning"] = True
        notes["message"] = (
            "Current reading is lower than previous reading. "
            "This may indicate a meter rollover or digit misread."
        )
    else:
        units = current_reading - previous_reading
        notes["negative_consumption_warning"] = False
    
    return round(units, 2), notes


def calculate_bill_charges(units: float, tariff_plan: Dict[str, Any]) -> Dict[str, Any]:
    """
    Pure Python rule-based slab calculation.
    Computes energy charges per slab, fixed charges, electricity duty, and total expected amount.
    """
    if units < 0:
        units = 0.0

    slabs = tariff_plan.get("slabs", [])
    fixed_charge = float(tariff_plan.get("fixed_charge", 0.0))
    duty_percent = float(tariff_plan.get("duty_percent", 0.0))
    currency = tariff_plan.get("currency", "INR (₹)")
    unit_name = tariff_plan.get("unit_name", "Units")

    remaining_units = units
    slab_breakdown: List[Dict[str, Any]] = []
    total_energy_charge = 0.0

    for slab in slabs:
        min_u = float(slab.get("min_unit", 0))
        max_u = float(slab.get("max_unit", 999999))
        rate = float(slab.get("rate", 0.0))
        description = slab.get("description", f"{min_u} - {max_u} units")

        slab_capacity = max_u - min_u

        if units > min_u:
            # Number of units that fall into this slab
            units_in_slab = min(units - min_u, slab_capacity)
            units_in_slab = round(units_in_slab, 2)
            cost_for_slab = round(units_in_slab * rate, 2)
        else:
            units_in_slab = 0.0
            cost_for_slab = 0.0

        total_energy_charge += cost_for_slab

        slab_breakdown.append({
            "slab_range": f"{int(min_u)} - {int(max_u) if max_u < 999999 else 'Above'}",
            "units_in_slab": units_in_slab,
            "rate_per_unit": rate,
            "cost": cost_for_slab,
            "description": description
        })

    total_energy_charge = round(total_energy_charge, 2)
    duty_amount = round((total_energy_charge * duty_percent) / 100.0, 2)
    total_expected_bill = round(total_energy_charge + fixed_charge + duty_amount, 2)

    return {
        "plan_name": tariff_plan.get("name", "Custom Tariff"),
        "utility_type": tariff_plan.get("utility_type", "Electricity"),
        "units_consumed": units,
        "unit_name": unit_name,
        "currency": currency,
        "slab_breakdown": slab_breakdown,
        "energy_charges": total_energy_charge,
        "fixed_charges": fixed_charge,
        "duty_percent": duty_percent,
        "duty_amount": duty_amount,
        "total_expected_bill": total_expected_bill,
        "is_sample": tariff_plan.get("is_sample", True)
    }


def perform_comparative_audit(
    previous_reading: float,
    billed_reading: float,
    billed_units: float,
    billed_amount: float,
    meter_reading: float,
    tariff_plan: Dict[str, Any]
) -> Dict[str, Any]:
    """
    Performs full deterministic comparative analysis:
    1. Units based on Billed Reading vs Previous Reading
    2. Units based on Physical Meter Reading vs Previous Reading
    3. Expected charges under tariff rules
    4. Numeric variance & percentage difference
    """
    # 1. Physical meter reality
    expected_units, meter_notes = calculate_units_consumed(meter_reading, previous_reading)
    expected_calculation = calculate_bill_charges(expected_units, tariff_plan)

    # 2. What the bill computed (or should have computed)
    calc_on_bill_units = calculate_bill_charges(billed_units, tariff_plan)

    # 3. Numeric differences
    reading_difference = round(billed_reading - meter_reading, 2)
    units_difference = round(billed_units - expected_units, 2)
    amount_difference = round(billed_amount - expected_calculation["total_expected_bill"], 2)

    # Percentage variance relative to actual meter units
    if expected_units > 0:
        pct_variance_units = round((units_difference / expected_units) * 100.0, 2)
    else:
        pct_variance_units = 100.0 if units_difference > 0 else 0.0

    return {
        "previous_reading": previous_reading,
        "billed_reading": billed_reading,
        "meter_reading": meter_reading,
        "billed_units": billed_units,
        "expected_units": expected_units,
        "billed_amount": round(billed_amount, 2),
        "expected_amount": expected_calculation["total_expected_bill"],
        "reading_difference": reading_difference,
        "units_difference": units_difference,
        "amount_difference": amount_difference,
        "percentage_variance_units": pct_variance_units,
        "expected_calculation": expected_calculation,
        "calc_on_bill_units": calc_on_bill_units,
        "meter_notes": meter_notes
    }
