#!/usr/bin/env python3
"""Build a ready-to-execute publishing plan for a given date.

Reads output/<date>/manifest.json + config/categories.json and writes
  output/<date>/publish_plan.json   (machine readable, per-slot actions)
  output/<date>/publish_plan.md     (Tamil runbook for the operator)

The plan does not touch any platform; publisher.py keeps tracking status.
"""

import argparse
import datetime
import json
import os
import sys

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CONFIG_PATH = os.path.join(BASE_DIR, "config", "categories.json")

DEFAULT_TAGS = ["Tamil", "TamilKnowledge", "TNPSC", "GK", "TamilShorts"]


def _slot_file(slot: str) -> str:
    prefix, num = slot.split("_", 1)
    idx = int(num)
    if prefix == "poster":
        return f"posters/poster_{idx:02d}.png"
    return f"videos/video_{idx:02d}.mp4"


def _video(manifest: dict, slot: str) -> dict:
    idx = int(slot.split("_", 1)[1]) - 1
    videos = manifest.get("videos", [])
    if 0 <= idx < len(videos):
        return videos[idx]
    return {}


def _poster(manifest: dict, slot: str) -> dict:
    idx = int(slot.split("_", 1)[1]) - 1
    posters = manifest.get("posters", [])
    if 0 <= idx < len(posters):
        return posters[idx]
    return {}


def _youtube_item(manifest: dict, item: dict) -> dict:
    v = _video(manifest, item["slot"])
    title = v.get("title_ta", "")
    tags = v.get("youtube_tags") or DEFAULT_TAGS
    description_lines = [
        v.get("hook_3s", ""),
        "",
        v.get("caption", ""),
        "",
        " ".join(f"#{t.replace(' ', '')}" for t in tags),
        "",
        "Tamil AI Knowledge Media",
    ]
    return {
        "platform": "youtube",
        "time": item["time"],
        "slot": item["slot"],
        "type": item["type"],
        "file": _slot_file(item["slot"]),
        "title": (title[:97] + "...") if len(title) > 100 else title,
        "description": "\n".join(description_lines).strip(),
        "tags": tags,
        "hashtags": v.get("hashtags", ""),
        "publish_at": f"{manifest['date']}T{item['time']}:00",
        "cross_share_to_facebook": True,
    }


def _facebook_item(manifest: dict, item: dict) -> dict:
    slot = item["slot"]
    if slot.startswith("poster"):
        p = _poster(manifest, slot)
        caption = "\n\n".join(
            x for x in [
                p.get("main_title", ""),
                p.get("introduction", ""),
                p.get("takeaway", ""),
                p.get("hashtags", ""),
                p.get("engagement_question", ""),
            ] if x
        )
        return {
            "platform": "facebook",
            "time": item["time"],
            "slot": slot,
            "type": item["type"],
            "file": _slot_file(slot),
            "caption": caption.strip(),
            "hashtags": p.get("hashtags", ""),
            "publish_at": f"{manifest['date']}T{item['time']}:00",
        }
    v = _video(manifest, slot)
    prefix = "YouTube Shorts-இல் காண்க:"
    return {
        "platform": "facebook",
        "time": item["time"],
        "slot": slot,
        "type": item["type"],
        "file": _slot_file(slot),
        "caption": f"{v.get('title_ta', '')}\n\n{prefix} {{youtube_url}}",
        "hashtags": v.get("hashtags", ""),
        "publish_at": f"{manifest['date']}T{item['time']}:00",
        "cross_share_from_youtube": True,
        "needs_youtube_url": True,
    }


def build(date_str: str) -> dict:
    out_dir = os.path.join(BASE_DIR, "output", date_str)
    with open(os.path.join(out_dir, "manifest.json"), "r", encoding="utf-8") as f:
        manifest = json.load(f)
    with open(CONFIG_PATH, "r", encoding="utf-8") as f:
        cfg = json.load(f)
    schedules = manifest.get("schedules") or cfg["schedules"]

    actions = [_facebook_item(manifest, i) for i in schedules["facebook"]]
    actions += [_youtube_item(manifest, i) for i in schedules["youtube"]]
    actions.sort(key=lambda a: (a["time"], a["platform"]))

    plan = {
        "date": date_str,
        "generated_at": datetime.datetime.now().astimezone().isoformat(timespec="seconds"),
        "total_actions": len(actions),
        "unique_times": sorted({a["time"] for a in actions}),
        "cross_post": cfg.get("cross_post", {}),
        "actions": actions,
    }
    with open(os.path.join(out_dir, "publish_plan.json"), "w", encoding="utf-8") as f:
        json.dump(plan, f, ensure_ascii=False, indent=2)
    return plan


def render_md(plan: dict) -> str:
    lines = [
        f"# {plan['date']} வெளியீட்டு திட்டம்",
        "",
        f"மொத்தம் {plan['total_actions']} பதிவுகள், {len(plan['unique_times'])} நேரங்கள்.",
        "",
        "| நேரம் | தளம் | ஸ்லாட் | ஃபைல் | தலைப்பு |",
        "|---|---|---|---|---|",
    ]
    for a in plan["actions"]:
        title = a.get("title") or a.get("caption", "").split("\n")[0][:60]
        lines.append(f"| {a['time']} | {a['platform']} | {a['slot']} | {a['file']} | {title} |")
    lines += ["", "## விவரங்கள்", ""]
    for a in plan["actions"]:
        lines.append(f"### {a['time']} · {a['platform']} · {a['slot']}")
        lines.append(f"- ஃபைல்: `{a['file']}`")
        if a.get("title"):
            lines.append(f"- தலைப்பு: {a['title']}")
        if a.get("description"):
            lines.append("- விளக்கம்:")
            lines.append("```")
            lines.append(a["description"])
            lines.append("```")
        if a.get("caption"):
            lines.append("- கேப்ஷன்:")
            lines.append("```")
            lines.append(a["caption"])
            lines.append("```")
        if a.get("needs_youtube_url"):
            lines.append("- YouTube லிங்க் இணைக்க வேண்டும் (cross-share).")
        lines.append("")
    return "\n".join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description="Build publish plan for a date")
    parser.add_argument("date", nargs="?", default=datetime.date.today().isoformat())
    args = parser.parse_args()
    plan = build(args.date)
    md_path = os.path.join(BASE_DIR, "output", args.date, "publish_plan.md")
    with open(md_path, "w", encoding="utf-8") as f:
        f.write(render_md(plan))
    print(f"Plan written: {md_path} ({plan['total_actions']} actions)")


if __name__ == "__main__":
    main()
