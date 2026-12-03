#!/usr/bin/env python3
"""Build 3 4:5 (1080x1350) Tamil Educational Infographic Posters (HTML + rendered PNG)."""

import datetime
import html
import json
import os
import shutil
import subprocess
import sys
import textwrap
from PIL import Image, ImageDraw

BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FONTS_DIR = "/system/fonts"


def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
    h = hex_color.lstrip("#")
    if len(h) != 6:
        return (15, 23, 42)
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def _hex_to_ass(hex_color: str, alpha: str = "00") -> str:
    r, g, b = _hex_to_rgb(hex_color)
    return f"&H{alpha}{b:02X}{g:02X}{r:02X}"


def _esc_ass(text: str) -> str:
    return (
        (text or "")
        .replace("\\", "\\\\")
        .replace("{", "(")
        .replace("}", ")")
        .replace("\n", "\\N")
    )


def _wrap_ta(text: str, width: int) -> str:
    lines = textwrap.wrap((text or "").strip(), width=width, break_long_words=False, break_on_hyphens=False)
    return "\\N".join(_esc_ass(line) for line in lines)


def render_poster_html(poster: dict, idx: int, date_str: str) -> str:
    p = poster["palette"]
    facts_html = "".join(f"<li>{html.escape(f)}</li>" for f in poster["important_facts"])
    timeline_rows = "".join(
        f"<tr><td class='yr'>{html.escape(t['year'])}</td><td>{html.escape(t['event'])}</td></tr>"
        for t in poster["timeline"]
    )
    return f"""<!DOCTYPE html>
<html lang="ta">
<head>
<meta charset="utf-8">
<title>{html.escape(poster['main_title'])}</title>
<style>
  * {{ box-sizing: border-box; margin: 0; padding: 0; }}
  body {{
    width: 1080px; height: 1350px;
    background: linear-gradient(145deg, {p['bg1']}, {p['bg2']});
    color: #f8fafc; font-family: 'Noto Sans Tamil', sans-serif;
    padding: 36px; display: flex; flex-direction: column; justify-content: space-between;
    border: 10px solid {p['accent']};
  }}
  .header {{
    background: rgba(0,0,0,0.35); border: 2px solid {p['accent']};
    border-radius: 18px; padding: 22px 28px; text-align: center;
  }}
  .badge {{
    display: inline-block; background: {p['badge']}; color: #fff;
    padding: 6px 18px; border-radius: 999px; font-size: 20px; font-weight: 700; margin-bottom: 10px;
  }}
  h1 {{ font-size: 38px; color: {p['accent']}; line-height: 1.3; }}
  .card {{
    background: rgba(15, 23, 42, 0.72); border-left: 6px solid {p['accent']};
    border-radius: 14px; padding: 16px 22px; margin-top: 14px;
  }}
  .card h2 {{ font-size: 23px; color: {p['accent']}; margin-bottom: 8px; }}
  .card p, .card li {{ font-size: 20px; line-height: 1.45; color: #e2e8f0; }}
  .card ul {{ padding-left: 24px; }}
  table {{ width: 100%; border-collapse: collapse; margin-top: 6px; }}
  td {{ padding: 7px 10px; border-bottom: 1px solid rgba(255,255,255,0.15); font-size: 19px; }}
  td.yr {{ color: {p['accent']}; font-weight: 700; width: 220px; }}
  .takeaway {{
    background: {p['accent']}; color: #0f172a; border-radius: 14px;
    padding: 16px 22px; font-size: 22px; font-weight: 800; text-align: center; margin-top: 14px;
  }}
  .footer {{ text-align: center; font-size: 18px; color: #cbd5e1; margin-top: 10px; }}
</style>
</head>
<body>
  <div class="header">
    <div class="badge">தமிழ் அறிவியல் &amp; வரலாற்றுத் தகவல் #{idx}</div>
    <h1>{html.escape(poster['main_title'])}</h1>
  </div>
  <div class="card"><h2>அறிமுகம்</h2><p>{html.escape(poster['introduction'])}</p></div>
  <div class="card"><h2>முக்கியத் தகவல்கள்</h2><ul>{facts_html}</ul></div>
  <div class="card"><h2>வரலாற்றுப் பின்னணி</h2><p>{html.escape(poster['historical_background'])}</p></div>
  <div class="card"><h2>முக்கிய நாட்கள் &amp; காலவரிசை</h2><table>{timeline_rows}</table></div>
  <div class="card"><h2>சிறப்பம்சம்</h2><p>{html.escape(poster['highlights'])}</p></div>
  <div class="takeaway">முக்கியக் கருத்து: {html.escape(poster['takeaway'])}</div>
  <div class="footer">Tamil AI Knowledge Media Automation • {date_str}</div>
</body>
</html>"""


def render_poster_png(poster: dict, idx: int, date_str: str, png_path: str) -> None:
    """Render a 1080x1350 (4:5) Tamil infographic PNG using PIL graphics + ffmpeg/libass text."""
    p = poster["palette"]
    c1 = _hex_to_rgb(p["bg1"])
    c2 = _hex_to_rgb(p["bg2"])
    accent = _hex_to_rgb(p["accent"])
    badge_rgb = _hex_to_rgb(p["badge"])

    w, h = 1080, 1350
    bg = Image.new("RGB", (w, h))
    px = bg.load()
    for y in range(h):
        t = y / (h - 1)
        r = int(c1[0] * (1 - t) + c2[0] * t)
        g = int(c1[1] * (1 - t) + c2[1] * t)
        b = int(c1[2] * (1 - t) + c2[2] * t)
        for x in range(w):
            px[x, y] = (r, g, b)

    overlay = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    # Outer accent border & subtle corner dots
    draw.rounded_rectangle([24, 24, w - 24, h - 24], radius=26, outline=accent + (240,), width=7)
    draw.rounded_rectangle([38, 38, w - 38, h - 38], radius=20, outline=accent + (90,), width=2)

    # Header card
    draw.rounded_rectangle([58, 54, w - 58, 224], radius=20, fill=(8, 12, 28, 195), outline=accent + (220,), width=3)
    # Badge pill
    draw.rounded_rectangle([300, 68, 780, 106], radius=19, fill=badge_rgb + (245,))

    # Section cards: (y1, y2)
    cards = [
        (242, 392),   # Introduction
        (408, 636),   # Important facts
        (652, 798),   # Historical background
        (814, 1068),  # Timeline
        (1082, 1192), # Highlights
    ]
    for y1, y2 in cards:
        draw.rounded_rectangle([58, y1, w - 58, y2], radius=16, fill=(15, 23, 42, 200), outline=(255, 255, 255, 35), width=2)
        draw.rounded_rectangle([58, y1 + 8, 67, y2 - 8], radius=4, fill=accent + (245,))

    # Timeline horizontal divider lines
    tl_items = poster.get("timeline", [])[:4]
    for row_i in range(len(tl_items) - 1):
        ly = 908 + row_i * 50
        draw.line([(92, ly), (w - 84, ly)], fill=(255, 255, 255, 45), width=1)

    # Takeaway banner
    draw.rounded_rectangle([58, 1202, w - 58, 1284], radius=16, fill=accent + (245,))

    composed = Image.alpha_composite(bg.convert("RGBA"), overlay).convert("RGB")

    tmp_bg = png_path + ".bg.png"
    tmp_ass = png_path + ".ass"
    composed.save(tmp_bg, "PNG")

    ass_accent = _hex_to_ass(p["accent"])
    ass_white = "&H00F8FAFC"
    ass_soft = "&H00E2E8F0"
    ass_dark = "&H001E1B0F"
    ass_muted = "&H00CBD5E1"

    lines = [
        "[Script Info]",
        "ScriptType: v4.00+",
        f"PlayResX: {w}",
        f"PlayResY: {h}",
        "WrapStyle: 0",
        "",
        "[V4+ Styles]",
        "Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding",
        f"Style: Badge,Noto Sans Tamil,22,{ass_white},&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,8,40,40,10,1",
        f"Style: Title,Noto Sans Tamil,34,{ass_accent},&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,8,85,85,10,1",
        f"Style: SecHead,Noto Sans Tamil,24,{ass_accent},&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,7,85,85,10,1",
        f"Style: Body,Noto Sans Tamil,21,{ass_soft},&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,85,85,10,1",
        f"Style: Yr,Noto Sans Tamil,20,{ass_accent},&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,7,85,85,10,1",
        f"Style: Takeaway,Noto Sans Tamil,23,{ass_dark},&H000000FF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,8,80,80,10,1",
        f"Style: Footer,Noto Sans Tamil,18,{ass_muted},&H000000FF,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,40,40,10,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        f"Dialogue: 0,0:00:00.00,0:00:05.00,Badge,,0,0,0,,{{\\pos(540,74)}}தமிழ் அறிவியல் & வரலாற்றுத் தகவல் #{idx}",
        f"Dialogue: 0,0:00:00.00,0:00:05.00,Title,,0,0,0,,{{\\pos(540,122)}}{_wrap_ta(poster['main_title'], 40)}",
        f"Dialogue: 0,0:00:00.00,0:00:05.00,SecHead,,0,0,0,,{{\\pos(92,254)}}அறிமுகம்",
        f"Dialogue: 0,0:00:00.00,0:00:05.00,Body,,0,0,0,,{{\\pos(92,292)}}{_wrap_ta(poster['introduction'], 64)}",
        f"Dialogue: 0,0:00:00.00,0:00:05.00,SecHead,,0,0,0,,{{\\pos(92,420)}}முக்கியத் தகவல்கள்",
    ]

    for fi, fact in enumerate(poster.get("important_facts", [])[:4]):
        fy = 460 + fi * 40
        lines.append(
            f"Dialogue: 0,0:00:00.00,0:00:05.00,Body,,0,0,0,,{{\\pos(96,{fy})}}• {_wrap_ta(fact, 62)}"
        )

    lines.extend([
        f"Dialogue: 0,0:00:00.00,0:00:05.00,SecHead,,0,0,0,,{{\\pos(92,664)}}வரலாற்றுப் பின்னணி",
        f"Dialogue: 0,0:00:00.00,0:00:05.00,Body,,0,0,0,,{{\\pos(92,702)}}{_wrap_ta(poster['historical_background'], 64)}",
        f"Dialogue: 0,0:00:00.00,0:00:05.00,SecHead,,0,0,0,,{{\\pos(92,828)}}முக்கிய நாட்கள் & காலவரிசை",
    ])

    for ti, titem in enumerate(tl_items):
        ty = 864 + ti * 50
        lines.append(
            f"Dialogue: 0,0:00:00.00,0:00:05.00,Yr,,0,0,0,,{{\\pos(92,{ty})}}{_esc_ass(titem['year'])}"
        )
        lines.append(
            f"Dialogue: 0,0:00:00.00,0:00:05.00,Body,,0,0,0,,{{\\pos(325,{ty})}}{_wrap_ta(titem['event'], 56)}"
        )

    lines.extend([
        f"Dialogue: 0,0:00:00.00,0:00:05.00,SecHead,,0,0,0,,{{\\pos(92,1090)}}சிறப்பம்சம்",
        f"Dialogue: 0,0:00:00.00,0:00:05.00,Body,,0,0,0,,{{\\pos(92,1124)}}{_wrap_ta(poster['highlights'], 64)}",
        f"Dialogue: 0,0:00:00.00,0:00:05.00,Takeaway,,0,0,0,,{{\\pos(540,1216)}}{_wrap_ta('முக்கியக் கருத்து: ' + poster['takeaway'], 58)}",
        f"Dialogue: 0,0:00:00.00,0:00:05.00,Footer,,0,0,0,,{{\\pos(540,1292)}}Tamil AI Knowledge Media Automation • {date_str}",
    ])

    with open(tmp_ass, "w", encoding="utf-8") as f:
        f.write("\n".join(lines) + "\n")

    ffmpeg_bin = shutil.which("ffmpeg")
    if not ffmpeg_bin:
        raise RuntimeError("ffmpeg is required to render poster PNGs with Tamil shaping.")

    ass_esc = tmp_ass.replace(":", "\\:")
    subprocess.run(
        [
            ffmpeg_bin, "-y", "-i", tmp_bg,
            "-vf", f"ass='{ass_esc}':fontsdir={FONTS_DIR}",
            "-frames:v", "1", png_path,
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )

    for p_tmp in (tmp_bg, tmp_ass):
        if os.path.exists(p_tmp):
            os.remove(p_tmp)


def build_posters(date_str: str, skip_existing: bool = False) -> None:
    manifest_path = os.path.join(BASE_DIR, "output", date_str, "manifest.json")
    with open(manifest_path, "r", encoding="utf-8") as f:
        manifest = json.load(f)

    posters_dir = os.path.join(BASE_DIR, "output", date_str, "posters")
    os.makedirs(posters_dir, exist_ok=True)
    for idx, poster in enumerate(manifest["posters"], start=1):
        html_path = os.path.join(posters_dir, f"poster_{idx:02d}.html")
        png_path = os.path.join(posters_dir, f"poster_{idx:02d}.png")
        if not (skip_existing and os.path.exists(html_path)):
            with open(html_path, "w", encoding="utf-8") as f:
                f.write(render_poster_html(poster, idx, date_str))
        if not (skip_existing and os.path.exists(png_path) and os.path.getsize(png_path) > 0):
            render_poster_png(poster, idx, date_str, png_path)
            print(f"Rendered poster PNG: {png_path}")
        poster["html_path"] = html_path
        poster["png_path"] = png_path
        poster["aspect_ratio"] = "4:5"
        poster["resolution"] = "1080x1350"
        print(f"Built infographic poster {idx}: {html_path} -> {png_path}")

    with open(manifest_path, "w", encoding="utf-8") as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2)


if __name__ == "__main__":
    date_arg = sys.argv[1] if len(sys.argv) > 1 and not sys.argv[1].startswith("--") else datetime.date.today().isoformat()
    skip_flag = "--skip-existing" in sys.argv
    build_posters(date_arg, skip_existing=skip_flag)
