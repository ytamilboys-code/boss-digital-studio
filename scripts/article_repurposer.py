#!/usr/bin/env python3
"""Repurpose daily Tamil AI Media Automation manifests into SEO-ready HTML articles
with Google AdSense placeholder slots and structured JSON metadata."""

import argparse
import html
import json
import os
import re
from urllib.parse import quote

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

    # Keep generated links relative so a copied/published output tree works anywhere.
    for article in generated:
        article["url"] = quote(os.path.basename(article["file"]))
    index_path = os.path.join(target_dir, "index.json")
    summary = {"date": date_str, "article_count": len(generated), "articles": generated}
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    links = "\n".join(
        f'<li><a href="{html.escape(a["url"], quote=True)}">{html.escape(a["title"])}</a> '
        f'<small>({html.escape(a["source"])})</small></li>' for a in generated
    )
    page = f'''<!doctype html><html lang="ta"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>{date_str} தமிழ் கட்டுரைகள்</title><style>body{{font:16px/1.7 system-ui,sans-serif;max-width:850px;margin:2rem auto;padding:0 1rem;color:#172033}}li{{margin:.8rem 0}}a{{color:#135ab5}}</style></head><body><h1>{date_str} — தமிழ் GK &amp; அறிவியல் கட்டுரைகள்</h1><p>{len(generated)} SEO HTML கட்டுரைகள். Blogger-க்கு வேண்டிய HTML ஏற்றுமதி ஒவ்வொரு கட்டுரை பக்கத்திலும் உள்ளது.</p><ol>{links}</ol><p><a href="../index.html">அனைத்து தேதிகளும்</a></p></body></html>'''
    with open(os.path.join(target_dir, "index.html"), "w", encoding="utf-8") as f:
        f.write(page)
    # Blogger-ready standalone post exports, retaining the rendered article body.
    blogger_dir = os.path.join(target_dir, "blogger")
    os.makedirs(blogger_dir, exist_ok=True)
    for article in generated:
        with open(article["file"], "r", encoding="utf-8") as src:
            content = src.read()
        body = re.search(r"<body>(.*?)</body>", content, flags=re.S | re.I)
        export = f'<!-- Blogger HTML export: {date_str} -->\n<div class="blogger-post">{body.group(1) if body else content}</div>\n'
        export_path = os.path.join(blogger_dir, os.path.basename(article["file"]).replace(".html", "_blogger.html"))
        with open(export_path, "w", encoding="utf-8") as out:
            out.write(export)
        article["blogger_export"] = os.path.relpath(export_path, target_dir).replace(os.sep, "/")
    with open(index_path, "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    root = os.path.dirname(target_dir)
    os.makedirs(root, exist_ok=True)
    dates = sorted([d for d in os.listdir(root) if re.fullmatch(r"\d{4}-\d{2}-\d{2}", d) and os.path.isdir(os.path.join(root, d))], reverse=True)
    date_links = "\n".join(f'<li><a href="{d}/">{d}</a></li>' for d in dates)
    with open(os.path.join(root, "index.html"), "w", encoding="utf-8") as f:
        f.write(f'<!doctype html><html lang="ta"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>BOSS Digital Studio — கட்டுரைகள்</title><body><h1>தமிழ் GK &amp; அறிவியல் கட்டுரைகள்</h1><ul>{date_links}</ul></body></html>')
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description="Repurpose daily Tamil media manifest to AdSense-ready SEO HTML articles")
    parser.add_argument("--date", default="2026-12-03")
    args = parser.parse_args()
    res = repurpose_date(args.date)
    print(f"Generated {res['article_count']} SEO HTML articles for {res['date']}")


if __name__ == "__main__":
    main()
