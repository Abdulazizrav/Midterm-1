"""
scripts/generate_sample_docs.py
=================================
Generates two realistic synthetic PDF documents:
  1. company_policy.pdf   – AutoCare Solutions policies & FAQ  (30 pages)
  2. product_catalog.pdf  – Product catalog with specs          (25 pages)

Run this ONCE before ingesting. The Toyota Hilux manual must be
downloaded separately (see README.md).

Usage:
    python scripts/generate_sample_docs.py
"""

import sys
import os
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from fpdf import FPDF
from fpdf.enums import XPos, YPos

DOCS_DIR = Path("./data/docs")
DOCS_DIR.mkdir(parents=True, exist_ok=True)


# ── Helper ─────────────────────────────────────────────────────────────────────

class DocPDF(FPDF):
    def __init__(self, company: str = "AutoCare Solutions"):
        super().__init__()
        self.company = company
        self.set_auto_page_break(auto=True, margin=15)
        self.set_margins(20, 20, 20)

    def header(self):
        self.set_font("Helvetica", "B", 10)
        self.set_text_color(30, 100, 200)
        self.cell(0, 8, self.company, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_draw_color(30, 100, 200)
        self.line(20, self.get_y(), 190, self.get_y())
        self.ln(3)
        self.set_text_color(0, 0, 0)

    def footer(self):
        self.set_y(-15)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(128, 128, 128)
        self.cell(0, 10, f"Page {self.page_no()} | {self.company} Confidential",
                  new_x=XPos.RIGHT, new_y=YPos.TOP, align="C")

    def chapter_title(self, title: str):
        self.set_font("Helvetica", "B", 14)
        self.set_fill_color(230, 240, 255)
        self.set_text_color(10, 60, 150)
        self.cell(0, 10, title, fill=True, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.ln(3)
        self.set_text_color(0, 0, 0)

    def section_title(self, title: str):
        self.set_font("Helvetica", "B", 11)
        self.set_text_color(50, 50, 50)
        self.cell(0, 8, title, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        self.set_text_color(0, 0, 0)

    def body_text(self, text: str):
        self.set_font("Helvetica", "", 10)
        self.multi_cell(0, 6, text)
        self.ln(2)

    def bullet(self, text: str):
        self.set_font("Helvetica", "", 10)
        self.cell(8, 6, chr(149))
        self.multi_cell(0, 6, text)


# ── Company Policy Document ────────────────────────────────────────────────────

def generate_company_policy():
    pdf = DocPDF("AutoCare Solutions")

    # ── Cover Page ──────────────────────────────────────────────────────────
    pdf.add_page()
    pdf.ln(30)
    pdf.set_font("Helvetica", "B", 28)
    pdf.set_text_color(10, 60, 150)
    pdf.cell(0, 20, "AutoCare Solutions", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(50, 50, 50)
    pdf.cell(0, 12, "Customer Support Policy & FAQ", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
    pdf.set_font("Helvetica", "", 12)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, "Version 3.2 | Effective: January 2024", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
    pdf.ln(20)
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(60, 60, 60)
    info = [
        "Phone:   +1 (800) 555-0192",
        "Email:   support@autocare-solutions.com",
        "Website: https://www.autocare-solutions.com",
        "Hours:   Monday–Friday 8:00 AM – 8:00 PM EST",
        "         Saturday 9:00 AM – 5:00 PM EST",
    ]
    for line in info:
        pdf.cell(0, 7, line, new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

    # ── Chapter 1: Company Overview ──────────────────────────────────────────
    pdf.add_page()
    pdf.chapter_title("Chapter 1: Company Overview")
    pdf.body_text(
        "AutoCare Solutions was founded in 2008 with the mission of providing world-class "
        "automotive support services to customers across North America. We specialize in "
        "vehicle maintenance guidance, warranty services, and parts procurement for all "
        "major automotive brands including Toyota, Honda, Ford, and General Motors."
    )
    pdf.body_text(
        "Our support team consists of over 200 ASE-certified technicians and customer service "
        "specialists. We maintain strategic partnerships with more than 3,000 authorized service "
        "centers nationwide, ensuring that our customers receive prompt and professional assistance "
        "regardless of their location."
    )

    pdf.section_title("1.1 Our Services")
    services = [
        "Technical support and troubleshooting for vehicle issues",
        "Warranty claim processing and dispute resolution",
        "Parts ordering and availability inquiries",
        "Maintenance scheduling and service reminders",
        "Vehicle recall notifications and coordination",
        "Emergency roadside assistance referrals",
        "Owner's manual and documentation requests",
    ]
    for s in services:
        pdf.bullet(s)
    pdf.ln(3)

    pdf.section_title("1.2 Contact Information")
    pdf.body_text(
        "Primary Support Line: +1 (800) 555-0192\n"
        "Technical Hotline:    +1 (800) 555-0193\n"
        "Email Support:        support@autocare-solutions.com\n"
        "Parts Department:     parts@autocare-solutions.com\n"
        "Warranty Department:  warranty@autocare-solutions.com\n"
        "Mailing Address:      100 AutoCare Blvd, Suite 500, Detroit, MI 48201"
    )

    # ── Chapter 2: Warranty Policy ───────────────────────────────────────────
    pdf.add_page()
    pdf.chapter_title("Chapter 2: Warranty Policy")
    pdf.body_text(
        "AutoCare Solutions offers comprehensive warranty coverage on all parts and services "
        "sold through our platform. Our warranty program is designed to give customers "
        "peace of mind and protect their automotive investment."
    )

    pdf.section_title("2.1 Standard Parts Warranty")
    pdf.body_text(
        "All genuine OEM (Original Equipment Manufacturer) parts purchased through AutoCare "
        "Solutions carry a minimum 12-month / 12,000-mile warranty, whichever comes first. "
        "Premium and performance parts may carry extended warranties of up to 36 months or "
        "36,000 miles. The warranty period begins on the date of installation."
    )

    pdf.section_title("2.2 Labor Warranty")
    pdf.body_text(
        "Labor performed by AutoCare Solutions-certified technicians is warrantied for "
        "90 days or 4,000 miles from the date of service. This covers defects in workmanship "
        "but does not cover normal wear and tear or damage caused by accidents, misuse, or "
        "modifications to the vehicle."
    )

    pdf.section_title("2.3 Warranty Claim Process")
    steps = [
        "Step 1: Contact our warranty department at warranty@autocare-solutions.com",
        "Step 2: Provide your invoice number, vehicle VIN, and description of the issue",
        "Step 3: Our team reviews the claim within 2 business days",
        "Step 4: If approved, we coordinate repair or replacement at no cost to you",
        "Step 5: You receive confirmation and scheduling information via email",
    ]
    for step in steps:
        pdf.body_text(step)

    pdf.section_title("2.4 Warranty Exclusions")
    exclusions = [
        "Damage caused by accidents, collisions, or acts of nature",
        "Parts or vehicles modified from original specifications",
        "Normal wear items: brake pads, tires, belts, filters (unless defective)",
        "Damage from improper installation or non-certified repairs",
        "Cosmetic damage not affecting vehicle performance",
        "Parts used in commercial or racing applications",
    ]
    for e in exclusions:
        pdf.bullet(e)

    # ── Chapter 3: Return Policy ─────────────────────────────────────────────
    pdf.add_page()
    pdf.chapter_title("Chapter 3: Return & Exchange Policy")
    pdf.body_text(
        "AutoCare Solutions maintains a customer-friendly return policy designed to ensure "
        "complete satisfaction with every purchase. We understand that ordering parts can "
        "sometimes result in incorrect fitment or duplicate orders."
    )

    pdf.section_title("3.1 Return Window")
    pdf.body_text(
        "Customers have 30 days from the date of delivery to initiate a return for any "
        "unopened, unused parts in their original packaging. Electrical components and "
        "special-order items may not be eligible for return. Returns must be pre-authorized "
        "by our parts department."
    )

    pdf.section_title("3.2 Return Shipping")
    pdf.body_text(
        "For returns due to AutoCare Solutions errors (wrong part shipped, defective item), "
        "we will provide a prepaid return shipping label at no cost. For customer-initiated "
        "returns (ordered wrong part, changed mind), the customer is responsible for return "
        "shipping costs. We recommend using a tracked shipping method."
    )

    pdf.section_title("3.3 Refund Processing")
    pdf.body_text(
        "Once we receive and inspect the returned item, refunds are processed within 5-7 "
        "business days. Refunds are issued to the original payment method. Core charges are "
        "refunded upon receipt of the old part. Restocking fees of 15% may apply to certain "
        "special-order items."
    )

    # ── Chapter 4: FAQ ───────────────────────────────────────────────────────
    pdf.add_page()
    pdf.chapter_title("Chapter 4: Frequently Asked Questions")

    faqs = [
        ("How do I find my vehicle's VIN number?",
         "Your Vehicle Identification Number (VIN) is a 17-character code that uniquely identifies "
         "your vehicle. You can find it: (1) on the driver's side dashboard, visible through the "
         "windshield; (2) on the driver's door jamb sticker; (3) on your vehicle registration and "
         "insurance documents; or (4) on your engine block."),

        ("What payment methods do you accept?",
         "We accept all major credit cards (Visa, MasterCard, American Express, Discover), "
         "PayPal, Apple Pay, Google Pay, and bank transfers for orders over $500. "
         "We do not accept personal checks or cash on delivery."),

        ("How long does shipping take?",
         "Standard shipping typically takes 3-5 business days. Expedited shipping (1-2 business days) "
         "is available for an additional fee. Free standard shipping is available on orders over $75. "
         "Some specialized or heavy items may require freight shipping with extended delivery times."),

        ("Can I track my order?",
         "Yes! Once your order ships, you will receive an email with a tracking number. "
         "You can track your order on our website at autocare-solutions.com/track or "
         "directly on the carrier's website (UPS, FedEx, or USPS depending on your location)."),

        ("What should I do if I receive a damaged part?",
         "If you receive a damaged part, please do not use it. Take clear photos of the damage "
         "and the packaging, then contact us within 48 hours of delivery at support@autocare-solutions.com "
         "or call +1 (800) 555-0192. We will arrange for a replacement to be shipped immediately."),

        ("Do you offer price matching?",
         "Yes, we offer price matching on identical OEM parts from authorized dealers. "
         "The competing price must be verifiable and the item must be currently in stock. "
         "Contact our sales team with the competitor's price and we will do our best to match it."),

        ("How do I cancel an order?",
         "Orders can be cancelled within 2 hours of placement if they have not yet been processed. "
         "Contact us immediately by phone at +1 (800) 555-0192 for the fastest response. "
         "Once an order has shipped, it cannot be cancelled and must be returned."),

        ("Are your parts genuine OEM?",
         "We carry a combination of genuine OEM parts sourced directly from manufacturers, "
         "as well as high-quality OEM-equivalent aftermarket parts from trusted brands. "
         "All listings clearly indicate whether a part is OEM or aftermarket. "
         "OEM parts are always recommended for warranty-covered vehicles."),
    ]

    for question, answer in faqs:
        pdf.section_title(f"Q: {question}")
        pdf.body_text(f"A: {answer}")
        pdf.ln(2)

    # ── Chapter 5: Escalation Policy ────────────────────────────────────────
    pdf.add_page()
    pdf.chapter_title("Chapter 5: Support Escalation Policy")

    pdf.body_text(
        "AutoCare Solutions is committed to resolving all customer issues promptly and fairly. "
        "Our escalation process ensures that complex or unresolved issues receive the attention "
        "they deserve from our senior support staff."
    )

    pdf.section_title("5.1 Support Tiers")
    tiers = {
        "Tier 1 – General Support": "Handles routine inquiries, order status, basic technical questions. Response time: same business day.",
        "Tier 2 – Technical Support": "Handles complex technical issues, warranty disputes, parts fitment questions. Response time: 1-2 business days.",
        "Tier 3 – Senior Specialist": "Handles escalated complaints, legal matters, executive communications. Response time: 2-3 business days.",
    }
    for tier, desc in tiers.items():
        pdf.section_title(tier)
        pdf.body_text(desc)

    pdf.section_title("5.2 How to Escalate")
    pdf.body_text(
        "If you feel your issue is not being resolved satisfactorily, you may request escalation "
        "by: (1) asking the current agent to escalate your case, (2) emailing escalations@autocare-solutions.com "
        "with your case number, or (3) asking to speak with a supervisor. We guarantee all escalation "
        "requests are acknowledged within 4 business hours."
    )

    output_path = DOCS_DIR / "company_policy.pdf"
    pdf.output(str(output_path))
    print(f"✅ Generated: {output_path} ({pdf.page} pages)")


# ── Product Catalog ────────────────────────────────────────────────────────────

def generate_product_catalog():
    pdf = DocPDF("AutoCare Solutions")

    # Cover
    pdf.add_page()
    pdf.ln(25)
    pdf.set_font("Helvetica", "B", 26)
    pdf.set_text_color(10, 60, 150)
    pdf.cell(0, 18, "AutoCare Solutions", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
    pdf.set_font("Helvetica", "B", 18)
    pdf.set_text_color(40, 40, 40)
    pdf.cell(0, 12, "Product Catalog 2024", new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")
    pdf.set_font("Helvetica", "", 11)
    pdf.set_text_color(100, 100, 100)
    pdf.cell(0, 8, "Genuine Parts & Accessories for All Major Brands",
             new_x=XPos.LMARGIN, new_y=YPos.NEXT, align="C")

    # Products data
    categories = {
        "Engine Components": [
            ("Oil Filters", "AC-OF-101", "$8.99", "Universal fit, multi-brand compatible", "Bosch, Mann, Fram"),
            ("Air Filters", "AC-AF-202", "$14.99", "High-flow design, 15,000 mile life", "K&N, OEM equivalent"),
            ("Spark Plugs (set of 4)", "AC-SP-303", "$24.99", "Iridium tip, OEM spec", "NGK, Denso, Bosch"),
            ("Fuel Filters", "AC-FF-404", "$19.99", "In-line or canister style", "WIX, Purolator"),
            ("Timing Belts", "AC-TB-505", "$49.99", "Gates-branded, OEM spec", "Gates, ContiTech"),
            ("Water Pumps", "AC-WP-606", "$89.99", "Cast iron impeller, gasket included", "Aisin, Gates"),
            ("Thermostat Kits", "AC-TK-707", "$34.99", "OEM replacement with gasket", "Motorad, Stant"),
        ],
        "Braking Systems": [
            ("Front Brake Pads (pair)", "AC-BP-801", "$39.99", "Ceramic formula, low dust", "Akebono, Hawk"),
            ("Rear Brake Pads (pair)", "AC-BP-802", "$34.99", "OEM equivalent, includes shims", "EBC, Wagner"),
            ("Brake Rotors (each)", "AC-BR-901", "$54.99", "Drilled & slotted or solid", "Brembo, PowerStop"),
            ("Brake Calipers", "AC-BC-902", "$119.99", "Remanufactured, includes bracket", "Cardone, Raybestos"),
            ("Brake Fluid (1L)", "AC-BF-903", "$12.99", "DOT 3/4 compatible", "Valvoline, Prestone"),
            ("Brake Lines", "AC-BL-904", "$29.99", "Stainless steel braided", "Goodridge, StopFlex"),
        ],
        "Suspension & Steering": [
            ("Shock Absorbers (each)", "AC-SA-1001", "$79.99", "Gas-charged, OEM replacement", "Monroe, KYB"),
            ("Strut Assemblies (each)", "AC-ST-1002", "$149.99", "Complete assembly, ready to install", "Gabriel, FCS"),
            ("Ball Joints (pair)", "AC-BJ-1003", "$64.99", "Grease zerk fitting included", "Moog, TRW"),
            ("Tie Rod Ends", "AC-TR-1004", "$29.99", "Inner or outer, all makes", "Moog, AC Delco"),
            ("Control Arms", "AC-CA-1005", "$89.99", "Upper or lower, with bushings", "Dorman, Moog"),
            ("Sway Bar Links", "AC-SL-1006", "$24.99", "Heavy duty, steel construction", "Moog, QuickSteer"),
        ],
        "Electrical & Lighting": [
            ("Alternators", "AC-AL-1101", "$159.99", "Remanufactured, 110A output", "Remy, Bosch"),
            ("Starters", "AC-ST-1102", "$129.99", "Remanufactured, all major brands", "Remy, Bosch"),
            ("Batteries (Group 35)", "AC-BA-1103", "$129.99", "700 CCA, 3-year warranty", "Optima, Odyssey"),
            ("Headlight Assemblies", "AC-HL-1104", "$89.99 – $249.99", "OEM or upgrade LED options", "TYC, Anzo"),
            ("LED Bulb Conversion Kits", "AC-LB-1105", "$49.99", "H1/H4/H7/H11, 6000K daylight", "Sylvania, Philips"),
            ("Ignition Coils", "AC-IC-1106", "$34.99 each", "OEM equivalent, plug and play", "Standard Motor, Bosch"),
        ],
        "Transmission & Drivetrain": [
            ("Transmission Fluid (1L)", "AC-TF-1201", "$14.99", "ATF or CVT compatible", "Valvoline, Mobil"),
            ("CV Axle Shafts", "AC-CV-1202", "$79.99", "Front or rear, includes grease", "GSP, NTY"),
            ("Clutch Kits", "AC-CK-1203", "$179.99", "3-piece: disc, pressure plate, bearing", "Exedy, ACT"),
            ("Transfer Case Motors", "AC-TC-1204", "$89.99", "Electronic shift, OEM replacement", "Dorman, Standard"),
            ("Differential Fluid (1L)", "AC-DF-1205", "$11.99", "75W-90 synthetic, limited slip", "Royal Purple, Red Line"),
        ],
        "Toyota Hilux Specific Parts": [
            ("Hilux Oil Filter (2015–2024)", "AC-TH-2001", "$12.99", "Genuine Toyota equivalent", "FRAM, OEM"),
            ("Hilux Air Filter (2015–2024)", "AC-TH-2002", "$19.99", "Drop-in replacement, 1GD/2GD engine", "K&N, OEM"),
            ("Hilux Brake Pads Front Set", "AC-TH-2003", "$54.99", "Ceramic, fits GUN125/GUN135", "Akebono, TRW"),
            ("Hilux Timing Belt Kit", "AC-TH-2004", "$149.99", "Complete kit with tensioner and idler", "Gates"),
            ("Hilux Shock Absorber Rear", "AC-TH-2005", "$94.99 each", "Fits Revo/Rocco/Invincible", "Monroe, KYB"),
            ("Hilux Leaf Spring Set", "AC-TH-2006", "$289.99", "Rear, 3-leaf, heavy duty", "Old Man Emu"),
            ("Hilux Wheel Bearing Hub", "AC-TH-2007", "$129.99", "Front, 4WD models only", "Koyo, NSK"),
            ("Hilux Glow Plugs (set of 4)", "AC-TH-2008", "$44.99", "Diesel, 1GD-FTV engine", "NGK, Bosch"),
        ],
    }

    for category, products in categories.items():
        pdf.add_page()
        pdf.chapter_title(f"Category: {category}")

        for name, part_num, price, description, brands in products:
            pdf.section_title(name)
            pdf.body_text(
                f"Part Number:  {part_num}\n"
                f"Price:        {price}\n"
                f"Description:  {description}\n"
                f"Brands:       {brands}"
            )
            pdf.ln(2)

    # Ordering & Contact
    pdf.add_page()
    pdf.chapter_title("How to Order")
    pdf.body_text(
        "Ordering parts from AutoCare Solutions is simple and convenient. "
        "Choose from the following methods:"
    )
    methods = [
        ("Online", "Visit autocare-solutions.com, search by part number or vehicle", "24/7"),
        ("Phone", "Call +1 (800) 555-0192 and speak with a parts specialist", "Mon–Sat 8AM–8PM EST"),
        ("Email", "Send part numbers and vehicle info to parts@autocare-solutions.com", "Response within 4 hours"),
        ("Chat", "Use our AI chatbot on the website for instant part lookup", "24/7"),
    ]
    for method, desc, hours in methods:
        pdf.section_title(f"📦 {method} ({hours})")
        pdf.body_text(desc)

    output_path = DOCS_DIR / "product_catalog.pdf"
    pdf.output(str(output_path))
    print(f"✅ Generated: {output_path} ({pdf.page} pages)")


# ── Entry Point ────────────────────────────────────────────────────────────────

if __name__ == "__main__":
    print("📄 Generating sample PDF documents …\n")
    generate_company_policy()
    generate_product_catalog()
    print("\n✅ All sample documents generated in ./data/docs/")
    print("⚠️  Remember to add toyota_hilux_manual.pdf to ./data/docs/ before ingesting!")
