#!/usr/bin/env python3
"""Calculate realistic monthly INR revenue projections and milestone progress
across all 5 Google & AI Money Earning streams."""

import json
import os

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(BASE_DIR, "config", "channels_and_streams.json")


def compute_projections(config_path: str = CONFIG_PATH) -> dict:
    with open(config_path, "r", encoding="utf-8") as f:
        cfg = json.load(f)

    tiers = ("conservative", "moderate", "growth")
    totals = {t: 0.0 for t in tiers}
    breakdown: list[dict] = []

    for stream in cfg["streams"]:
        sid = stream["id"]
        row = {"id": sid, "name_en": stream["name_en"], "name_ta": stream["name_ta"]}
        for tier in tiers:
            u = stream["tiers_monthly_units"][tier]
            if sid == "youtube_shorts_ypp":
                amt = (
                    u["shorts_views_k"] * stream["avg_rpm_inr_shorts_per_1k"]
                    + u["long_views_k"] * stream["avg_rpm_inr_long_per_1k"]
                    + u["sponsorship_inr"]
                )
            elif sid == "google_adsense_blog":
                amt = u["pageviews_k"] * stream["avg_rpm_inr_per_1k_pageviews"] + u["affiliate_inr"]
            elif sid == "play_store_admob":
                amt = u["ad_impressions_k"] * stream["admob_ecpm_inr"] + u["pro_subscribers"] * stream["pro_plan_inr"]
            elif sid == "gemini_msme_automation":
                amt = u["clients"] * u["avg_retainer_inr"] + u["hackathon_ev_inr"]
            elif sid == "facebook_cross_post":
                amt = u["reel_views_k"] * stream["avg_rpm_inr_per_1k"]
            else:
                amt = 0.0
            row[tier] = round(amt, 2)
            totals[tier] += amt
        breakdown.append(row)

    result = {
        "owner": cfg["owner"],
        "currency": cfg["currency"],
        "streams": breakdown,
        "monthly_totals_inr": {t: round(v, 2) for t, v in totals.items()},
    }
    out_dir = os.path.join(BASE_DIR, "output")
    os.makedirs(out_dir, exist_ok=True)
    with open(os.path.join(out_dir, "revenue_projections.json"), "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
    return result


if __name__ == "__main__":
    res = compute_projections()
    print(json.dumps(res["monthly_totals_inr"], indent=2))
