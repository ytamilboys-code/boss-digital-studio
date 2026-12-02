#!/usr/bin/env python3
"""Generate ready-to-paste YouTube Pinned Comments and Facebook Cross-Share Store CTAs
driving daily traffic to the Razorpay/UPI Storefront."""

import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(BASE_DIR, "config", "store_config.json")
MEDIA_OUTPUT_DIR = "/data/user/0/ai.antidev/files/home/projects/tamil-ai-media-automation/output"


def generate_ctas(store_url: str | None = None, out_dir: str | None = None) -> dict:
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    url = store_url or cfg.get("store_base_url", "https://CONFIGURE_YOUR_DOMAIN.pages.dev")
    wa = cfg["settlement"]["whatsapp_number"]

    yt_pinned = (
        f"📘 TNPSC & தமிழ் பொது அறிவு 64 தலைப்புகள் Mega PDF E-Book (₹199 மட்டும்):\n"
        f"👉 உடனே பெற: {url}/#store\n\n"
        f"🤖 உங்கள் கடை/நிறுவனத்திற்கு Automated Reels & AI Voice Agent வேண்டுமா?\n"
        f"👉 WhatsApp: https://wa.me/{wa}"
    )

    fb_cta = (
        f"\n\n📘 64 தமிழ் GK & TNPSC தலைப்புகள் முழு PDF தொகுப்பு (₹199):\n"
        f"👉 Instant Download: {url}/#store"
    )

    payload = {
        "store_url": url,
        "youtube_pinned_comment_ta": yt_pinned,
        "facebook_store_cta_ta": fb_cta,
        "b2b_pitch_ta": (
            f"வணக்கம்! உங்கள் நிறுவனத்திற்காக தினசரி தமிழ்/ஆங்கில Reels + Posters அல்லது "
            f"AI Voice/WhatsApp Agent அமைக்க வேண்டுமா? விவரம் & புக்கிங்: {url}/#agency"
        ),
    }

    target_dir = out_dir or os.path.join(BASE_DIR, "output")
    os.makedirs(target_dir, exist_ok=True)
    with open(os.path.join(target_dir, "funnel_ctas.json"), "w", encoding="utf-8") as f:
        json.dump(payload, f, ensure_ascii=False, indent=2)
    return payload


if __name__ == "__main__":
    print(json.dumps(generate_ctas(), ensure_ascii=False, indent=2))
