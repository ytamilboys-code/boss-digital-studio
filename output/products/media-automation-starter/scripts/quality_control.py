#!/usr/bin/env python3
"""Automated Quality Control (QC) before social media publishing."""

import datetime
import json
import os
import re
import shutil
import subprocess
import sys
from PIL import Image

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
TAMIL_RE = re.compile(r"[\u0B80-\u0BFF]")

EXPECTED_POSTERS = 3
EXPECTED_VIDEOS = 5

try:
    from content_engine import infer_topic_group
except ImportError:
    def infer_topic_group(item: dict) -> str:
        return (item.get("topic_group") or item.get("main_title") or item.get("title_ta") or "").strip().lower()


def _probe_video_resolution(mp4_path: str) -> str | None:
    ffprobe_bin = shutil.which("ffprobe")
    if not ffprobe_bin:
        return None
    try:
        out = subprocess.check_output(
            [
                ffprobe_bin, "-v", "error", "-select_streams", "v:0",
                "-show_entries", "stream=width,height",
                "-of", "csv=s=x:p=0", mp4_path,
            ],
            stderr=subprocess.DEVNULL,
        ).decode().strip()
        return out
    except Exception:
        return None


def _load_prev_day_topics(date_str: str) -> tuple[str | None, set[str]]:
    if not os.path.isdir(OUTPUT_DIR):
        return None, set()
    earlier = sorted(
        d for d in os.listdir(OUTPUT_DIR)
        if re.match(r"^\d{4}-\d{2}-\d{2}$", d) and d < date_str
    )
    if not earlier:
        return None, set()
    prev_date = earlier[-1]
    prev_manifest = os.path.join(OUTPUT_DIR, prev_date, "manifest.json")
    if not os.path.isfile(prev_manifest):
        return prev_date, set()
    with open(prev_manifest, "r", encoding="utf-8") as f:
        m = json.load(f)
    groups = {infer_topic_group(item) for item in (m.get("posters", []) + m.get("videos", [])) if infer_topic_group(item)}
    return prev_date, groups


def run_qc(date_str: str) -> bool:
    manifest_path = os.path.join(OUTPUT_DIR, date_str, "manifest.json")
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    issues = []
    posters = manifest.get("posters", [])
    videos = manifest.get("videos", [])

    if len(posters) != EXPECTED_POSTERS:
        issues.append(f"Expected exactly {EXPECTED_POSTERS} posters, got {len(posters)}.")
    if len(videos) != EXPECTED_VIDEOS:
        issues.append(f"Expected exactly {EXPECTED_VIDEOS} videos, got {len(videos)}.")

    # Validate schedules
    schedules = manifest.get("schedules", {})
    fb_sched = schedules.get("facebook", [])
    yt_sched = schedules.get("youtube", [])
    fb_posters = [s for s in fb_sched if s.get("type") == "infographic"]
    fb_videos = [s for s in fb_sched if s.get("type") == "reel"]
    yt_shorts = [s for s in yt_sched if s.get("type") == "short"]
    if len(fb_posters) != EXPECTED_POSTERS or len(fb_videos) != EXPECTED_VIDEOS:
        issues.append(
            f"Facebook schedule must have {EXPECTED_POSTERS} posters and {EXPECTED_VIDEOS} reels "
            f"(got {len(fb_posters)} posters, {len(fb_videos)} reels)."
        )
    if len(yt_shorts) != EXPECTED_VIDEOS:
        issues.append(f"YouTube schedule must have {EXPECTED_VIDEOS} shorts (got {len(yt_shorts)}).")

    seen_poster_titles = set()
    for i, p in enumerate(posters, start=1):
        if not TAMIL_RE.search(p.get("main_title", "")):
            issues.append(f"Poster {i}: Missing Tamil headline.")
        if p.get("aspect_ratio") != "4:5":
            issues.append(f"Poster {i}: Invalid aspect ratio {p.get('aspect_ratio')}.")
        if len(p.get("timeline", [])) < 2:
            issues.append(f"Poster {i}: Timeline must have >= 2 entries.")
        if p.get("main_title") in seen_poster_titles:
            issues.append(f"Poster {i}: Duplicate poster title.")
        seen_poster_titles.add(p.get("main_title", ""))

        html_path = p.get("html_path", "")
        if not html_path or not os.path.isfile(html_path):
            issues.append(f"Poster {i}: Missing HTML file ({html_path}).")

        png_path = p.get("png_path") or os.path.join(OUTPUT_DIR, date_str, "posters", f"poster_{i:02d}.png")
        if not os.path.isfile(png_path) or os.path.getsize(png_path) == 0:
            issues.append(f"Poster {i}: Missing or empty PNG file ({png_path}).")
        else:
            try:
                with Image.open(png_path) as im:
                    if im.size != (1080, 1350):
                        issues.append(f"Poster {i}: PNG dimensions {im.size} != (1080, 1350).")
            except Exception as exc:
                issues.append(f"Poster {i}: Invalid PNG ({exc}).")

    seen_video_titles = set()
    for i, v in enumerate(videos, start=1):
        if not TAMIL_RE.search(v.get("title_ta", "")):
            issues.append(f"Video {i}: Missing Tamil title.")
        if not (30 <= v.get("duration_sec", 0) <= 60):
            issues.append(f"Video {i}: Duration {v.get('duration_sec')}s outside 30-60s.")
        if v.get("aspect_ratio") != "9:16":
            issues.append(f"Video {i}: Invalid aspect ratio {v.get('aspect_ratio')}.")
        if v.get("title_ta") in seen_video_titles:
            issues.append(f"Video {i}: Duplicate video title.")
        seen_video_titles.add(v.get("title_ta", ""))

        if not os.path.isfile(v.get("srt_path", "")):
            issues.append(f"Video {i}: Missing Tamil SRT subtitles.")
        if not os.path.isfile(v.get("voiceover_path", "")):
            issues.append(f"Video {i}: Missing voiceover script.")

        mp4_path = v.get("mp4_path", "")
        if v.get("mp4_status") != "rendered" or not os.path.isfile(mp4_path) or os.path.getsize(mp4_path) == 0:
            issues.append(f"Video {i}: MP4 not rendered or missing ({mp4_path}).")
        else:
            res = _probe_video_resolution(mp4_path)
            if res and res != "1080x1920":
                issues.append(f"Video {i}: MP4 resolution {res} != 1080x1920.")

    # Consecutive-day topic deduplication check
    prev_date, prev_groups = _load_prev_day_topics(date_str)
    if prev_groups:
        for i, p in enumerate(posters, start=1):
            grp = infer_topic_group(p)
            if grp in prev_groups:
                issues.append(f"Poster {i}: Topic '{grp}' repeats previous day ({prev_date}).")
        for i, v in enumerate(videos, start=1):
            grp = infer_topic_group(v)
            if grp in prev_groups:
                issues.append(f"Video {i}: Topic '{grp}' repeats previous day ({prev_date}).")

    qc_result = {
        "date": date_str,
        "posters_checked": len(posters),
        "videos_checked": len(videos),
        "previous_date_checked": prev_date,
        "passed": len(issues) == 0,
        "issues": issues,
    }
    qc_path = os.path.join(OUTPUT_DIR, date_str, "qc_report.json")
    with open(qc_path, "w", encoding="utf-8") as f:
        json.dump(qc_result, f, ensure_ascii=False, indent=2)

    print(f"QC {'PASSED' if qc_result['passed'] else 'FAILED'}: {qc_path}")
    if issues:
        for iss in issues:
            print(f"  - {iss}", file=sys.stderr)
    return qc_result["passed"]


if __name__ == "__main__":
    date_arg = sys.argv[1] if len(sys.argv) > 1 else datetime.date.today().isoformat()
    ok = run_qc(date_arg)
    sys.exit(0 if ok else 1)
