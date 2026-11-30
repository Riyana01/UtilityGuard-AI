"""
Generates synthetic sample bill and meter photos for instant 1-click hackathon evaluation.
"""
import os
from PIL import Image, ImageDraw, ImageFont


def create_demo_assets():
    os.makedirs("demo_samples", exist_ok=True)

    # 1. Generate Sample Bill (Billed Reading: 4821 kWh, 520 units)
    bill_img = Image.new("RGB", (700, 950), color="#F8FAFC")
    draw = ImageDraw.Draw(bill_img)

    # Header
    draw.rectangle([(0, 0), (700, 110)], fill="#1E293B")
    draw.text((30, 25), "TAMIL NADU ELECTRICITY BOARD (TANGEDCO)", fill="#FFFFFF")
    draw.text((30, 55), "ELECTRICITY CONSUMPTION BILL & TARIFF ASSESSMENT", fill="#94A3B8")
    draw.text((30, 80), "SECTION: CHENNAI SOUTH | CIRCLE: VELACHERY", fill="#38BDF8")

    # Consumer Box
    draw.rectangle([(30, 130), (670, 250)], outline="#CBD5E1", width=2, fill="#FFFFFF")
    draw.text((50, 145), "Consumer No: 03-241-098-4821", fill="#0F172A")
    draw.text((380, 145), "Bill No: EB/2024/08/99812", fill="#0F172A")
    draw.text((50, 175), "Consumer Name: K. Senthil Nathan", fill="#334155")
    draw.text((380, 175), "Tariff: LT-1A Domestic", fill="#334155")
    draw.text((50, 205), "Billing Date: 12-AUG-2024", fill="#334155")
    draw.text((380, 205), "Due Date: 31-AUG-2024", fill="#E11D48")

    # Meter Reading Table Header
    draw.rectangle([(30, 280), (670, 320)], fill="#334155")
    draw.text((45, 292), "PREV READING", fill="#FFFFFF")
    draw.text((210, 292), "CURRENT (BILLED)", fill="#FFFFFF")
    draw.text((380, 292), "UNITS BILLED", fill="#FFFFFF")
    draw.text((530, 292), "METER NO.", fill="#FFFFFF")

    # Meter Reading Values (Billed as 4821)
    draw.rectangle([(30, 320), (670, 390)], outline="#CBD5E1", width=1, fill="#FFFFFF")
    draw.text((65, 345), "4301.0", fill="#0F172A")
    draw.text((230, 345), "4821.0", fill="#DC2626")  # The misread value!
    draw.text((410, 345), "520.0", fill="#0F172A")
    draw.text((525, 345), "LNT-48291A", fill="#334155")

    # Tariff Assessment Details
    draw.rectangle([(30, 420), (670, 700)], outline="#CBD5E1", width=1, fill="#FFFFFF")
    draw.text((50, 440), "Slab-wise Energy Charges Calculation:", fill="#0F172A")
    draw.text((50, 475), "0 - 100 units : Free / Subsidized", fill="#475569")
    draw.text((500, 475), "₹ 0.00", fill="#0F172A")
    draw.text((50, 510), "101 - 200 units (100 units @ ₹2.25)", fill="#475569")
    draw.text((500, 510), "₹ 225.00", fill="#0F172A")
    draw.text((50, 545), "201 - 400 units (200 units @ ₹4.50)", fill="#475569")
    draw.text((500, 545), "₹ 900.00", fill="#0F172A")
    draw.text((50, 580), "401 - 500 units (100 units @ ₹6.00)", fill="#475569")
    draw.text((500, 580), "₹ 600.00", fill="#0F172A")
    draw.text((50, 615), "Above 500 units (20 units @ ₹8.00)", fill="#DC2626")
    draw.text((500, 615), "₹ 160.00", fill="#DC2626")

    draw.line([(50, 650), (650, 650)], fill="#E2E8F0", width=2)
    draw.text((50, 665), "Energy Charges Subtotal:", fill="#0F172A")
    draw.text((500, 665), "₹ 1,885.00", fill="#0F172A")

    # Summary Box
    draw.rectangle([(30, 720), (670, 830)], fill="#FEF2F2", outline="#FCA5A5", width=2)
    draw.text((50, 735), "Fixed Meter Charge: ₹ 50.00 | Electricity Duty (5%): ₹ 94.25", fill="#475569")
    draw.text((50, 775), "TOTAL AMOUNT PAYABLE: ₹ 2,029.25", fill="#991B1B")

    # Barcode & Disclaimer
    draw.text((50, 860), "||||| |||||| |||||||| |||| |||||||||| |||| ||||||", fill="#334155")
    draw.text((50, 895), "* SAMPLE DEMO BILL GENERATED FOR UTILITYGUARD AI HACKATHON *", fill="#94A3B8")

    bill_path = os.path.join("demo_samples", "sample_bill.png")
    bill_img.save(bill_path)

    # 2. Generate Sample Meter Photo (Physical dial actually shows 4281 kWh!)
    meter_img = Image.new("RGB", (700, 600), color="#334155")
    m_draw = ImageDraw.Draw(meter_img)

    # Meter Outer Enclosure
    m_draw.rounded_rectangle([(40, 40), (660, 560)], radius=30, fill="#E2E8F0", outline="#94A3B8", width=4)
    m_draw.rounded_rectangle([(70, 70), (630, 530)], radius=20, fill="#F8FAFC", outline="#CBD5E1", width=2)

    # Brand & Spec
    m_draw.text((100, 95), "L&T METERS — STATIC SINGLE PHASE 2-WIRE", fill="#1E293B")
    m_draw.text((100, 120), "TYPE: ER100B | 240V, 5-30A, 50Hz, 3200 imp/kWh", fill="#64748B")
    m_draw.text((100, 140), "PROPERTY OF TANGEDCO | SR NO: LNT-48291A", fill="#2563EB")

    # Digital LCD Frame
    m_draw.rectangle([(130, 180), (570, 340)], fill="#0F172A", outline="#475569", width=4)
    m_draw.rectangle([(145, 195), (555, 325)], fill="#1E293B")

    # Digital Counter Digits (Shows 04281.4 kWh — NOTICE 4281 vs billed 4821!)
    # Black digits on LCD background
    m_draw.rectangle([(165, 215), (465, 305)], fill="#64748B")
    m_draw.text((195, 235), "0 4 2 8 1", fill="#0F172A")
    m_draw.text((360, 235), " . 4", fill="#EF4444")
    m_draw.text((485, 255), "kWh", fill="#38BDF8")

    # Indicators
    m_draw.ellipse([(160, 380), (180, 400)], fill="#EF4444")
    m_draw.text((190, 382), "Pulse / Cal (3200 imp/kWh)", fill="#475569")

    m_draw.ellipse([(380, 380), (400, 400)], fill="#22C55E")
    m_draw.text((410, 382), "Earth / Normal Load", fill="#475569")

    m_draw.text((100, 460), "PHYSICAL METER AT PREMISES — PHOTOGRAPH EVIDENCE", fill="#0F172A")
    m_draw.text((100, 485), "NOTICE: PHYSICAL READING IS 4281 (CONSUMED 120 UNITS, NOT 520!)", fill="#DC2626")

    meter_path = os.path.join("demo_samples", "sample_meter.png")
    meter_img.save(meter_path)

    print("Demo assets created in demo_samples/")


if __name__ == "__main__":
    create_demo_assets()
