#!/usr/bin/env python3
"""Generate 12-point Daily Performance Report (no invented analytics)."""

import datetime
import json
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def build_report(date_str: str) -> str:
    out_dir = os.path.join(BASE_DIR, "output", date_str)
    with open(os.path.join(out_dir, "manifest.json"), "r", encoding="utf-8") as f:
        manifest = json.load(f)
    with open(os.path.join(out_dir, "publish_status.json"), "r", encoding="utf-8") as f:
        pub = json.load(f)

    fb_ok = sum(1 for e in pub["events"] if e["platform"] == "facebook" and e["status"] == "published")
    yt_ok = sum(1 for e in pub["events"] if e["platform"] == "youtube" and e["status"] == "published")
    pending = sum(1 for e in pub["events"] if e["status"] in ("pending_upload", "queued_api", "dry_run"))
    failed = [e for e in pub["events"] if e["status"].startswith("failed")]

    report = {
        "date": date_str,
        "1_images_created": len(manifest["posters"]),
        "2_videos_created": len(manifest["videos"]),
        "3_facebook_posts_published": fb_ok,
        "4_youtube_shorts_published": yt_ok,
        "5_failed_uploads": len(failed),
        "pending_uploads": pending,
        "6_views": "unavailable (platform analytics not connected)",
        "7_reach": "unavailable (platform analytics not connected)",
        "8_likes": "unavailable (platform analytics not connected)",
        "9_comments": "unavailable (platform analytics not connected)",
        "10_shares": "unavailable (platform analytics not connected)",
        "11_subscribers_gained": "unavailable (platform analytics not connected)",
        "12_best_performing_content": "unavailable (platform analytics not connected)"
    }

    report_path = os.path.join(out_dir, "daily_report.json")
    with open(report_path, "w", encoding="utf-8") as f:
        json.dump(report, f, ensure_ascii=False, indent=2)
    print(f"Daily report saved: {report_path}")
    return report_path


if __name__ == "__main__":
    date_arg = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().isoformat()
    build_report(date_arg)
