"""
UtilityGuard AI — Public Utility Bill & Meter Discrepancy Assistant
Hackathon Prototype for Electricity & Water Utility Verification.
"""
import os
import json
import streamlit as st
from PIL import Image
import plotly.graph_objects as go
import plotly.express as px

# Core imports
from config import (
    GEMINI_API_KEY, TAVILY_API_KEY, GEMINI_MODEL,
    DEFAULT_DISCREPANCY_THRESHOLD_PCT, DISCLAIMER_TEXT, TAMIL_DISCLAIMER_TEXT
)
from core.calculator import (
    load_tariffs, calculate_units_consumed, calculate_bill_charges, perform_comparative_audit
)
from core.discrepancy_agent import analyze_discrepancies
from core.ocr_agent import (
    extract_bill_data_with_gemini, extract_meter_data_with_gemini,
    get_mock_bill_data, get_mock_meter_data
)
from core.explainer_agent import generate_bilingual_explanation
from core.tts_helper import generate_audio_bytes
from core.tariff_research import search_utility_notices
from core.pdf_report import generate_verification_pdf


# ---------------------------------------------------------
# Streamlit Page Setup & Custom CSS Styling
# ---------------------------------------------------------
st.set_page_config(
    page_title="UtilityGuard AI — Bill & Meter Discrepancy Assistant",
    page_icon="⚡",
    layout="wide",
    initial_sidebar_state="expanded"
)

CUSTOM_CSS = """
<style>
    @import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&family=Inter:wght@300;400;500;600&display=swap');

    html, body, [class*="css"] {
        font-family: 'Inter', sans-serif;
    }
    
    h1, h2, h3, h4, h5, h6 {
        font-family: 'Outfit', sans-serif;
        font-weight: 700;
        letter-spacing: -0.02em;
    }

    .hero-container {
        background: linear-gradient(135deg, #0F172A 0%, #1E293B 50%, #0369A1 100%);
        padding: 2.2rem 2.5rem;
        border-radius: 16px;
        color: white;
        margin-bottom: 2rem;
        box-shadow: 0 10px 25px -5px rgba(0, 0, 0, 0.2), 0 8px 10px -6px rgba(0, 0, 0, 0.2);
        border: 1px solid rgba(255, 255, 255, 0.1);
    }
    
    .hero-title {
        font-size: 2.3rem;
        font-weight: 800;
        margin-bottom: 0.4rem;
        background: linear-gradient(90deg, #FFFFFF, #38BDF8, #818CF8);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }

    .hero-badge {
        display: inline-block;
        background: rgba(56, 189, 248, 0.2);
        color: #38BDF8;
        padding: 4px 12px;
        border-radius: 9999px;
        font-size: 0.8rem;
        font-weight: 600;
        margin-bottom: 0.8rem;
        border: 1px solid rgba(56, 189, 248, 0.4);
    }

    .metric-card {
        background: #F8FAFC;
        border: 1px solid #E2E8F0;
        border-radius: 12px;
        padding: 1.2rem;
        text-align: center;
        box-shadow: 0 1px 3px rgba(0,0,0,0.05);
        transition: transform 0.2s ease, box-shadow 0.2s ease;
    }
    .metric-card:hover {
        transform: translateY(-2px);
        box-shadow: 0 8px 16px -4px rgba(0,0,0,0.1);
    }

    .status-badge-critical {
        background: #FEE2E2;
        color: #991B1B;
        border: 1px solid #F87171;
        border-radius: 8px;
        padding: 1rem 1.4rem;
        font-weight: 600;
        font-size: 1.1rem;
        margin-bottom: 1.2rem;
    }

    .status-badge-warning {
        background: #FEF3C7;
        color: #92400E;
        border: 1px solid #FCD34D;
        border-radius: 8px;
        padding: 1rem 1.4rem;
        font-weight: 600;
        font-size: 1.1rem;
        margin-bottom: 1.2rem;
    }

    .status-badge-match {
        background: #DCFCE7;
        color: #166534;
        border: 1px solid #86EFAC;
        border-radius: 8px;
        padding: 1rem 1.4rem;
        font-weight: 600;
        font-size: 1.1rem;
        margin-bottom: 1.2rem;
    }

    .disclaimer-box {
        background: #FFFBEB;
        border-left: 4px solid #F59E0B;
        padding: 0.9rem 1.2rem;
        border-radius: 4px;
        font-size: 0.85rem;
        color: #78350F;
        margin-top: 1.5rem;
    }

    .reason-pill {
        background: #EFF6FF;
        border: 1px solid #BFDBFE;
        border-radius: 8px;
        padding: 0.8rem 1rem;
        margin-bottom: 0.6rem;
    }

    .stButton>button {
        border-radius: 8px;
        font-weight: 600;
        transition: all 0.2s;
    }
</style>
"""
st.markdown(CUSTOM_CSS, unsafe_allow_html=True)


# ---------------------------------------------------------
# State Initialization
# ---------------------------------------------------------
if "tariffs" not in st.session_state:
    st.session_state.tariffs = load_tariffs()

if "bill_data" not in st.session_state:
    st.session_state.bill_data = None

if "meter_data" not in st.session_state:
    st.session_state.meter_data = None

if "audit_result" not in st.session_state:
    st.session_state.audit_result = None

if "discrepancy_result" not in st.session_state:
    st.session_state.discrepancy_result = None

if "explanation" not in st.session_state:
    st.session_state.explanation = None

if "tamil_audio" not in st.session_state:
    st.session_state.tamil_audio = None


# ---------------------------------------------------------
# Sidebar Configuration & Demo Presets
# ---------------------------------------------------------
with st.sidebar:
    st.image("https://img.icons8.com/isometric/96/electricity.png", width=64)
    st.title("⚡ UtilityGuard AI")
    st.caption("College Hackathon Prototype • 1-Day MVP")
    
    st.markdown("---")
    st.subheader("🎯 Demo Presets (1-Click Test)")
    preset = st.selectbox(
        "Select Test Scenario:",
        [
            "Custom Upload / Live Analysis",
            "Sample 1: Overbilling (Digit Transposition 4821 vs 4281)",
            "Sample 2: Slab Leap Surcharge (Crossed 500-unit slab)",
            "Sample 3: Normal Verified Bill (Consistent Readings)"
        ]
    )

    if st.button("🚀 Load Selected Scenario", use_container_width=True, type="primary"):
        if "Sample 1" in preset:
            st.session_state.bill_data = {
                "consumer_id": "03-241-098-4821",
                "bill_number": "EB-AUG-2024-9981",
                "billing_date": "2024-08-12",
                "previous_reading": 4301.0,
                "billed_reading": 4821.0,  # Transposed!
                "billed_units": 520.0,
                "billed_amount": 2029.25,
                "tariff_category": "Domestic LT-1A",
                "due_date": "2024-08-31",
                "confidence_score": 96.0,
                "notes": "Sample Transposition Bill Loaded"
            }
            st.session_state.meter_data = {
                "meter_reading": 4281.0,  # Actual dial
                "meter_serial": "LNT-48291A",
                "meter_type": "Digital LCD",
                "confidence_score": 98.0,
                "notes": "Physical dial photo verified: 4281"
            }
            st.toast("Loaded Scenario 1: Digit Transposition Overbilling!", icon="✅")

        elif "Sample 2" in preset:
            st.session_state.bill_data = {
                "consumer_id": "05-312-004-9120",
                "bill_number": "EB-AUG-2024-1104",
                "billing_date": "2024-08-10",
                "previous_reading": 1200.0,
                "billed_reading": 1720.0,
                "billed_units": 520.0,
                "billed_amount": 2029.25,
                "tariff_category": "Domestic LT-1A",
                "due_date": "2024-08-30",
                "confidence_score": 93.0,
                "notes": "Slab jump demo"
            }
            st.session_state.meter_data = {
                "meter_reading": 1650.0,  # 450 units instead of 520 (under 500 units!)
                "meter_serial": "TN-MTR-8812",
                "meter_type": "Digital LCD",
                "confidence_score": 95.0,
                "notes": "Physical meter avoids >500 units slab"
            }
            st.toast("Loaded Scenario 2: Tariff Slab Jump Anomaly!", icon="✅")

        elif "Sample 3" in preset:
            st.session_state.bill_data = {
                "consumer_id": "02-114-089-2231",
                "bill_number": "EB-AUG-2024-5542",
                "billing_date": "2024-08-15",
                "previous_reading": 2100.0,
                "billed_reading": 2350.0,
                "billed_units": 250.0,
                "billed_amount": 472.50,
                "tariff_category": "Domestic LT-1A",
                "due_date": "2024-09-05",
                "confidence_score": 97.0,
                "notes": "Consistent reading sample"
            }
            st.session_state.meter_data = {
                "meter_reading": 2352.0,  # 2 units difference, well within tolerance
                "meter_serial": "SEC-9921",
                "meter_type": "Digital LCD",
                "confidence_score": 99.0,
                "notes": "Physical meter matches bill"
            }
            st.toast("Loaded Scenario 3: Normal Verified Reading!", icon="✅")

    st.markdown("---")
    st.subheader("⚙️ Settings & Tariff Plan")
    
    plans = st.session_state.tariffs.get("plans", {})
    plan_keys = list(plans.keys())
    selected_plan_key = st.selectbox(
        "Tariff Configuration:",
        plan_keys,
        format_func=lambda k: plans[k].get("name", k)
    )
    current_tariff = plans[selected_plan_key]

    threshold_pct = st.slider(
        "Discrepancy Tolerance Threshold (%):",
        min_value=1.0,
        max_value=20.0,
        value=DEFAULT_DISCREPANCY_THRESHOLD_PCT,
        step=0.5,
        help="Discrepancies exceeding this percentage will trigger a warning flag."
    )

    st.markdown("---")
    with st.expander("🔑 API Credentials & Models"):
        user_gemini_key = st.text_input("Gemini API Key:", value=GEMINI_API_KEY, type="password")
        user_tavily_key = st.text_input("Tavily API Key:", value=TAVILY_API_KEY, type="password")
        st.caption(f"Active Model: `{GEMINI_MODEL}`")


# ---------------------------------------------------------
# Hero Banner
# ---------------------------------------------------------
st.markdown("""
<div class="hero-container">
    <div class="hero-badge">⚡ AI-POWERED CONSUMER VERIFICATION ASSISTANT</div>
    <div class="hero-title">UtilityGuard AI</div>
    <div style="font-size: 1.05rem; opacity: 0.9; max-width: 850px; line-height: 1.5;">
        Empowering utility consumers to detect <b>possible billing discrepancies</b> between physical meter dials and monthly invoices.
        Combining Gemini Multimodal Vision with strict, deterministic Python rule engines and dual-language (English & தமிழ்) explanations.
    </div>
</div>
""", unsafe_allow_html=True)


# ---------------------------------------------------------
# Main Workflow Tabs
# ---------------------------------------------------------
tab_upload, tab_verify, tab_audit, tab_explain, tab_pdf, tab_research = st.tabs([
    "📸 1. Upload & Inspect",
    "📝 2. OCR Review (Human-in-the-Loop)",
    "📊 3. Tariff & Discrepancy Audit",
    "🗣️ 4. Bilingual Explanation (English & தமிழ்)",
    "📄 5. Download PDF Dossier",
    "🌐 6. Tariff Research & Circulars"
])


# =========================================================
# TAB 1: UPLOAD & INSPECT
# =========================================================
with tab_upload:
    st.subheader("Step 1: Upload Utility Bill & Current Physical Meter Photo")
    st.write("Upload clear photos of your utility bill and the physical meter dial or LCD display.")

    col1, col2 = st.columns(2)

    bill_file = None
    meter_file = None

    with col1:
        st.markdown("### 📄 Utility Bill Photo")
        uploaded_bill = st.file_uploader("Upload Bill Image (JPG/PNG)", type=["jpg", "jpeg", "png"], key="bill_uploader")
        
        # Check if demo sample exists
        demo_bill_path = os.path.join("demo_samples", "sample_bill.png")
        if not uploaded_bill and os.path.exists(demo_bill_path):
            st.info("💡 Tip: You can test with the generated synthetic bill or upload your own.")
            if st.button("Load Demo Bill Image", key="btn_load_demo_bill"):
                with open(demo_bill_path, "rb") as f:
                    st.session_state["cached_bill_bytes"] = f.read()
                st.rerun()

        if uploaded_bill:
            bill_bytes = uploaded_bill.getvalue()
            st.session_state["cached_bill_bytes"] = bill_bytes
            st.image(uploaded_bill, caption="Uploaded Bill Preview", use_container_width=True)
        elif "cached_bill_bytes" in st.session_state:
            st.image(st.session_state["cached_bill_bytes"], caption="Active Bill Image", use_container_width=True)

    with col2:
        st.markdown("### 📟 Physical Meter Photo")
        uploaded_meter = st.file_uploader("Upload Meter Photo (JPG/PNG)", type=["jpg", "jpeg", "png"], key="meter_uploader")

        demo_meter_path = os.path.join("demo_samples", "sample_meter.png")
        if not uploaded_meter and os.path.exists(demo_meter_path):
            st.info("💡 Tip: You can test with the generated synthetic meter or upload your own.")
            if st.button("Load Demo Meter Image", key="btn_load_demo_meter"):
                with open(demo_meter_path, "rb") as f:
                    st.session_state["cached_meter_bytes"] = f.read()
                st.rerun()

        if uploaded_meter:
            meter_bytes = uploaded_meter.getvalue()
            st.session_state["cached_meter_bytes"] = meter_bytes
            st.image(uploaded_meter, caption="Uploaded Meter Preview", use_container_width=True)
        elif "cached_meter_bytes" in st.session_state:
            st.image(st.session_state["cached_meter_bytes"], caption="Active Meter Image", use_container_width=True)

    st.markdown("---")
    btn_col1, btn_col2 = st.columns([2, 1])
    with btn_col1:
        if st.button("🔍 Run Gemini Vision OCR Extraction", type="primary", use_container_width=True):
            with st.spinner("Analyzing bill and meter photos via Gemini Vision API..."):
                bill_b = st.session_state.get("cached_bill_bytes")
                meter_b = st.session_state.get("cached_meter_bytes")

                if bill_b:
                    st.session_state.bill_data = extract_bill_data_with_gemini(bill_b, user_gemini_key)
                elif st.session_state.bill_data is None:
                    st.session_state.bill_data = get_mock_bill_data("No file uploaded — demo preset used")

                if meter_b:
                    st.session_state.meter_data = extract_meter_data_with_gemini(meter_b, user_gemini_key)
                elif st.session_state.meter_data is None:
                    st.session_state.meter_data = get_mock_meter_data("No file uploaded — demo preset used")

                st.success("Extraction complete! Review the values in Tab 2 before calculating.")
                st.toast("OCR fields extracted successfully!", icon="⚡")


# =========================================================
# TAB 2: OCR REVIEW (HUMAN-IN-THE-LOOP)
# =========================================================
with tab_verify:
    st.subheader("Step 2: Human-in-the-Loop Verification Form")
    st.markdown(
        "> ⚠️ **Critical Rule**: OCR and Vision models are never 100% trusted. "
        "Review and correct any extracted numbers below before executing the calculation engine."
    )

    if st.session_state.bill_data is None or st.session_state.meter_data is None:
        st.warning("Please upload images and run OCR in Step 1, or load a scenario from the sidebar.")
    else:
        v_col1, v_col2 = st.columns(2)

        with v_col1:
            st.markdown("#### 📄 Extracted Bill Details")
            b_data = st.session_state.bill_data
            
            c_id = st.text_input("Consumer / Service ID:", value=b_data.get("consumer_id", ""))
            b_num = st.text_input("Bill / Invoice No:", value=b_data.get("bill_number", ""))
            b_date = st.text_input("Billing Date:", value=b_data.get("billing_date", ""))
            
            r_col1, r_col2 = st.columns(2)
            with r_col1:
                prev_read = st.number_input(
                    "Previous Meter Reading:",
                    value=float(b_data.get("previous_reading", 4301.0)),
                    step=1.0
                )
            with r_col2:
                billed_read = st.number_input(
                    "Current Billed Reading (On Bill):",
                    value=float(b_data.get("billed_reading", 4821.0)),
                    step=1.0
                )

            u_col1, u_col2 = st.columns(2)
            with u_col1:
                billed_units = st.number_input(
                    "Units Billed:",
                    value=float(b_data.get("billed_units", billed_read - prev_read)),
                    step=1.0
                )
            with u_col2:
                billed_amt = st.number_input(
                    "Billed Amount (₹):",
                    value=float(b_data.get("billed_amount", 2029.25)),
                    step=10.0
                )

            st.caption(f"Extraction Confidence: {b_data.get('confidence_score', 95):.0f}% | Notes: {b_data.get('notes', '')}")

        with v_col2:
            st.markdown("#### 📟 Physical Meter Photo Details")
            m_data = st.session_state.meter_data

            actual_meter_read = st.number_input(
                "Physical Meter Dial Reading:",
                value=float(m_data.get("meter_reading", 4281.0)),
                step=1.0,
                help="The numeric digits visible on your physical electricity or water meter."
            )
            m_serial = st.text_input("Meter Serial Number:", value=m_data.get("meter_serial", "LNT-48291A"))
            m_type = st.selectbox(
                "Meter Display Type:",
                ["Digital LCD", "Electromechanical Dial", "Smart AMR Meter"],
                index=0 if "Digital" in m_data.get("meter_type", "") else 1
            )
            st.caption(f"Meter OCR Confidence: {m_data.get('confidence_score', 98):.0f}% | Notes: {m_data.get('notes', '')}")

        st.markdown("---")
        if st.button("✅ Confirm Verified Data & Run Deterministic Audit", type="primary", use_container_width=True):
            # Save verified values
            st.session_state.bill_data.update({
                "consumer_id": c_id,
                "bill_number": b_num,
                "billing_date": b_date,
                "previous_reading": prev_read,
                "billed_reading": billed_read,
                "billed_units": billed_units,
                "billed_amount": billed_amt
            })
            st.session_state.meter_data.update({
                "meter_reading": actual_meter_read,
                "meter_serial": m_serial,
                "meter_type": m_type
            })

            # Run deterministic calculation
            audit = perform_comparative_audit(
                previous_reading=prev_read,
                billed_reading=billed_read,
                billed_units=billed_units,
                billed_amount=billed_amt,
                meter_reading=actual_meter_read,
                tariff_plan=current_tariff
            )
            st.session_state.audit_result = audit

            # Run rule-based discrepancy agent
            discrepancy = analyze_discrepancies(
                audit_data=audit,
                tariff_plan=current_tariff,
                threshold_pct=threshold_pct
            )
            st.session_state.discrepancy_result = discrepancy

            # Trigger bilingual explanation
            with st.spinner("Generating bilingual explanation in English and Tamil..."):
                expl = generate_bilingual_explanation(
                    audit_data=audit,
                    discrepancy_data=discrepancy,
                    consumer_info=st.session_state.bill_data,
                    api_key=user_gemini_key
                )
                st.session_state.explanation = expl

                # Generate Tamil Audio
                audio = generate_audio_bytes(expl.get("tamil", ""), lang="ta")
                st.session_state.tamil_audio = audio

            st.success("Audit complete! Proceed to Tab 3 for full analysis.")
            st.toast("Calculations & Discrepancy analysis ready!", icon="📊")


# =========================================================
# TAB 3: TARIFF & DISCREPANCY AUDIT
# =========================================================
with tab_audit:
    st.subheader("Step 3: Deterministic Rule-Based Tariff & Discrepancy Audit")
    
    if st.session_state.audit_result is None or st.session_state.discrepancy_result is None:
        st.info("Please confirm verified values in Tab 2 to run the audit.")
    else:
        audit = st.session_state.audit_result
        disc = st.session_state.discrepancy_result
        sev = disc["severity"]

        # Status Banner
        if sev == "CRITICAL":
            st.markdown(f"""
            <div class="status-badge-critical">
                🚨 <b>POSSIBLE SEVERE DISCREPANCY DETECTED</b><br/>
                {disc['status_summary']} — Variance exceeds critical threshold ({disc['percentage_variance']:+.1f}%).
            </div>
            """, unsafe_allow_html=True)
        elif sev == "WARNING":
            st.markdown(f"""
            <div class="status-badge-warning">
                ⚠️ <b>POSSIBLE DISCREPANCY DETECTED</b><br/>
                {disc['status_summary']} — Variance exceeds tolerance threshold ({disc['percentage_variance']:+.1f}%).
            </div>
            """, unsafe_allow_html=True)
        elif sev == "INFO":
            st.markdown(f"""
            <div class="status-badge-warning" style="background:#EFF6FF; border-color:#93C5FD; color:#1E40AF;">
                ℹ️ <b>METER AHEAD (DATE OFFSET)</b><br/>
                {disc['status_summary']}.
            </div>
            """, unsafe_allow_html=True)
        else:
            st.markdown(f"""
            <div class="status-badge-match">
                ✅ <b>VERIFIED MATCH WITHIN TOLERANCE</b><br/>
                {disc['status_summary']} — Physical meter reading aligns with billed consumption.
            </div>
            """, unsafe_allow_html=True)

        # 4 Key Metrics Cards
        m_c1, m_c2, m_c3, m_c4 = st.columns(4)
        with m_c1:
            st.markdown(f"""
            <div class="metric-card">
                <div style="font-size: 0.85rem; color: #64748B;">Billed vs Physical Reading</div>
                <div style="font-size: 1.5rem; font-weight: 700; color: #0F172A;">{audit['billed_reading']:.0f} vs {audit['meter_reading']:.0f}</div>
                <div style="font-size: 0.8rem; color: {'#DC2626' if audit['reading_difference'] > 0 else '#16A34A'};">
                    Diff: {audit['reading_difference']:+.1f} units
                </div>
            </div>
            """, unsafe_allow_html=True)

        with m_c2:
            st.markdown(f"""
            <div class="metric-card">
                <div style="font-size: 0.85rem; color: #64748B;">Units Consumed</div>
                <div style="font-size: 1.5rem; font-weight: 700; color: #0F172A;">{audit['billed_units']:.0f} vs {audit['expected_units']:.0f}</div>
                <div style="font-size: 0.8rem; color: {'#DC2626' if audit['units_difference'] > 0 else '#16A34A'};">
                    Variance: {audit['units_difference']:+.1f} ({audit['percentage_variance_units']:+.1f}%)
                </div>
            </div>
            """, unsafe_allow_html=True)

        with m_c3:
            st.markdown(f"""
            <div class="metric-card">
                <div style="font-size: 0.85rem; color: #64748B;">Billed vs Assessed Bill</div>
                <div style="font-size: 1.5rem; font-weight: 700; color: #0F172A;">₹{audit['billed_amount']:,.0f} vs ₹{audit['expected_amount']:,.0f}</div>
                <div style="font-size: 0.8rem; color: {'#DC2626' if audit['amount_difference'] > 0 else '#16A34A'};">
                    Difference: ₹{audit['amount_difference']:+,.2f}
                </div>
            </div>
            """, unsafe_allow_html=True)

        with m_c4:
            st.markdown(f"""
            <div class="metric-card">
                <div style="font-size: 0.85rem; color: #64748B;">Tariff Plan Applied</div>
                <div style="font-size: 1.15rem; font-weight: 700; color: #0284C7; margin-top: 4px;">{current_tariff.get('name', 'Sample')}</div>
                <div style="font-size: 0.75rem; color: #94A3B8;">Sample Tariff Engine</div>
            </div>
            """, unsafe_allow_html=True)

        st.markdown("<br/>", unsafe_allow_html=True)

        # Visual Charts & Slab Breakdown
        g_col1, g_col2 = st.columns([3, 2])

        with g_col1:
            st.markdown("#### 📈 Slab-by-Slab Rule Calculation")
            exp_calc = audit["expected_calculation"]
            slabs = exp_calc.get("slab_breakdown", [])

            slab_df_data = []
            for s in slabs:
                slab_df_data.append({
                    "Slab": s["slab_range"],
                    "Units": s["units_in_slab"],
                    "Rate (₹/u)": f"₹{s['rate_per_unit']:.2f}",
                    "Amount (₹)": s["cost"]
                })
            
            st.dataframe(slab_df_data, use_container_width=True, hide_index=True)

            st.write(
                f"**Energy Charges:** ₹{exp_calc['energy_charges']:,.2f} | "
                f"**Fixed Meter Fee:** ₹{exp_calc['fixed_charges']:,.2f} | "
                f"**Electricity Duty ({exp_calc['duty_percent']}%):** ₹{exp_calc['duty_amount']:,.2f} | "
                f"**Total Assessed:** **₹{exp_calc['total_expected_bill']:,.2f}**"
            )

        with g_col2:
            st.markdown("#### 📊 Units Comparison")
            fig = go.Figure()
            fig.add_trace(go.Bar(
                x=["Billed Units", "Physical Meter Units"],
                y=[audit["billed_units"], audit["expected_units"]],
                marker_color=["#EF4444" if audit["units_difference"] > 0 else "#3B82F6", "#10B981"],
                text=[f"{audit['billed_units']:.0f} u", f"{audit['expected_units']:.0f} u"],
                textposition="auto"
            ))
            fig.update_layout(
                height=260,
                margin=dict(l=10, r=10, t=20, b=20),
                paper_bgcolor="rgba(0,0,0,0)",
                plot_bgcolor="rgba(0,0,0,0)"
            )
            st.plotly_chart(fig, use_container_width=True)

        st.markdown("---")
        st.markdown("#### 🔬 Root-Cause Diagnostic Categorization")
        reasons = disc.get("possible_reasons", [])
        for r in reasons:
            st.markdown(f"""
            <div class="reason-pill">
                <b>{r.get('title', '')}</b> &nbsp;<span style="color:#2563EB; font-size:0.85rem;">({r.get('category', '')} • Likelihood: {r.get('likelihood', '')})</span><br/>
                <span style="color:#475569; font-size:0.9rem;">{r.get('detail', '')}</span>
            </div>
            """, unsafe_allow_html=True)


# =========================================================
# TAB 4: BILINGUAL EXPLANATION & VOICE
# =========================================================
with tab_explain:
    st.subheader("Step 4: Bilingual AI Plain-Language Explanations & Voice")
    st.write(
        "Complex utility formulas simplified into empathetic, accessible consumer language. "
        "The AI translates findings and prepares a formal complaint letter."
    )

    if st.session_state.explanation is None:
        st.info("Run the audit in Tab 2 to generate bilingual explanations.")
    else:
        expl = st.session_state.explanation

        e_tab1, e_tab2, e_tab3 = st.tabs(["🇮🇳 எளிய தமிழ் விளக்கம் (Tamil)", "🇬🇧 English Explanation", "📝 Grievance Letter Draft"])

        with e_tab1:
            st.markdown("### 📢 தமிழில் விரிவான விளக்கம்")
            
            # Tamil Voice Audio Player
            if st.session_state.tamil_audio:
                st.write("🔊 **தமிழில் கேட்கவும் (Listen in Tamil Audio Narration):**")
                st.audio(st.session_state.tamil_audio, format="audio/mp3")

            st.markdown(expl.get("tamil", ""))
            
            st.markdown(f"""
            <div class="disclaimer-box">
                {TAMIL_DISCLAIMER_TEXT}
            </div>
            """, unsafe_allow_html=True)

        with e_tab2:
            st.markdown("### 📋 Plain-Language English Breakdown")
            st.markdown(expl.get("english", ""))

            st.markdown(f"""
            <div class="disclaimer-box">
                {DISCLAIMER_TEXT}
            </div>
            """, unsafe_allow_html=True)

        with e_tab3:
            st.markdown("### 📑 Consumer Grievance Petition Draft (Ready to Print/Submit)")
            st.caption("You can copy this letter to submit to your local Electricity Board / Water Authority Section Office.")
            st.text_area("Grievance Letter Template:", value=expl.get("grievance_letter", ""), height=320)


# =========================================================
# TAB 5: DOWNLOAD PDF DOSSIER
# =========================================================
with tab_pdf:
    st.subheader("Step 5: Verification-Ready PDF Summary Dossier")
    st.write(
        "Generate a downloadable, audit-ready PDF summary containing account metadata, "
        "billed vs physical reading tables, tariff slab breakdown, diagnostic flags, and legal disclaimers."
    )

    if st.session_state.audit_result is None:
        st.info("Complete the verification in Tab 2 to generate the PDF report.")
    else:
        with st.spinner("Compiling PDF verification dossier..."):
            pdf_bytes = generate_verification_pdf(
                consumer_info=st.session_state.bill_data,
                audit_data=st.session_state.audit_result,
                discrepancy_data=st.session_state.discrepancy_result
            )

        st.success("Verification dossier generated successfully!")
        
        st.download_button(
            label="📥 Download PDF Verification Report",
            data=pdf_bytes,
            file_name=f"UtilityGuard_Report_{st.session_state.bill_data.get('consumer_id', 'Audit')}.pdf",
            mime="application/pdf",
            type="primary",
            use_container_width=True
        )


# =========================================================
# TAB 6: TARIFF RESEARCH & CIRCULARS (TAVILY)
# =========================================================
with tab_research:
    st.subheader("Step 6: Real-Time Utility Notices & Tariff Research (Tavily Search)")
    st.write(
        "Search live electricity board tariff gazettes, standard performance codes, "
        "and dispute resolution procedures."
    )

    q_col1, q_col2 = st.columns([3, 1])
    with q_col1:
        search_query = st.text_input(
            "Enter research topic:",
            value="TANGEDCO domestic tariff revision 2024 slab rates Tamil Nadu"
        )
    with q_col2:
        st.write("")
        st.write("")
        do_search = st.button("🔎 Search Utility Gazettes", type="primary", use_container_width=True)

    if do_search and search_query:
        with st.spinner("Querying official utility notices via Tavily Search..."):
            results = search_utility_notices(search_query, user_tavily_key)
            if results:
                for r in results:
                    st.markdown(f"""
                    <div style="background:#F8FAFC; border:1px solid #CBD5E1; border-radius:8px; padding:1rem; margin-bottom:0.8rem;">
                        <a href="{r['url']}" target="_blank" style="font-size:1.05rem; font-weight:600; color:#0369A1; text-decoration:none;">
                            🔗 {r['title']}
                        </a>
                        <p style="margin-top:0.4rem; color:#475569; font-size:0.9rem;">{r['snippet']}</p>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("No circulars found or Tavily search rate limit reached.")


# ---------------------------------------------------------
# Footer & Legal Disclaimers
# ---------------------------------------------------------
st.markdown("---")
st.markdown(f"""
<div style="font-size: 0.78rem; color: #94A3B8; text-align: center; line-height: 1.4;">
    ⚡ <b>UtilityGuard AI Hackathon Project</b> • Developed with Gemini Vision API, Python Rule Engine, and ReportLab.<br/>
    {DISCLAIMER_TEXT}
</div>
""", unsafe_allow_html=True)
