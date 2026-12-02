#!/usr/bin/env python3
"""Generate a 5-page Tamil PDF Report (Google_AI_Money_Earning_Report_Tamil.pdf)
using live computed projections & article repurposer results, rendered cleanly
with ffmpeg + libass (Noto Sans Tamil shaping) and saved to /sdcard/Download."""

import os
import shutil
import subprocess
import sys
import textwrap
from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from scripts.article_repurposer import repurpose_date
from scripts.revenue_calculator import compute_projections

FONTS_DIR = "/system/fonts"
DOWNLOAD_DIR = "/sdcard/Download"

NAVY = (15, 31, 61)
BLUE = (26, 115, 232)
TEAL = (0, 137, 123)
GREEN = (24, 128, 56)
AMBER = (217, 119, 6)
PURPLE = (123, 31, 162)
RED = (185, 28, 28)
CARD_BORDER = (210, 222, 238)
WHITE = (255, 255, 255)


def draw_card(draw: ImageDraw.ImageDraw, box, accent, radius=18):
    x0, y0, x1, y1 = box
    draw.rounded_rectangle(box, radius=radius, fill=WHITE, outline=CARD_BORDER, width=2)
    draw.rounded_rectangle((x0, y0 + 10, x0 + 9, y1 - 10), radius=5, fill=accent)


def render_tamil_page(page_num: int, total_pages: int, title: str, sections: list, out_png: str) -> None:
    W, H = 1240, 1754
    bg = Image.new("RGB", (W, H), (244, 248, 253))
    d = ImageDraw.Draw(bg)
    d.rectangle((0, 0, W, 178), fill=NAVY)
    d.rectangle((0, 170, W, 178), fill=BLUE)

    ass_lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {W}",
        f"PlayResY: {H}",
        "WrapStyle: 0",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        "Style: Title,Noto Sans Tamil,36,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
        "Style: Sub,Noto Sans Tamil,22,&H00BFDBFE,&H00BFDBFE,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
        "Style: SecHead,Noto Sans Tamil,27,&H00A64E17,&H00A64E17,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
        "Style: Body,Noto Sans Tamil,22,&H003B291E,&H003B291E,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
        "Style: Footer,Noto Sans Tamil,18,&H008B7464,&H008B7464,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,0,0,0,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        f"Dialogue: 0,0:00:00.00,0:00:05.00,Title,,0,0,0,,{{\\pos(60,42)}}{title}",
        f"Dialogue: 0,0:00:00.00,0:00:05.00,Sub,,0,0,0,,{{\\pos(60,104)}}Google & AI Money Earning Project  •  Vinoth Kumar  •  பக்கம் {page_num} / {total_pages}",
        "Dialogue: 0,0:00:00.00,0:00:05.00,Footer,,0,0,0,,{\\pos(620,1706)}google-ai-money-earning  |  தமிழ் முழு ரிப்போர்ட் (2026-12-02)",
    ]

    def wrap_ta(s: str, width: int = 70) -> list[str]:
        out: list[str] = []
        for p in s.split("\n"):
            if not p.strip():
                out.append("")
            else:
                out.extend(textwrap.wrap(p, width=width, break_long_words=False, break_on_hyphens=False))
        return out

    cy = 208
    for sec_title, bullets, col in sections:
        wrapped = [wrap_ta(b, 69) for b in bullets]
        total_lines = sum(max(1, len(wb)) for wb in wrapped)
        card_h = 82 + total_lines * 34 + len(bullets) * 12
        draw_card(d, (54, cy, W - 54, cy + card_h), col)

        r, g, b_c = col
        ass_col = f"&H00{b_c:02X}{g:02X}{r:02X}"
        ass_lines.append(
            f"Dialogue: 0,0:00:00.00,0:00:05.00,SecHead,,0,0,0,,{{\\c{ass_col}\\pos(86,{cy + 18})}}{sec_title}"
        )
        by = cy + 68
        for wb in wrapped:
            joined = "\\N".join(wb)
            ass_lines.append(f"Dialogue: 0,0:00:00.00,0:00:05.00,Body,,0,0,0,,{{\\pos(90,{by})}}{joined}")
            by += len(wb) * 34 + 12
        cy += card_h + 24

    tmp_bg = out_png + ".bg.png"
    tmp_ass = out_png + ".ass"
    bg.save(tmp_bg)
    with open(tmp_ass, "w", encoding="utf-8") as f:
        f.write("\n".join(ass_lines) + "\n")

    ass_esc = tmp_ass.replace(":", "\\:")
    subprocess.run(
        ["ffmpeg", "-y", "-i", tmp_bg, "-vf", f"ass='{ass_esc}':fontsdir={FONTS_DIR}", "-frames:v", "1", out_png],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    os.remove(tmp_bg)
    os.remove(tmp_ass)


def build_report() -> str:
    repurpose_res = repurpose_date("2026-12-02")
    proj = compute_projections()
    totals = proj["monthly_totals_inr"]
    streams_by_id = {s["id"]: s for s in proj["streams"]}

    yt = streams_by_id["youtube_shorts_ypp"]
    blog = streams_by_id["google_adsense_blog"]
    play = streams_by_id["play_store_admob"]
    gem = streams_by_id["gemini_msme_automation"]
    fb = streams_by_id["facebook_cross_post"]

    pages_spec = [
        (
            "Google & AI Money Earning — முழுத் திட்டம்",
            [
                ("1. உங்கள் தற்போதைய சொத்துக்கள் (Existing Assets)", [
                    "• இந்தப் ப்ராஜெக்ட் பூஜ்ஜியத்திலிருந்து தொடங்காமல், ஏற்கனவே உங்களிடம் உள்ள 4 அமைப்புகளை நேரடி வருமானமாக மாற்றுகிறது:",
                    "1) YouTube Channel (Vinoth Boys vlogs) & tamil-ai-media-automation (தினமும் 5 Shorts + 3 Posters).",
                    "2) BOSS AI Android / Flutter / IDE Apps (GitHub repos & 74 MB APK தயார் நிலையில் உள்ளது).",
                    "3) Build with Google Gemini (VaakFlow — PS 02) இன்று Hack2skill-இல் வெற்றிகரமாக சமர்ப்பிக்கப்பட்டுள்ளது.",
                    "4) Facebook Page Content Library Cross-Share அமைப்பு (YouTube லிங்குகளுடன் Reels).",
                ], BLUE),
                ("2. Google வழியாக 5 நிலையான வருமான வழிகள்", [
                    "• வழி 1: YouTube Shorts & Long-Form AdSense (YPP + Brand Sponsorships).",
                    "• வழி 2: Google AdSense Tamil GK & TNPSC Web Portal (தினசரி Shorts-ஐ SEO கட்டுரைகளாக மாற்றுதல்).",
                    "• வழி 3: Google Play Store + AdMob + Pro சந்தா (BOSS AI App மூலம் விளம்பர & சந்தா வருமானம்).",
                    "• வழி 4: Gemini AI B2B Automation சேவைகள் & Hackathons (VaakFlow போன்ற MSME டூல்கள்).",
                    "• வழி 5: Facebook Reels Bonus & YouTube Traffic Funnel.",
                ], TEAL),
            ],
        ),
        (
            "வழி 1 & 2: YouTube AdSense + Google AdSense Auto-Blog",
            [
                ("3. YouTube Shorts & Long-Form வருமான அமைப்பு", [
                    "• YPP தகுதி: 1,000 Subscribers + (90 நாட்களில் 10M Shorts Views அல்லது 12 மாதங்களில் 4,000 Watch Hours).",
                    "• முக்கிய உத்தி: Shorts மூலம் வேகமாக Subscribers சேர்த்து, வாரம் 2 முறை 8-நிமிட 'TNPSC / தமிழ் வரலாறு Compilation' நீள வீடியோ போட வேண்டும் (Long video RPM ~₹45 vs Shorts RPM ~₹3.5).",
                    f"• கணிப்பு: தொடக்க நிலை ₹{yt['conservative']:,.0f} -> நடுத்தர நிலை ₹{yt['moderate']:,.0f} -> வளர்ச்சி நிலை ₹{yt['growth']:,.0f} / மாதம்.",
                ], RED),
                ("4. Google AdSense Auto-Blog Repurposer (உருவாக்கப்பட்டது!)", [
                    f"• இன்றைய 2026-12-02 தமிழ் மீடியா பேட்சிலிருந்து {repurpose_res['article_count']} SEO HTML கட்டுரைகள் (கல்லணை, ராமானுஜன், நீலத் திமிங்கலம், மாமல்லபுரம், TNPSC, ஆதித்யா-L1, திருக்குறள், சி.வி.ராமன்) தானாக உருவாக்கப்பட்டுவிட்டன!",
                    "• ஒவ்வொரு கட்டுரையிலும் Google AdSense Top & In-Article விளம்பர இடங்கள் (ad-slot) அமைக்கப்பட்டுள்ளன.",
                    "• Blogger / WordPress / Cloudflare Pages-இல் இந்தக் கட்டுரைகளைப் பதிவிட்டு, 25-30 கட்டுரைகள் ஆனதும் Google AdSense-க்கு விண்ணப்பிக்கலாம்.",
                    f"• கணிப்பு: ₹{blog['conservative']:,.0f} -> ₹{blog['moderate']:,.0f} -> ₹{blog['growth']:,.0f} / மாதம்.",
                ], GREEN),
            ],
        ),
        (
            "வழி 3 & 4: Play Store App + Gemini AI B2B & Hackathon",
            [
                ("5. BOSS AI App — Google Play Store + AdMob + Pro", [
                    "• Play Console கணக்கு ($25 ஒருமுறை கட்டணம்) திறந்து, 12 சோதனையாளர்களுடன் 14 நாட்கள் Closed Testing முடிக்க வேண்டும்.",
                    "• இலவசப் பயனர்களுக்கு Google AdMob (Banner / Rewarded Video) மற்றும் Pro பயனர்களுக்கு ₹149/மாத Google Play Billing சந்தா இணைக்கலாம்.",
                    f"• கணிப்பு (AdMob + ₹149 Pro): ₹{play['conservative']:,.0f} -> ₹{play['moderate']:,.0f} -> ₹{play['growth']:,.0f} / மாதம்.",
                ], PURPLE),
                ("6. Gemini Enterprise B2B Automation & Hackathons", [
                    "• நீங்கள் இன்று சப்மிட் செய்த VaakFlow (Voice-Driven Workflow Automation) மற்றும் Tamil Media Automation ஸ்கிரிப்ட்கள் சிறு நிறுவனங்களுக்கு (MSMEs) மிகப் பெரிய மதிப்பு கொண்டவை.",
                    "• தமிழ்நாடு கடைகள்/சேவை நிறுவனங்களுக்கு Voice Billing + WhatsApp/Sheets ஆட்டோமேஷன் அமைத்துத் தருவதன் மூலம் மாதம் ₹10,000–₹25,000 Retainer பெறலாம்.",
                    "• கூடுதலாக Build with Google Gemini (₹8 லட்சம் பரிசு / $100 GCP Credits) மற்றும் Watch Face Challenge (₹1.05 லட்சம்) போன்ற வாய்ப்புகளும் உள்ளன.",
                    f"• கணிப்பு: ₹{gem['conservative']:,.0f} -> ₹{gem['moderate']:,.0f} -> ₹{gem['growth']:,.0f} / மாதம்.",
                ], AMBER),
            ],
        ),
        (
            "வருமானக் கணிப்பு அட்டவணை & Facebook Funnel",
            [
                ("7. Facebook Cross-Share & Traffic Funnel", [
                    "• ஏற்கனவே தினமும் 8 Facebook பதிவுகள் YouTube Shorts லிங்குடன் ஷெட்யூல் செய்யப்படுகின்றன.",
                    f"• Facebook Reels Views மூலம் கூடுதலாக ₹{fb['conservative']:,.0f} -> ₹{fb['moderate']:,.0f} -> ₹{fb['growth']:,.0f} / மாதம் + YouTube-க்கு இலவசப் பார்வையாளர்கள் கிடைப்பார்கள்.",
                ], BLUE),
                ("8. மொத்த மாத வருமானக் கணிப்பு (revenue_calculator.py வெளியீடு)", [
                    f"• தொடக்க நிலை (Conservative — 1-2 மாதங்கள்): சுமார் ₹{totals['conservative']:,.0f} / மாதம்.",
                    f"• நடுத்தர நிலை (Moderate — 3-6 மாதங்கள்): சுமார் ₹{totals['moderate']:,.0f} / மாதம்.",
                    f"• வளர்ச்சி நிலை (Growth — 6-12 மாதங்கள்): சுமார் ₹{totals['growth']:,.0f} / மாதம்.",
                    "• குறிப்பு: இவை உண்மையான இந்திய YouTube/AdSense/AdMob RPM மற்றும் B2B Retainer அடிப்படையிலான திட்ட மதிப்பீடுகள்; சீரான தினசரி வெளியீடே வருமானத்தை உறுதி செய்யும்.",
                ], GREEN),
                ("9. தேவைப்படும் ஆரம்ப முதலீடு & கணக்குகள்", [
                    "• YouTube & AdSense Blog (Cloudflare Pages / Blogger): ₹0 (விருப்ப Domain ~₹800/வருடம் மட்டும்).",
                    "• Google Play Console Developer Account: $25 (~₹2,100 ஒருமுறை கட்டணம்).",
                    "• Google Cloud / Gemini API: Build with Gemini shortlist-இல் கிடைக்கும் $100 GCP Credits பயன்படுத்தலாம்.",
                ], TEAL),
            ],
        ),
        (
            "30-நாள் செயல் திட்டம் & ப்ராஜெக்ட் கோப்புகள்",
            [
                ("10. வார வாரியான 30-நாள் செயல் திட்டம்", [
                    "• வாரம் 1: தினசரி 5 Shorts + 3 Posters தொடர்ந்து வெளியிடுங்கள்; வாரம் 2 Long TNPSC வீடியோக்கள் சேர்க்கவும்; Dec 3-6 VaakFlow Prototype தயாரிக்கவும்.",
                    "• வாரம் 2: article_repurposer.py தரும் தமிழ் SEO கட்டுரைகளை ஒரு Domain-இல் (About, Privacy, Contact உடன்) பதிவிடவும்; 25 கட்டுரைகள் தாண்டியதும் Google AdSense விண்ணப்பம் செய்யவும்.",
                    "• வாரம் 3: Play Console கணக்கு தொடங்கி boss-ai-ide / boss-ai-flutter ஆப்பை Signed App Bundle (.aab) + AdMob உடன் 12-tester Closed Testing-இல் வெளியிடவும்.",
                    "• வாரம் 4: LinkedIn / உள்ளூர் வணிகர்களுக்கு VaakFlow & Media Automation Demo காட்டி முதல் B2B Client பெறவும்.",
                ], BLUE),
                ("11. உருவாக்கப்பட்ட புதிய ப்ராஜெக்ட் & இயக்கும் கட்டளைகள்", [
                    "• ப்ராஜெக்ட் பாதை: /data/user/0/ai.antidev/files/home/projects/google-ai-money-earning",
                    "• HTML SEO கட்டுரைகள்: output/blog_pages/2026-12-02/ (இன்றைய 8 கட்டுரைகள் தயார்!)",
                    "• வருமானக் கணிப்பு JSON: output/revenue_projections.json",
                    "• இயக்கும் கட்டளை: python3 scripts/article_repurposer.py --date 2026-12-02 && python3 scripts/revenue_calculator.py",
                    "• உங்கள் Mobile Download கோப்பு: /sdcard/Download/Google_AI_Money_Earning_Report_Tamil.pdf",
                ], NAVY),
            ],
        ),
    ]

    pages_dir = os.path.join(BASE_DIR, "output", "report_pages")
    os.makedirs(pages_dir, exist_ok=True)
    total = len(pages_spec)
    jpgs = []
    for idx, (ptitle, secs) in enumerate(pages_spec, start=1):
        png_p = os.path.join(pages_dir, f"page_{idx:02d}.png")
        render_tamil_page(idx, total, ptitle, secs, png_p)
        jpg_p = os.path.join(pages_dir, f"page_{idx:02d}.jpg")
        Image.open(png_p).convert("RGB").save(jpg_p, format="JPEG", quality=90, optimize=True)
        jpgs.append(Image.open(jpg_p))

    out_pdf = os.path.join(BASE_DIR, "output", "Google_AI_Money_Earning_Report_Tamil.pdf")
    jpgs[0].save(out_pdf, format="PDF", resolution=150.0, save_all=True, append_images=jpgs[1:])
    dl_pdf = os.path.join(DOWNLOAD_DIR, "Google_AI_Money_Earning_Report_Tamil.pdf")
    shutil.copy2(out_pdf, dl_pdf)
    return dl_pdf


if __name__ == "__main__":
    dl = build_report()
    print("REPORT_PDF:", dl, os.path.getsize(dl), "bytes")
