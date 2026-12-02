#!/usr/bin/env python3
"""Generate a 3-page Tamil action guide PDF for International Remote Freelance
& Software Contracting ($180/day ≈ Rs 15,000/day) and save to /sdcard/Download."""

import os
import shutil
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from scripts.tamil_pdf_renderer import AMBER, BLUE, GREEN, NAVY, PURPLE, TEAL, images_to_pdf, render_tamil_page

DOWNLOAD_DIR = "/sdcard/Download"


def build_freelance_guide() -> str:
    out_dir = os.path.join(BASE_DIR, "freelance_pack")
    pages_dir = os.path.join(out_dir, "guide_pages")
    os.makedirs(pages_dir, exist_ok=True)

    pages_spec = [
        (
            "International Remote Freelance — ₹15,000/நாள் வழிகாட்டி",
            "Upwork / Direct Global Clients ($35–$50/hr) -> Indian Bank Account",
            [
                ("1. ₹15,000 / நாள் கணக்கு எப்படிச் சாத்தியம்?", [
                    "• 1 டாலர் ≈ ₹84 என்பதால், தினமும் ₹15,000 = சுமார் $180 / நாள்.",
                    "• கணக்கு 1 (Hourly): வெளிநாட்டுக் கிளையண்ட் ஒருவருக்கு $40/hr வீதம் தினமும் 4.5 மணி நேரம் வேலை செய்தால் = $180/நாள் (₹15,120/நாள்!).",
                    "• கணக்கு 2 (Fixed MVP): 5 நாட்களில் ஒரு Android AI App / Automation உருவாக்கி $750–$1,200 (₹63,000–₹1,00,000) வசூலிப்பது.",
                    "• இதில் பெரிய பலம்: ஒவ்வொரு கிளையண்ட்டின் கோடிங், டெஸ்டிங், CI Build, API வேலைகளையும் Jarvis/AI மூலம் 5x வேகத்தில் முடிக்கலாம்!",
                ], BLUE),
                ("2. உங்களிடம் ஏற்கனவே உள்ள சர்வதேச Portfolio ஆதாரங்கள்", [
                    "• BOSS AI IDE (Kotlin + Jetpack Compose + GitHub Actions CI): github.com/ytamilboys-code/boss-ai-ide.",
                    "• BOSS AI Flutter Client: github.com/ytamilboys-code/boss-ai-flutter.",
                    "• VaakFlow (Gemini Enterprise Voice Agent): Build with Google Gemini (Hack2skill).",
                    "• Tamil AI Media & SEO Engine: Python + FFmpeg + Automated Multi-Platform Publisher.",
                    "• உங்கள் பிரத்யேக ஆங்கில Portfolio இணையதளம் தயார்: freelance_pack/portfolio/index.html",
                ], TEAL),
            ],
        ),
        (
            "Upwork & Direct Clients பெறுவதற்கான படிப்படியான திட்டம்",
            "அனைத்துத் தயார் உரைகளும் upwork_and_outreach_kit.md கோப்பில் உள்ளன",
            [
                ("3. இன்று இரவே செய்ய வேண்டிய Setup (30 நிமிடங்கள்)", [
                    "• படி 1: Upwork.com & Contra.com-இல் 'Android (Kotlin/Compose) & Flutter AI App Developer | Gemini Agents' தலைப்பில் Profile உருவாக்கவும்.",
                    "• படி 2: முதல் 2-3 reviews வரும் வரை $30/hr எனத் தொடங்கி, பிறகு $40–$50/hr-க்கு உயர்த்தவும்.",
                    "• படி 3: Portfolio பகுதியில் BOSS AI IDE, BOSS AI Flutter, VaakFlow ஆகியவற்றைச் சேர்க்கவும்.",
                    "• படி 4: உங்கள் PAN + Bank A/c கொடுத்து Skydo அல்லது Wise கணக்கு தயாரிக்கவும் (24–48 மணி நேரத்தில் வங்கிக்குப் பணம் வரும்!).",
                ], GREEN),
                ("4. வேலைகளுக்கு Proposal அனுப்பும் முறை (AI + Human)", [
                    "• Upwork-இல் 'Kotlin Compose AI', 'Flutter MVP', 'Gemini Agent', 'FFmpeg Automation' ஆகிய வேலைகளைத் தேடுங்கள்.",
                    "• ஒவ்வொரு வேலைக்கும் upwork_and_outreach_kit.md-இல் உள்ள Template A/B/C-ஐ பயன்படுத்தி, அந்தக் கிளையண்ட் பிரச்சனைக்கேற்ப தனிப்பயன் Proposal அனுப்புங்கள்.",
                    "• வேலை கிடைத்தவுடன், அந்த Spec-ஐ என்னிடம் (Jarvis) கொடுத்தால் Milestone 1, 2, 3 கோடிங் & டெஸ்டுகளை வேகமாக உருவாக்கித் தருவேன்.",
                ], PURPLE),
            ],
        ),
        (
            "வங்கிப் பணப் பரிமாற்றம் & உருவாக்கிய கோப்புகள்",
            "Wise / Skydo / Payoneer & India Compliance விவரங்கள்",
            [
                ("5. இந்திய வங்கிக் கணக்கிற்குப் பணம் பெறும் சிறந்த வழிகள்", [
                    "• Skydo: நேரடி வெளிநாட்டுக் கிளையண்ட்களுக்கு ($500+) மிகச் சிறந்தது — ~24 மணி நேரத்தில் வங்கிக்கு கிரெடிட் + இலவச FIRA சான்றிதழ்.",
                    "• Wise: Hourly / வாராந்திரப் பணம் 0–24 மணி நேரத்தில் IMPS/NEFT வழியாக வரும்.",
                    "• Upwork Direct to Local Bank / Payoneer: Upwork வேலைகளுக்கு நேரடியாக இந்திய வங்கிக்கு மாற்றலாம்.",
                    "• GST குறிப்பு: மென்பொருள் ஏற்றுமதி (Export of Services) 0% GST சலுகைக்கு உட்பட்டது (GST + LUT பதிவு செய்த பின்); FIRA/FIRC PDF-களைச் சேமித்து வையுங்கள்.",
                ], AMBER),
                ("6. உருவாக்கப்பட்டுள்ள கோப்புகள் (உடனே பயன்படுத்தத் தயார்)", [
                    "• ஆங்கில Portfolio Website: freelance_pack/portfolio/index.html",
                    "• Upwork Bio & Proposal Templates: freelance_pack/upwork_and_outreach_kit.md",
                    "• Digital Storefront (₹199–₹999): storefront/index.html",
                    "• 64-தலைப்பு தமிழ் E-Book PDF: /sdcard/Download/TNPSC_Tamil_GK_Mega_Bundle_Vol1.pdf",
                    "• இந்தத் தமிழ் வழிகாட்டி PDF: /sdcard/Download/International_Freelance_15k_Day_Guide_Tamil.pdf",
                ], NAVY),
            ],
        ),
    ]

    pngs = []
    total = len(pages_spec)
    for i, (pt, ps, secs) in enumerate(pages_spec, 1):
        out_p = os.path.join(pages_dir, f"fl_p{i:02d}.png")
        render_tamil_page(
            i,
            total,
            pt,
            ps,
            "BOSS Digital Studio • Vinoth Kumar • International Remote Contracting Pack",
            secs,
            out_p,
        )
        pngs.append(out_p)

    pdf_path = os.path.join(out_dir, "International_Freelance_15k_Day_Guide_Tamil.pdf")
    images_to_pdf(pngs, pdf_path, quality=88)
    dl_pdf = os.path.join(DOWNLOAD_DIR, "International_Freelance_15k_Day_Guide_Tamil.pdf")
    shutil.copy2(pdf_path, dl_pdf)
    return dl_pdf


if __name__ == "__main__":
    p = build_freelance_guide()
    print("FREELANCE_GUIDE:", p, os.path.getsize(p), "bytes")
