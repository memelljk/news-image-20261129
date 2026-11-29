#!/usr/bin/env python3
"""Generate the NI-29 newspaper poster from stories.json (re-runnable).

Reads stories.json next to this script (or --stories path), draws a
1024x1024 broadsheet-style poster with PIL, writes entry.png.
Re-run after editing stories.json to refresh the evening edition.

Layout budget (exact, verified): grid 13 rows/col x 53px = 689 <= 694.

v2 PATCH vs v1 (only two strings changed; geometry untouched):
- masthead edition line: was hardcoded "stories to 00:30 UTC / evening
  refresh planned before submit" -> now reads data['coverage'].
- footer: was hardcoded "v1 MORNING DRAFT — stories to 00:30 UTC ..."
  -> now "FINAL EDITION — stories to <coverage>".
Apply by copying this file over generate_poster.py in the repo.
"""
import argparse
import json
import sys
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

W, H = 1024, 1024
PAPER = (248, 244, 233)
INK = (18, 18, 18)
RED = (158, 27, 27)
GREY = (90, 86, 76)
RULE = (180, 172, 150)
DARK = (26, 26, 26)
BLUE = (31, 78, 121)

FONT_DIR = Path("/usr/share/fonts/truetype/dejavu")


def font(name, size):
    return ImageFont.truetype(str(FONT_DIR / name), size)


F_SERIF_B = lambda s: font("DejaVuSerif-Bold.ttf", s)      # noqa: E731
F_SANS_B = lambda s: font("DejaVuSans-Bold.ttf", s)        # noqa: E731
F_SANS = lambda s: font("DejaVuSans.ttf", s)               # noqa: E731


def wrap(draw, text, fnt, max_w):
    """Greedy word wrap returning list of lines that fit max_w."""
    words = text.split()
    lines, cur = [], ""
    for word in words:
        trial = (cur + " " + word).strip()
        if draw.textlength(trial, font=fnt) <= max_w:
            cur = trial
        else:
            if cur:
                lines.append(cur)
            cur = word
    if cur:
        lines.append(cur)
    return lines


def shrink_to_fit(draw, text, fnt, max_w, min_size=10):
    """Shrink bold-sans font until text fits on one line; return font."""
    size = fnt.size
    f = fnt
    while draw.textlength(text, font=f) > max_w and size > min_size:
        size -= 1
        f = font("DejaVuSans-Bold.ttf", size)
    return f


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--stories", default=str(Path(__file__).parent / "stories.json"))
    ap.add_argument("--out", default=str(Path(__file__).parent / "entry.png"))
    args = ap.parse_args()

    data = json.loads(Path(args.stories).read_text())
    stories = data["stories"]
    assert 35 <= len(stories) <= 40, f"want 35-40 stories, got {len(stories)}"

    img = Image.new("RGB", (W, H), PAPER)
    d = ImageDraw.Draw(img)

    MX = 22
    CW = (W - 2 * MX - 2 * 14) // 3   # 317px columns

    # ---------- masthead ----------
    y = 14
    title = "THE WORLD IN ONE PAGE"
    tf = F_SERIF_B(50)
    d.text(((W - d.textlength(title, font=tf)) / 2, y), title, font=tf, fill=INK)
    y += 56
    d.line([(MX, y), (W - MX, y)], fill=INK, width=3)
    y += 6
    date_txt = "SUNDAY 29 NOVEMBER 2026"
    df = F_SERIF_B(34)
    d.text(((W - d.textlength(date_txt, font=df)) / 2, y), date_txt, font=df, fill=RED)
    y += 42
    sub = f"{len(stories)} dated stories  ·  sources + verification tags  ·  UTC timeline"
    sf = F_SANS(13)
    d.text(((W - d.textlength(sub, font=sf)) / 2, y), sub, font=sf, fill=INK)
    y += 18
    # v2: edition line reads coverage from stories.json (no more "DRAFT").
    ed = f"{data['edition']}  ·  stories to {data.get('coverage', '29 Nov 18:00 UTC')}"
    ef = F_SANS(10)
    d.text(((W - d.textlength(ed, font=ef)) / 2, y), ed, font=ef, fill=GREY)
    y += 16
    d.line([(MX, y), (W - MX, y)], fill=INK, width=3)
    y += 8

    # ---------- DATE CHECK band (one line) ----------
    band_h = 32
    d.rectangle([(MX, y), (W - MX, y + band_h)], fill=DARK)
    check = data["date_check"]
    cf = F_SANS_B(12)
    assert d.textlength(check, font=cf) <= W - 2 * MX - 24, "date_check too long"
    d.text(((W - d.textlength(check, font=cf)) / 2, y + 9), check,
           font=cf, fill=(255, 255, 255))
    y += band_h + 8
    grid_top = y

    # ---------- grid geometry ----------
    # timeline: rule 6 + title 16 + 2 rows x 33 = 88; footer line + text = 24
    tl_top = H - 10 - 24 - 88
    grid_bottom = tl_top - 6
    grid_h = grid_bottom - grid_top
    CELL_H = 53
    rows = max(len(cols) for cols in
               [[s for i, s in enumerate(stories) if i % 3 == c] for c in range(3)])
    assert rows * CELL_H <= grid_h, f"grid overflow: {rows * CELL_H} > {grid_h}"
    print(f"grid_top={grid_top} grid_bottom={grid_bottom} budget={grid_h} "
          f"need={rows * CELL_H}", file=sys.stderr)

    cols = [[], [], []]
    for i, s in enumerate(stories):
        cols[i % 3].append(s)

    hf = F_SANS_B(12)
    bf = F_SANS(9)
    mf = F_SANS(8)
    mfb = F_SANS_B(8)

    for ci, col in enumerate(cols):
        x = MX + ci * (CW + 14)
        cy = grid_top
        for idx, s in enumerate(col):
            # headline: one line, shrink if needed
            hfont = shrink_to_fit(d, s["headline"], hf, CW)
            d.text((x, cy), s["headline"], font=hfont, fill=INK)
            cy += 15
            # body: exactly 2 lines, ellipsis if it would wrap further
            blines = wrap(d, s["body"], bf, CW)
            if len(blines) > 2:
                blines = blines[:2]
                while d.textlength(blines[1] + " …", font=bf) > CW:
                    blines[1] = blines[1].rsplit(" ", 1)[0]
                blines[1] += " …"
            for ln in blines:
                d.text((x, cy), ln, font=bf, fill=INK)
                cy += 11
            cy += 12 * (2 - len(blines))  # pad short bodies
            # meta: coloured section + grey rest, one line
            sec_col = RED if s["section"] in ("POLITICS", "CONFLICT") else BLUE
            rest = f" · {s['source']} · {s['time']} · [{s['tag']}]"
            mfont = mf
            while (d.textlength(s["section"], font=mfb)
                   + d.textlength(rest, font=mfont) > CW and mfont.size > 7):
                mfont = font("DejaVuSans.ttf", mfont.size - 1)
            d.text((x, cy), s["section"], font=mfb, fill=sec_col)
            d.text((x + d.textlength(s["section"], font=mfb), cy),
                   rest, font=mfont, fill=GREY)
            cy += 10
            cy += 5
            if idx < len(col) - 1:
                d.line([(x, cy - 3), (x + CW, cy - 3)], fill=RULE, width=1)

    # ---------- timeline ----------
    ty = tl_top
    d.line([(MX, ty), (W - MX, ty)], fill=INK, width=2)
    ty += 6
    d.text((MX, ty), "THE DAY IN UTC — 29 NOVEMBER 2026",
           font=F_SANS_B(11), fill=RED)
    ty += 16
    tl = data["timeline"]
    tw4 = (W - 2 * MX - 3 * 10) // 4
    for row in range(2):
        for c in range(4):
            item = tl[row * 4 + c]
            tx = MX + c * (tw4 + 10)
            d.text((tx, ty), item["t"], font=F_SANS_B(9), fill=INK)
            for j, ln in enumerate(wrap(d, item["label"], F_SANS(9), tw4)[:2]):
                d.text((tx, ty + 11 + j * 11), ln, font=F_SANS(9), fill=GREY)
        ty += 33

    # ---------- footer ----------
    fy = H - 10 - 24 + 6
    d.line([(MX, fy - 6), (W - MX, fy - 6)], fill=RULE, width=1)
    # v2: final-edition footer, no "DRAFT", no "refresh planned".
    foot = (f"{data['edition']} — stories to {data.get('coverage', '29 Nov 18:00 UTC')} · "
            "Sources as printed; tolls marked unverified where noted")
    ff = F_SANS(9)
    d.text(((W - d.textlength(foot, font=ff)) / 2, fy), foot, font=ff, fill=GREY)

    out = Path(args.out)
    img.save(out, "PNG", optimize=True)
    print(f"wrote {out} {out.stat().st_size} bytes")


if __name__ == "__main__":
    main()
