#!/usr/bin/env python3
"""Shared HarfBuzz-shaped Tamil PDF renderer using Pillow backgrounds + ffmpeg libass."""

import os
import subprocess
import textwrap
from PIL import Image, ImageDraw

FONTS_DIR = "/system/fonts"

NAVY = (15, 31, 61)
BLUE = (26, 115, 232)
TEAL = (0, 137, 123)
GREEN = (24, 128, 56)
AMBER = (217, 119, 6)
PURPLE = (123, 31, 162)
RED = (185, 28, 28)
CARD_BORDER = (210, 222, 238)
WHITE = (255, 255, 255)


def _esc_ass(text: str) -> str:
    return (
        (text or "")
        .replace("\\", "\\\\")
        .replace("{", "(")
        .replace("}", ")")
        .replace("\n", "\\N")
    )


def _wrap_ta(text: str, width: int = 68) -> list[str]:
    out: list[str] = []
    for para in (text or "").split("\n"):
        if not para.strip():
            out.append("")
        else:
            out.extend(textwrap.wrap(para, width=width, break_long_words=False, break_on_hyphens=False))
    return out


def render_tamil_page(
    page_num: int,
    total_pages: int,
    title: str,
    subtitle: str,
    footer_text: str,
    sections: list[tuple[str, list[str], tuple[int, int, int]]],
    out_png: str,
) -> None:
    """Render an A4 portrait page (1240x1754) with crisp shaped Tamil text."""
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
        "Style: Title,Noto Sans Tamil,34,&H00FFFFFF,&H00FFFFFF,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
        "Style: Sub,Noto Sans Tamil,21,&H00BFDBFE,&H00BFDBFE,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
        "Style: SecHead,Noto Sans Tamil,25,&H00A64E17,&H00A64E17,&H00000000,&H00000000,-1,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
        "Style: Body,Noto Sans Tamil,21,&H003B291E,&H003B291E,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,7,0,0,0,1",
        "Style: Footer,Noto Sans Tamil,18,&H008B7464,&H008B7464,&H00000000,&H00000000,0,0,0,0,100,100,0,0,1,0,0,8,0,0,0,1",
        "",
        "[Events]",
        "Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text",
        f"Dialogue: 0,0:00:00.00,0:00:05.00,Title,,0,0,0,,{{\\pos(58,42)}}{_esc_ass(title)}",
        f"Dialogue: 0,0:00:00.00,0:00:05.00,Sub,,0,0,0,,{{\\pos(58,104)}}{_esc_ass(subtitle)}  •  பக்கம் {page_num} / {total_pages}",
        f"Dialogue: 0,0:00:00.00,0:00:05.00,Footer,,0,0,0,,{{\\pos(620,1706)}}{_esc_ass(footer_text)}",
    ]

    cy = 204
    for sec_title, bullets, col in sections:
        wrapped = [_wrap_ta(b, 71) for b in bullets]
        total_lines = sum(max(1, len(wb)) for wb in wrapped)
        card_h = 74 + total_lines * 32 + len(bullets) * 10
        if cy + card_h > 1675:
            card_h = max(120, 1675 - cy)

        d.rounded_rectangle((52, cy, W - 52, cy + card_h), radius=16, fill=WHITE, outline=CARD_BORDER, width=2)
        d.rounded_rectangle((52, cy + 10, 61, cy + card_h - 10), radius=5, fill=col)

        r, g, b_c = col
        ass_col = f"&H00{b_c:02X}{g:02X}{r:02X}"
        ass_lines.append(
            f"Dialogue: 0,0:00:00.00,0:00:05.00,SecHead,,0,0,0,,{{\\c{ass_col}\\pos(82,{cy + 16})}}{_esc_ass(sec_title)}"
        )
        by = cy + 62
        for wb in wrapped:
            if by + len(wb) * 32 > cy + card_h - 8:
                break
            joined = "\\N".join(_esc_ass(line) for line in wb)
            ass_lines.append(f"Dialogue: 0,0:00:00.00,0:00:05.00,Body,,0,0,0,,{{\\pos(86,{by})}}{joined}")
            by += len(wb) * 32 + 10
        cy += card_h + 20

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


def images_to_pdf(png_paths: list[str], pdf_path: str, quality: int = 88) -> str:
    jpgs = []
    for p in png_paths:
        jpg_p = p[:-4] + ".jpg"
        Image.open(p).convert("RGB").save(jpg_p, format="JPEG", quality=quality, optimize=True)
        jpgs.append(Image.open(jpg_p))
    jpgs[0].save(pdf_path, format="PDF", resolution=150.0, save_all=True, append_images=jpgs[1:])
    return pdf_path
