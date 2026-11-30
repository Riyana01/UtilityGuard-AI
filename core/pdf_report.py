"""
PDF Verification Report Generator for UtilityGuard AI.
Uses ReportLab to compile a professional, audit-ready verification dossier.
"""
import io
import os
from datetime import datetime
from typing import Dict, Any, Optional

from reportlab.lib.pagesizes import letter
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, KeepTogether, HRFlowable
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch

from config import DISCLAIMER_TEXT


def generate_verification_pdf(
    consumer_info: Dict[str, Any],
    audit_data: Dict[str, Any],
    discrepancy_data: Dict[str, Any],
    explanation_text: str = ""
) -> bytes:
    """
    Generates a high-quality PDF report in memory and returns raw bytes.
    """
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=36,
        leftMargin=36,
        topMargin=36,
        bottomMargin=36
    )

    styles = getSampleStyleSheet()

    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=20,
        leading=24,
        textColor=colors.HexColor('#0F172A'),
        spaceAfter=4
    )
    subtitle_style = ParagraphStyle(
        'DocSub',
        parent=styles['Normal'],
        fontSize=10,
        leading=13,
        textColor=colors.HexColor('#64748B'),
        spaceAfter=12
    )
    section_title = ParagraphStyle(
        'SecTitle',
        parent=styles['Heading2'],
        fontSize=13,
        leading=17,
        textColor=colors.HexColor('#1E293B'),
        spaceBefore=10,
        spaceAfter=6
    )
    body_style = ParagraphStyle(
        'BodyDark',
        parent=styles['Normal'],
        fontSize=9,
        leading=13,
        textColor=colors.HexColor('#334155')
    )
    disclaimer_style = ParagraphStyle(
        'Disclaimer',
        parent=styles['Normal'],
        fontSize=7.5,
        leading=10,
        textColor=colors.HexColor('#94A3B8')
    )
    flag_style = ParagraphStyle(
        'FlagStyle',
        parent=styles['Normal'],
        fontSize=11,
        leading=14,
        fontName='Helvetica-Bold',
        textColor=colors.HexColor('#DC2626') if discrepancy_data['severity'] in ['WARNING', 'CRITICAL'] else colors.HexColor('#16A34A')
    )

    elements = []

    # 1. Header Banner
    elements.append(Paragraph("UtilityGuard AI — Verification Summary Report", title_style))
    report_id = f"UGA-{datetime.now().strftime('%Y%m%d-%H%M%S')}"
    elements.append(Paragraph(
        f"<b>Audit Dossier ID:</b> {report_id} | <b>Generated:</b> {datetime.now().strftime('%d-%b-%Y %H:%M:%S')} | <b>Status:</b> Verification Assistant Draft",
        subtitle_style
    ))
    elements.append(HRFlowable(width="100%", thickness=1.5, color=colors.HexColor('#2563EB'), spaceAfter=10))

    # 2. Status & Severity Card
    sev = discrepancy_data['severity']
    status_text = f"Audit Finding: {sev} — {discrepancy_data.get('status_summary', 'Analysis Complete')}"
    status_table = Table(
        [[Paragraph(status_text, flag_style)]],
        colWidths=[540]
    )
    status_bg = colors.HexColor('#FEE2E2') if sev in ['WARNING', 'CRITICAL'] else colors.HexColor('#DCFCE7')
    status_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), status_bg),
        ('PADDING', (0, 0), (-1, -1), 8),
        ('BOX', (0, 0), (-1, -1), 1, colors.HexColor('#CBD5E1')),
        ('ALIGN', (0, 0), (-1, -1), 'CENTER')
    ]))
    elements.append(status_table)
    elements.append(Spacer(1, 10))

    # 3. Consumer & Bill Metadata Table
    elements.append(Paragraph("1. Account & Inspection Information", section_title))
    info_data = [
        [
            Paragraph("<b>Consumer / Service No:</b>", body_style),
            Paragraph(str(consumer_info.get("consumer_id", "N/A")), body_style),
            Paragraph("<b>Bill Number:</b>", body_style),
            Paragraph(str(consumer_info.get("bill_number", "N/A")), body_style)
        ],
        [
            Paragraph("<b>Billing Cycle Date:</b>", body_style),
            Paragraph(str(consumer_info.get("billing_date", "N/A")), body_style),
            Paragraph("<b>Tariff Category:</b>", body_style),
            Paragraph(str(consumer_info.get("tariff_category", "Domestic")), body_style)
        ],
        [
            Paragraph("<b>Due Date:</b>", body_style),
            Paragraph(str(consumer_info.get("due_date", "N/A")), body_style),
            Paragraph("<b>OCR Extraction Mode:</b>", body_style),
            Paragraph("Gemini Vision + Verified", body_style)
        ]
    ]
    meta_table = Table(info_data, colWidths=[130, 140, 130, 140])
    meta_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, -1), colors.HexColor('#F8FAFC')),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#E2E8F0')),
        ('PADDING', (0, 0), (-1, -1), 5),
    ]))
    elements.append(meta_table)
    elements.append(Spacer(1, 10))

    # 4. Comparative Meter Audit Table
    elements.append(Paragraph("2. Billed Statement vs Physical Meter Comparison", section_title))
    comp_data = [
        ["Parameter", "Billed Statement", "Physical Meter Photo", "Variance / Discrepancy"],
        [
            "Meter Reading",
            f"{audit_data['billed_reading']:.1f}",
            f"{audit_data['meter_reading']:.1f}",
            f"{audit_data['reading_difference']:+.1f} units"
        ],
        [
            "Units Consumed",
            f"{audit_data['billed_units']:.1f} units",
            f"{audit_data['expected_units']:.1f} units",
            f"{audit_data['units_difference']:+.1f} units ({audit_data['percentage_variance_units']:+.1f}%)"
        ],
        [
            "Assessed Bill Amount",
            f"₹ {audit_data['billed_amount']:,.2f}",
            f"₹ {audit_data['expected_amount']:,.2f}",
            f"₹ {audit_data['amount_difference']:+,.2f}"
        ]
    ]
    comp_table = Table(comp_data, colWidths=[150, 130, 130, 130])
    comp_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#1E293B')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#F1F5F9')]),
        ('PADDING', (0, 0), (-1, -1), 6),
        ('ALIGN', (1, 0), (-1, -1), 'CENTER')
    ]))
    elements.append(comp_table)
    elements.append(Spacer(1, 10))

    # 5. Deterministic Tariff Slab Breakdown Table
    elements.append(Paragraph("3. Deterministic Tariff Calculation Breakdown (Sample Rule Engine)", section_title))
    exp_calc = audit_data.get("expected_calculation", {})
    slab_rows = [["Slab Range", "Units Applied", "Rate / Unit", "Calculated Cost (INR)"]]
    for s in exp_calc.get("slab_breakdown", []):
        slab_rows.append([
            s["slab_range"],
            f"{s['units_in_slab']:.1f}",
            f"₹ {s['rate_per_unit']:.2f}",
            f"₹ {s['cost']:.2f}"
        ])
    slab_rows.append(["Energy Charges Total", f"{exp_calc.get('units_consumed', 0):.1f}", "-", f"₹ {exp_calc.get('energy_charges', 0):.2f}"])
    slab_rows.append(["Fixed Meter Fee", "-", "-", f"₹ {exp_calc.get('fixed_charges', 0):.2f}"])
    slab_rows.append([f"Electricity Duty ({exp_calc.get('duty_percent', 0)}%)", "-", "-", f"₹ {exp_calc.get('duty_amount', 0):.2f}"])
    slab_rows.append(["TOTAL EXPECTED AMOUNT", "-", "-", f"₹ {exp_calc.get('total_expected_bill', 0):,.2f}"])

    slab_table = Table(slab_rows, colWidths=[160, 120, 120, 140])
    slab_table.setStyle(TableStyle([
        ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#334155')),
        ('TEXTCOLOR', (0, 0), (-1, 0), colors.white),
        ('FONTNAME', (0, 0), (-1, 0), 'Helvetica-Bold'),
        ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#CBD5E1')),
        ('PADDING', (0, 0), (-1, -1), 4),
        ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#E2E8F0')),
        ('FONTNAME', (0, -1), (-1, -1), 'Helvetica-Bold'),
        ('ALIGN', (1, 0), (-1, -1), 'RIGHT'),
        ('ALIGN', (0, 0), (0, -1), 'LEFT')
    ]))
    elements.append(slab_table)
    elements.append(Spacer(1, 10))

    # 6. Diagnostic Reasons & Possible Explanations
    elements.append(Paragraph("4. Diagnostic Root-Cause Categorization", section_title))
    reasons = discrepancy_data.get("possible_reasons", [])
    for idx, r in enumerate(reasons[:4], 1):
        r_text = f"<b>{idx}. {r.get('title', '')}</b> ({r.get('category', '')} - Likelihood: <i>{r.get('likelihood', '')}</i>)<br/>{r.get('detail', '')}"
        elements.append(Paragraph(r_text, body_style))
        elements.append(Spacer(1, 4))

    elements.append(Spacer(1, 6))

    # 7. Verification Sign-off & Disclaimer
    elements.append(HRFlowable(width="100%", thickness=0.5, color=colors.HexColor('#94A3B8'), spaceBefore=8, spaceAfter=8))
    elements.append(Paragraph(f"<b>LEGAL & COMPLIANCE DISCLAIMER:</b> {DISCLAIMER_TEXT}", disclaimer_style))
    elements.append(Spacer(1, 6))

    signoff_data = [
        [
            Paragraph("<b>Consumer Signature:</b> ___________________________", body_style),
            Paragraph("<b>Section Officer / AE Inspection Seal:</b> ___________________________", body_style)
        ]
    ]
    sign_table = Table(signoff_data, colWidths=[270, 270])
    sign_table.setStyle(TableStyle([
        ('PADDING', (0, 0), (-1, -1), 4),
        ('VALIGN', (0, 0), (-1, -1), 'MIDDLE')
    ]))
    elements.append(sign_table)

    doc.build(elements)
    buffer.seek(0)
    return buffer.read()
