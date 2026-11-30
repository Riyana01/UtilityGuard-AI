"""
Explanation Agent for UtilityGuard AI.

Uses Gemini LLM to generate plain-language, empathetic, and culturally tuned explanations
in both English and Tamil (தமிழ் விளக்கம்).

CRITICAL CONSTRAINTS:
1. LLM ONLY EXPLAINS — it never does arithmetic. All numbers are passed in from the deterministic rule engine.
2. The LLM NEVER claims official legal proof — always frames as 'possible discrepancy' or 'verification assistant'.
"""
import json
import re
from typing import Dict, Any, Optional
import httpx
from config import GEMINI_API_KEY, GEMINI_MODEL, DISCLAIMER_TEXT, TAMIL_DISCLAIMER_TEXT


def generate_bilingual_explanation(
    audit_data: Dict[str, Any],
    discrepancy_data: Dict[str, Any],
    consumer_info: Dict[str, Any],
    api_key: Optional[str] = None
) -> Dict[str, str]:
    """
    Calls Gemini to generate high quality English and Tamil explanations
    plus a formal grievance letter template.
    """
    key = api_key or GEMINI_API_KEY

    # Deterministic inputs
    b_reading = audit_data["billed_reading"]
    m_reading = audit_data["meter_reading"]
    p_reading = audit_data["previous_reading"]
    b_units = audit_data["billed_units"]
    exp_units = audit_data["expected_units"]
    b_amount = audit_data["billed_amount"]
    exp_amount = audit_data["expected_amount"]
    amt_diff = audit_data["amount_difference"]
    severity = discrepancy_data["severity"]
    reasons = [r["title"] + ": " + r["detail"] for r in discrepancy_data["possible_reasons"]]
    flags = discrepancy_data["flags"]

    if not key:
        return get_fallback_explanation(audit_data, discrepancy_data, consumer_info)

    prompt = f"""
You are the Explanation Agent for 'UtilityGuard AI', a public utility verification assistant.
You explain complex utility bill numbers in simple, empathetic, and understandable language.

RULES:
1. NEVER do any arithmetic calculations. Use the exact numbers provided below.
2. NEVER say this is official proof or a proven legal crime. Always use terms like 'possible discrepancy', 'potential misread', 'verification recommended'.
3. Always maintain an objective, respectful, and helpful tone for the consumer.
4. Output strict JSON with three fields:
   - "english_explanation": Markdown text explaining the situation, why the bill may differ, slab effects, and what the consumer should do.
   - "tamil_explanation": Rich, grammatically accurate Tamil explanation (எளிய தமிழில் விளக்கம்) explaining the bill vs meter comparison, possible reasons (சாத்தியமான காரணங்கள்), and actionable advice for the Tamil Nadu/local consumer.
   - "grievance_letter": A formal, polite complaint letter draft addressed to the Assistant Engineer (AE) / Utility Substation, citing the consumer number, date, physical meter reading with photo evidence attached, requesting meter re-inspection or bill revision.

DATA SUMMARY:
- Consumer ID: {consumer_info.get('consumer_id', 'N/A')}
- Bill Number: {consumer_info.get('bill_number', 'N/A')}
- Previous Reading: {p_reading}
- Billed Reading on Bill: {b_reading}
- Current Physical Meter Reading: {m_reading}
- Billed Units: {b_units} units
- Expected Units (from physical meter): {exp_units} units
- Billed Amount: ₹{b_amount}
- Expected Amount (calculated on physical meter): ₹{exp_amount}
- Net Amount Difference: ₹{amt_diff:+.2f}
- Severity Flag: {severity}
- System Flags: {', '.join(flags)}
- Identified Diagnostic Reasons: {'; '.join(reasons)}
"""

    url = f"https://generativelanguage.googleapis.com/v1beta/models/{GEMINI_MODEL}:generateContent?key={key}"
    payload = {
        "contents": [{"parts": [{"text": prompt}]}],
        "generationConfig": {
            "temperature": 0.3,
            "responseMimeType": "application/json"
        }
    }

    try:
        with httpx.Client(timeout=30.0) as client:
            resp = client.post(url, json=payload)
            if resp.status_code == 200:
                result = resp.json()
                text = result["candidates"][0]["content"]["parts"][0]["text"]
                clean_json = re.sub(r"^```json\s*", "", text.strip())
                clean_json = re.sub(r"\s*```$", "", clean_json)
                parsed = json.loads(clean_json)
                return {
                    "english": parsed.get("english_explanation", ""),
                    "tamil": parsed.get("tamil_explanation", ""),
                    "grievance_letter": parsed.get("grievance_letter", "")
                }
            else:
                return get_fallback_explanation(audit_data, discrepancy_data, consumer_info)
    except Exception as e:
        return get_fallback_explanation(audit_data, discrepancy_data, consumer_info)


def get_fallback_explanation(
    audit_data: Dict[str, Any],
    discrepancy_data: Dict[str, Any],
    consumer_info: Dict[str, Any]
) -> Dict[str, str]:
    """Provides high quality deterministic fallback explanation in English and Tamil."""
    b_reading = audit_data["billed_reading"]
    m_reading = audit_data["meter_reading"]
    b_units = audit_data["billed_units"]
    exp_units = audit_data["expected_units"]
    b_amt = audit_data["billed_amount"]
    exp_amt = audit_data["expected_amount"]
    diff_amt = audit_data["amount_difference"]
    diff_units = audit_data["units_difference"]
    c_id = consumer_info.get("consumer_id", "03-241-098-1120")

    if diff_units > 0:
        eng = f"""
### Summary of Findings
Your electricity bill reflects **{b_reading}** as the current reading ({b_units} units billed), while your physical meter currently shows **{m_reading}** ({exp_units} expected units). 

- **Potential Overbilling Variance:** {diff_units:.1f} units
- **Billed Amount:** ₹{b_amt:,.2f}
- **Calculated Expected Amount:** ₹{exp_amt:,.2f}
- **Estimated Difference:** ₹{abs(diff_amt):,.2f} higher than expected

#### Why Did This Happen?
1. **Meter Reader Typo / Digit Transposition:** Manual entry errors often occur when readings are logged into handheld spot-billing machines.
2. **Door-Lock / Estimated Average:** If the premises could not be inspected, the utility board may have applied an estimated formula.
3. **Tariff Slab Leap:** The additional {diff_units:.1f} units pushed your bill into higher slab brackets, multiplying your unit cost.

#### Recommended Action
- Keep timestamped photos of your physical meter dial.
- Visit your local Section Office / Assistant Engineer (AE) with your bill copy and meter photograph.
- Request an official spot re-reading and bill revision under Section 56/Standard of Performance regulations.
"""
        tam = f"""
### ஆய்வு முடிவுகளின் சுருக்கம்
தங்களின் மின்கட்டண ரசீதில் தற்போதைய அளவீடு **{b_reading}** ({b_units} அலகுகள்) எனக் குறிப்பிடப்பட்டுள்ளது. ஆனால், தாங்கள் பதிவேற்றிய மின்கட்டண மீட்டரின் நேரடி புகைப்படத்தில் **{m_reading}** ({exp_units} அலகுகள்) மட்டுமே பதிவாகியுள்ளது.

- **சாத்தியமான கூடுதல் அளவீடு:** {diff_units:.1f} அலகுகள் (Units)
- **ரசீதில் உள்ள தொகை:** ₹{b_amt:,.2f}
- **உண்மையான கணக்கீட்டு தொகை:** ₹{exp_amt:,.2f}
- **சாத்தியமான கூடுதல் கட்டணம்:** சுமார் ₹{abs(diff_amt):,.2f}

#### இது எவ்வாறு நிகழ்ந்திருக்கலாம்?
1. **அளவீட்டாளர் தவறான பதிவு (Typo Error):** மீட்டர் ரீடர் கைமுறை இயந்திரத்தில் தவறான எண்களை தட்டச்சு செய்திருக்கலாம்.
2. **மதிப்பீட்டு முறை கணக்கீடு (Average Billing):** நேரடி அளவீடு எடுக்க இயலாத போது வாரியம் முந்தைய சராசரியை கணக்கில் எடுத்திருக்கலாம்.
3. **அடுத்த கட்டண அடுக்கு (Slab Jump):** இந்த கூடுதல் அலகுகளால் மின்கட்டணம் அதிக விலை கொண்ட அடுக்கிற்கு நகர்ந்துள்ளது.

#### அடுத்த கட்ட நடவடிக்கைகள்:
- உங்கள் மீட்டரின் தெளிவான புகைப்படத்தை தேதியுடன் பாதுகாத்துக் கொள்ளுங்கள்.
- அருகிலுள்ள மின்வாரிய பிரிவு அலுவலகத்திற்கு (EB Section Office / AE) சென்று முறையீட்டு மனுவை சமர்ப்பிக்கவும்.
"""
    else:
        eng = f"""
### Summary of Findings
The physical meter reading (**{m_reading}**) is aligned with or slightly ahead of the billed reading (**{b_reading}**). 
This is typical behavior when the physical photograph is taken after the official billing cycle date. 
No artificial overbilling discrepancy was detected.
"""
        tam = f"""
### ஆய்வு முடிவுகளின் சுருக்கம்
தங்களின் நேரடி மீட்டர் அளவீடு (**{m_reading}**) மற்றும் மின்கட்டண ரசீது அளவீடு (**{b_reading}**) ஒத்துப் போகின்றன. 
ரசீது தயாரிக்கப்பட்ட தேதிக்கு பிறகு மின்சாரம் நுகரப்பட்டிருந்தால் மீட்டர் அளவீடு சற்று அதிகமாக இருப்பது இயற்கையானதே. 
எந்தவித அசாதாரண கட்டண முரண்பாடும் கண்டறியப்படவில்லை.
"""

    letter = f"""To
The Assistant Engineer (O&M),
Electricity Distribution Section Office,
Tamil Nadu Electricity Board (TANGEDCO).

Subject: Request for Spot Meter Re-inspection and Bill Revision — Consumer No: {c_id}

Respected Sir/Madam,

I am a domestic electricity consumer under Service Connection No. {c_id}. 

I recently received the electricity bill (Bill No: {consumer_info.get('bill_number', 'N/A')}) showing a billed reading of {b_reading} ({b_units} units) amounting to ₹{b_amt:.2f}.

However, upon inspecting my physical meter installed at my premises, the cumulative reading displayed on the meter is {m_reading}. This indicates a potential discrepancy of {diff_units:+.1f} units between the billed statement and the physical meter.

I have attached a clear, timestamped photograph of the physical meter dial showing the current reading and meter serial number.

Kindly arrange for an official meter inspector to re-verify the reading and issue a revised bill accordingly.

Thanking you,

Yours faithfully,
Consumer: {c_id}
Date: {consumer_info.get('billing_date', 'Present Date')}
"""

    return {
        "english": eng.strip(),
        "tamil": tam.strip(),
        "grievance_letter": letter.strip()
    }
