#!/usr/bin/env python3
"""Repurpose daily Tamil AI Media Automation manifests into SEO-ready HTML articles
with Google AdSense placeholder slots and structured JSON metadata."""

import argparse
import html
import json
import os
import re

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MEDIA_DIR = "/data/user/0/ai.antidev/files/home/projects/tamil-ai-media-automation"


def _slugify(text: str, fallback: str) -> str:
    ascii_only = re.sub(r"[^a-zA-Z0-9]+", "-", text or "").strip("-").lower()
    return ascii_only or fallback


def _render_article_html(title: str, subtitle: str, body_items: list[str], tags: str, date_str: str) -> str:
    bullets_html = "\n".join(f"      <li>{html.escape(item)}</li>" for item in body_items if item)
    return f"""<!DOCTYPE html>
<html lang="ta">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <meta name="description" content="{html.escape(subtitle[:155])}" />
  <title>{html.escape(title)} | Tamil Knowledge Portal</title>
  <style>
    body {{ font-family: 'Noto Sans Tamil', sans-serif; max-width: 780px; margin: 24px auto; padding: 0 16px; color: #1e293b; line-height: 1.75; }}
    header {{ border-bottom: 2px solid #1a73e8; padding-bottom: 12px; margin-bottom: 20px; }}
    h1 {{ font-size: 1.7rem; color: #0f1f3d; margin: 0 0 8px 0; }}
    .meta {{ font-size: 0.9rem; color: #64748b; }}
    .ad-slot {{ background: #f1f5f9; border: 1px dashed #94a3b8; border-radius: 8px; padding: 14px; text-align: center; color: #475569; margin: 20px 0; font-size: 0.85rem; }}
    .card {{ background: #f8fafc; border-left: 4px solid #1a73e8; padding: 14px 18px; border-radius: 6px; margin: 16px 0; }}
    .tags {{ margin-top: 22px; color: #1d4ed8; font-weight: 600; }}
  </style>
</head>
<body>
  <header>
    <h1>{html.escape(title)}</h1>
    <div class="meta">வெளியீட்டுத் தேதி: {html.escape(date_str)} &bull; Tamil GK &amp; TNPSC Notes</div>
  </header>

  <div class="ad-slot" data-ad-slot="top-leaderboard">
    [Google AdSense Responsive Top Unit Placeholder]
  </div>

  <div class="card">
    <p>{html.escape(subtitle)}</p>
  </div>

  <h2>முக்கியத் தகவல்கள் &amp; தேர்வுக் குறிப்புகள்</h2>
  <ul>
{bullets_html}
  </ul>

  <div class="ad-slot" data-ad-slot="in-article">
    [Google AdSense In-Article Unit Placeholder]
  </div>

  <p class="tags">{html.escape(tags)}</p>
</body>
</html>
"""


def repurpose_date(date_str: str, media_root: str = MEDIA_DIR, out_root: str | None = None) -> dict:
    manifest_path = os.path.join(media_root, "output", date_str, "manifest.json")
    if not os.path.isfile(manifest_path):
        raise FileNotFoundError(f"Manifest not found: {manifest_path}")

    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    target_dir = os.path.join(out_root or os.path.join(BASE_DIR, "output", "blog_pages"), date_str)
    os.makedirs(target_dir, exist_ok=True)

    generated: list[dict] = []

    for idx, poster in enumerate(manifest.get("posters", []), start=1):
        title = poster.get("main_title", f"Tamil Knowledge Poster {idx}")
        intro = poster.get("introduction", "")
        facts = list(poster.get("important_facts", []))
        if poster.get("historical_background"):
            facts.append(poster["historical_background"])
        if poster.get("highlights"):
            facts.append(poster["highlights"])
        if poster.get("takeaway"):
            facts.append(f"முக்கியக் கருத்து: {poster['takeaway']}")
        slug = _slugify(poster.get("topic_id", ""), f"poster-{idx:02d}")
        fname = f"{idx:02d}_{slug}.html"
        fpath = os.path.join(target_dir, fname)
        with open(fpath, "w", encoding="utf-8") as out:
            out.write(_render_article_html(title, intro, facts, "#TamilGK #TNPSC #History", date_str))
        generated.append({"source": f"poster_{idx:02d}", "title": title, "file": fpath})

    for idx, video in enumerate(manifest.get("videos", []), start=1):
        title = video.get("title_ta", f"Tamil Knowledge Video {idx}")
        title_en = video.get("title_en", "")
        narration = video.get("narration_ta") or video.get("voiceover_ta") or video.get("summary_ta") or ""
        scenes = [s.get("voiceover", "") for s in video.get("scenes", []) if isinstance(s, dict) and s.get("voiceover")]
        bullets = scenes or ([narration] if narration else [title_en or title])
        slug = _slugify(title_en, f"video-{idx:02d}")
        fname = f"v{idx:02d}_{slug}.html"
        fpath = os.path.join(target_dir, fname)
        with open(fpath, "w", encoding="utf-8") as out:
            out.write(_render_article_html(title, title_en or title, bullets, video.get("hashtags", "#TamilFacts #Shorts"), date_str))
        generated.append({"source": f"video_{idx:02d}", "title": title, "file": fpath})

    index_path = os.path.join(target_dir, "index.json")
    summary = {"date": date_str, "article_count": len(generated), "articles": generated}
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Repurpose daily Tamil media manifest to AdSense-ready SEO HTML articles")
    parser.add_argument("--date", default="2026-12-02")
    args = parser.parse_args()
    res = repurpose_date(args.date)
    print(f"Generated {res['article_count']} SEO HTML articles for {res['date']}")


if __name__ == "__main__":
    main()
