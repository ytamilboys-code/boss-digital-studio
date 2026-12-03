#!/usr/bin/env python3
"""Render the Tamil cash-flow guide Markdown as a paginated storefront PDF."""
from pathlib import Path
import re
import sys

BASE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(BASE))
from scripts.tamil_pdf_renderer import BLUE, TEAL, GREEN, AMBER, PURPLE, NAVY, images_to_pdf, render_tamil_page

SOURCE = BASE / "freelance_pack/contract_cashflow_plan_ta.md"
OUTPUT = BASE / "freelance_pack/contract_cashflow_plan_ta.pdf"
PAGES = BASE / "freelance_pack/guide_pages"
COLORS = [BLUE, TEAL, GREEN, AMBER, PURPLE, NAVY]


def parse_sections(text):
    sections = []
    title = "வழிகாட்டி"
    body = []
    in_code = False
    for raw in text.splitlines():
        line = raw.strip()
        if line.startswith("```"):
            in_code = not in_code
            continue
        if not line or line == "---":
            continue
        if line.startswith("# "):
            title = line[2:].strip()
            continue
        if line.startswith("## "):
            if body:
                sections.append((title, body, COLORS[len(sections) % len(COLORS)]))
            title, body = line[3:].strip(), []
            continue
        if line.startswith("|---") or line.startswith("| ---"):
            continue
        if line.startswith("|"):
            cells = [re.sub(r"\*\*|`", "", c.strip()) for c in line.strip("|").split("|")]
            line = " • ".join(c for c in cells if c)
        line = re.sub(r"\[(.*?)\]\((.*?)\)", r"\1 — \2", line)
        line = re.sub(r"\*\*|`", "", line)
        line = re.sub(r"^[-*]\s+", "• ", line)
        line = re.sub(r"^\d+\.\s+", "• ", line)
        if line.startswith("> "):
            line = line[2:]
        body.append(line)
    if body:
        sections.append((title, body, COLORS[len(sections) % len(COLORS)]))
    return sections


def line_cost(section):
    _, bullets, _ = section
    return sum(max(1, (len(s) + 68) // 69) for s in bullets) + 2 * len(bullets) + 3


def paginate(sections, capacity=23):
    expanded = []
    for heading, bullets, color in sections:
        chunk, cost, part = [], 3, 1
        for bullet in bullets:
            item_cost = max(1, (len(bullet) + 68) // 69) + 2
            if chunk and cost + item_cost > capacity:
                label = heading if part == 1 else f"{heading} (தொடர்ச்சி {part})"
                expanded.append((label, chunk, color))
                chunk, cost, part = [], 3, part + 1
            chunk.append(bullet)
            cost += item_cost
        if chunk:
            label = heading if part == 1 else f"{heading} (தொடர்ச்சி {part})"
            expanded.append((label, chunk, color))
    pages, page, used = [], [], 0
    for sec in expanded:
        cost = line_cost(sec)
        if page and used + cost > capacity:
            pages.append(page)
            page, used = [], 0
        page.append(sec)
        used += cost
    if page:
        pages.append(page)
    return pages


def main():
    PAGES.mkdir(parents=True, exist_ok=True)
    pages = paginate(parse_sections(SOURCE.read_text(encoding="utf-8")))
    pngs = []
    for n, sections in enumerate(pages, 1):
        path = PAGES / f"cashflow_{n:02d}.png"
        render_tamil_page(n, len(pages), "ஒப்பந்தப் பணப்புழக்க வழிகாட்டி", "தமிழ் • திட்டமிடல் குறிப்புகள்", "BOSS Digital Studio • பண வருமானம் உறுதி அல்ல", sections, str(path))
        pngs.append(str(path))
    images_to_pdf(pngs, str(OUTPUT), quality=92)
    print(f"Created {OUTPUT} ({len(pages)} pages, {OUTPUT.stat().st_size} bytes)")


if __name__ == "__main__":
    main()
