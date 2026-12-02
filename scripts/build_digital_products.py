#!/usr/bin/env python3
"""Compile curated daily Tamil AI Media manifests (2026-12-01..2026-12-08) into a
sellable TNPSC & Tamil GK Mega E-Book PDF (Vol 1 — 64 Topics) + catalog JSON."""

import glob
import json
import os
import shutil
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if BASE_DIR not in sys.path:
    sys.path.insert(0, BASE_DIR)

from scripts.tamil_pdf_renderer import (
    AMBER,
    BLUE,
    GREEN,
    NAVY,
    PURPLE,
    RED,
    TEAL,
    images_to_pdf,
    render_tamil_page,
)

MEDIA_OUTPUT_DIR = "/data/user/0/ai.antidev/files/home/projects/tamil-ai-media-automation/output"
DOWNLOAD_DIR = "/sdcard/Download"


def collect_topics(media_output_dir: str = MEDIA_OUTPUT_DIR) -> list[dict]:
    manifests = sorted(glob.glob(os.path.join(media_output_dir, "*", "manifest.json")))
    days: list[dict] = []
    for mp in manifests:
        date_str = os.path.basename(os.path.dirname(mp))
        with open(mp, "r", encoding="utf-8") as f:
            m = json.load(f)
        days.append(
            {
                "date": date_str,
                "posters": m.get("posters", []),
                "videos": m.get("videos", []),
            }
        )
    return days


def build_ebook_pdf(
    media_output_dir: str = MEDIA_OUTPUT_DIR,
    out_dir: str | None = None,
    copy_to_downloads: bool = True,
) -> dict:
    days = collect_topics(media_output_dir)
    if not days:
        raise RuntimeError(f"No daily manifests found in {media_output_dir}")

    target_dir = out_dir or os.path.join(BASE_DIR, "output", "products")
    pages_dir = os.path.join(target_dir, "ebook_pages")
    os.makedirs(pages_dir, exist_ok=True)

    poster_count = sum(len(d["posters"]) for d in days)
    video_count = sum(len(d["videos"]) for d in days)
    total_topics = poster_count + video_count

    colors = [BLUE, TEAL, GREEN, AMBER, PURPLE, RED]

    # Build pages: Page 1 Cover + Overview, then 1 page per day (deep-dive posters + video GK cards)
    pages_spec: list[tuple[str, str, list]] = []

    toc_items = [
        f"• {d['date']}: {len(d['posters'])} சிறப்பு வரலாறு/அறிவியல் கட்டுரைகள் + {len(d['videos'])} TNPSC/GK குறிப்புகள்"
        for d in days
    ]
    pages_spec.append(
        (
            "TNPSC & தமிழ் பொது அறிவு மெகா தொகுப்பு (Vol 1)",
            f"மொத்தம் {total_topics} தேர்ந்தெடுக்கப்பட்ட தலைப்புகள் • BOSS Digital Studio",
            [
                (
                    "இந்த E-Book தொகுப்பில் உள்ளவை",
                    [
                        f"• {days[0]['date']} முதல் {days[-1]['date']} வரையிலான {len(days)} நாட்களின் {total_topics} முக்கியப் பொது அறிவுத் தலைப்புகள்.",
                        "• தமிழ் மன்னர்கள், இந்திய சுதந்திரப் போராட்டம், ISRO விண்வெளி, உலக அதிசயங்கள், அறிவியல் கண்டுபிடிப்புகள் & TNPSC தேர்வுக் குறிப்புகள்.",
                        "• மாணவர்கள், TNPSC Group I/II/IV தேர்வர்கள் மற்றும் பொது அறிவு ஆர்வலர்களுக்காகத் தெளிவான தமிழில் தொகுக்கப்பட்டது.",
                    ],
                    BLUE,
                ),
                ("பொருளடக்கம் (நாள் வாரியான தொகுப்பு)", toc_items, TEAL),
            ],
        )
    )

    for idx_d, day in enumerate(days):
        poster_secs = []
        for idx_p, p in enumerate(day["posters"]):
            col = colors[(idx_d + idx_p) % len(colors)]
            facts = list(p.get("important_facts", []))[:3]
            bullets = [p.get("introduction", "")] + [f"• {x}" for x in facts]
            if p.get("takeaway"):
                bullets.append(f"முக்கியக் குறிப்பு: {p['takeaway']}")
            poster_secs.append((p.get("main_title", f"தலைப்பு {idx_p+1}"), [b for b in bullets if b], col))

        pages_spec.append(
            (
                f"தொகுதி {idx_d + 1}A: {day['date']} சிறப்புக் கட்டுரைகள்",
                f"{len(day['posters'])} முழு வரலாறு & அறிவியல் ஆய்வுக் குறிப்புகள்",
                poster_secs,
            )
        )

        v_secs = []
        for idx_v, v in enumerate(day["videos"], 1):
            t_ta = v.get("title_ta", f"குறிப்பு {idx_v}")
            hook = v.get("hook_3s", "")
            cap = v.get("caption", "")
            v_bullets = [b for b in [hook, cap] if b] or [v.get("title_en", t_ta)]
            v_secs.append((f"{idx_v}. {t_ta}", v_bullets, colors[(idx_d + idx_v) % len(colors)]))

        pages_spec.append(
            (
                f"தொகுதி {idx_d + 1}B: {day['date']} TNPSC & GK குறிப்புகள்",
                f"{len(day['videos'])} விரைவுத் தேர்வுச் சுருக்கங்கள்",
                v_secs,
            )
        )

    total_pages = len(pages_spec)
    pngs: list[str] = []
    for p_idx, (ptitle, psub, psecs) in enumerate(pages_spec, 1):
        out_png = os.path.join(pages_dir, f"ebook_p{p_idx:02d}.png")
        render_tamil_page(
            p_idx,
            total_pages,
            ptitle,
            psub,
            "BOSS Digital Studio • Vinoth Kumar • TNPSC & Tamil GK Mega Bundle Vol 1",
            psecs,
            out_png,
        )
        pngs.append(out_png)

    pdf_path = os.path.join(target_dir, "TNPSC_Tamil_GK_Mega_Bundle_Vol1.pdf")
    images_to_pdf(pngs, pdf_path, quality=88)

    if copy_to_downloads:
        shutil.copy2(pdf_path, os.path.join(DOWNLOAD_DIR, "TNPSC_Tamil_GK_Mega_Bundle_Vol1.pdf"))

    summary = {
        "pdf_path": pdf_path,
        "pdf_bytes": os.path.getsize(pdf_path),
        "days_count": len(days),
        "posters_count": poster_count,
        "videos_count": video_count,
        "total_topics": total_topics,
        "page_count": total_pages,
    }
    with open(os.path.join(target_dir, "catalog_summary.json"), "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    return summary


if __name__ == "__main__":
    res = build_ebook_pdf()
    print(json.dumps(res, ensure_ascii=False, indent=2))
