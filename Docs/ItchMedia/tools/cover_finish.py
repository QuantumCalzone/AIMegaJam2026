"""Finishes T113's cover candidates: a mild grade, the game's name, the itch.io sizes, and a contact sheet to compare
them. No paint-over: only levels, contrast, saturation, a vignette, the crop, the name and a hook line.

Run from the repo root after cover_render.py has rendered Saved/ItchMedia/cover/<X>_full.png for each candidate:

    python Docs/ItchMedia/tools/cover_finish.py "<UE_ROOT>/Engine/Content/Slate/Fonts/Roboto-Black.ttf" D E F
    python Docs/ItchMedia/tools/cover_finish.py "<UE_ROOT>/Engine/Content/Slate/Fonts/Roboto-Black.ttf" A B C

A, B and C (2026-12-14, rejected) keep the jam cover's layout: the name across the top third (cover_title.py), and
X_full.png, X_630.png, X_grid.png (315 x 250) and sheet.png. D, E and F (2026-12-15, after cover_brief.md) use
cover_layout.py: a smaller name in the bottom third and, where LAYOUT gives one, the hook line on an ink panel just
above it. Each writes, in Docs/ItchMedia/cover_candidates/:
    X_full.png (2520 x 2000), X_630.png (630 x 500, the page's cover), X_tile.png (255 x 202, a laptop's grid tile)
    and X_phone.png (172 x 137, a phone's), and, for a candidate with a hook line, the same four as X_nohook_*.png
and sheet2.png: each at 630 x 500 with its label, and under it the same at 255 x 202 and 172 x 137.

GRADE and LAYOUT below hold each candidate's grade and layout; change them there and run again.
"""
import os
import subprocess
import sys

from PIL import Image, ImageDraw, ImageEnhance, ImageFont

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
RAW = os.path.join(ROOT, "Saved", "ItchMedia", "cover")
OUT = os.path.join(ROOT, "Docs", "ItchMedia", "cover_candidates")
OLD = os.path.join(ROOT, "Docs", "ItchMedia", "cover.png")
INK = (0x16, 0x12, 0x25)
GOLD = (0xF2, 0xC1, 0x4E)

# Per candidate: black and white points for levels (0-255), contrast, saturation, vignette strength (0 is none),
# and extra arguments for cover_title.py (for example ["--shade", "0.35"]).
GRADE = {
    "A": {"black": 10, "white": 252, "contrast": 1.08, "saturation": 1.10, "vignette": 0.35, "title": []},
    "B": {"black": 10, "white": 250, "contrast": 1.08, "saturation": 1.10, "vignette": 0.35, "title": []},
    "C": {"black": 10, "white": 252, "contrast": 1.08, "saturation": 1.10, "vignette": 0.35, "title": []},
    "D": {"black": 16, "white": 248, "contrast": 1.12, "saturation": 1.12, "vignette": 0.30},
    "E": {"black": 16, "white": 248, "contrast": 1.12, "saturation": 1.12, "vignette": 0.30},
    "F": {"black": 16, "white": 248, "contrast": 1.12, "saturation": 1.12, "vignette": 0.30},
}
# cover_layout.py's arguments for the face-led candidates; "hook" adds the hook line (and an X_nohook_* set without it).
HOOK = ["--hook", "You're the|only human.", "--hook-style", "panel", "--hook-angle", "0"]
LAYOUT = {
    "D": {"args": [], "hook": HOOK},
    "E": {"args": [], "hook": HOOK},
    "F": {"args": [], "hook": None},   # the head fills 60% of the height: no room for a hook line under it
}


def levels(img, black, white):
    k = 255.0 / max(white - black, 1)
    lut = [min(255, max(0, round((v - black) * k))) for v in range(256)]
    return img.point(lut * 3)


def vignette(img, strength):
    if strength <= 0:
        return img
    w, h = img.size
    small = Image.new("L", (64, 64))
    for y in range(64):
        for x in range(64):
            dx, dy = (x - 31.5) / 31.5, (y - 31.5) / 31.5
            d = min(1.0, (dx * dx + dy * dy) ** 0.5 / 1.25)
            small.putpixel((x, y), round(255 * strength * d ** 2.2))
    mask = small.resize((w, h), Image.BICUBIC)
    return Image.composite(Image.new("RGB", (w, h), (0, 0, 0)), img, mask)


def grade(src, dst, g):
    img = Image.open(src).convert("RGB")
    img = levels(img, g["black"], g["white"])
    img = ImageEnhance.Contrast(img).enhance(g["contrast"])
    img = ImageEnhance.Color(img).enhance(g["saturation"])
    img = vignette(img, g["vignette"])
    img.save(dst)


def sheet(font_path, names):
    pad, lab = 24, 64
    W = pad + 3 * (630 + pad)
    top = [Image.open(os.path.join(OUT, f"{n}_630.png")).convert("RGB") for n in names]
    small = [Image.open(os.path.join(OUT, f"{n}_grid.png")).convert("RGB") for n in names]
    small.append(Image.open(OLD).convert("RGB").resize((315, 250), Image.LANCZOS))
    H = pad + lab + 500 + pad + lab + 250 + pad
    img = Image.new("RGB", (W, H), INK)
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(font_path, 40)
    fs = ImageFont.truetype(font_path, 26)
    for i, (n, t) in enumerate(zip(names, top)):
        x = pad + i * (630 + pad)
        d.text((x, pad + 8), f"{n}  (630 x 500)", font=f, fill=GOLD)
        img.paste(t, (x, pad + lab))
    y = pad + lab + 500 + pad
    labels = [f"{n}  315 x 250" for n in names] + ["jam cover  315 x 250"]
    for i, (t, l) in enumerate(zip(small, labels)):
        x = pad + i * (315 + pad + 140)
        d.text((x, y + 18), l, font=fs, fill=(255, 255, 255))
        img.paste(t, (x, y + lab))
    img.save(os.path.join(OUT, "sheet.png"), optimize=True)
    print("wrote", os.path.join(OUT, "sheet.png"), img.size)


def layout(n, tmp):
    """The face-led layout: X_* with the hook line if LAYOUT gives one, and X_nohook_* without it."""
    L = LAYOUT[n]
    sets = [(n, L["args"] + (L["hook"] or []))]
    if L["hook"]:
        sets.append((f"{n}_nohook", L["args"]))
    made = []
    for stem, args in sets:
        o = os.path.join(OUT, stem)
        subprocess.run([sys.executable, os.path.join(HERE, "cover_layout.py"), tmp, o + "_full.png",
                        "--small", o + "_630.png", "--tile", o + "_tile.png", "--phone", o + "_phone.png"] + args,
                       check=True)
        made.append(stem)
    return made


def sheet2(font_path, stems):
    """Each candidate at 630 x 500 with its label, and under it at 255 x 202 and 172 x 137, on itch.io's white."""
    pad, lab, col = 24, 56, 630
    W = pad + len(stems) * (col + pad)
    H = pad + lab + 500 + pad + 202 + pad + 30
    img = Image.new("RGB", (W, H), (255, 255, 255))
    d = ImageDraw.Draw(img)
    f = ImageFont.truetype(font_path, 34)
    for i, s in enumerate(stems):
        x = pad + i * (col + pad)
        d.text((x, pad + 6), s.replace("_nohook", ", no hook line"), font=f, fill=INK)
        img.paste(Image.open(os.path.join(OUT, f"{s}_630.png")).convert("RGB"), (x, pad + lab))
        y = pad + lab + 500 + pad
        img.paste(Image.open(os.path.join(OUT, f"{s}_tile.png")).convert("RGB"), (x, y))
        img.paste(Image.open(os.path.join(OUT, f"{s}_phone.png")).convert("RGB"), (x + 255 + pad, y + 202 - 137))
    d.text((pad, H - pad + 2), "Top: 630 x 500 (the page). Under it: 255 x 202 (a laptop's grid) and 172 x 137 (a phone's).",
           font=ImageFont.truetype(font_path, 22), fill=INK, anchor="ld")
    img.save(os.path.join(OUT, "sheet2.png"), optimize=True)
    print("wrote", os.path.join(OUT, "sheet2.png"), img.size)


def main():
    font = sys.argv[1]
    names = sys.argv[2:] or ["D", "E", "F"]
    os.makedirs(OUT, exist_ok=True)
    stems = []
    for n in names:
        src = os.path.join(RAW, f"{n}_full.png")
        tmp = os.path.join(RAW, f"{n}_graded.png")
        grade(src, tmp, GRADE[n])
        if n in LAYOUT:
            stems += layout(n, tmp)
            continue
        subprocess.run([sys.executable, os.path.join(HERE, "cover_title.py"), tmp, font,
                        os.path.join(OUT, f"{n}_full.png"), "--small", os.path.join(OUT, f"{n}_630.png"),
                        "--grid", os.path.join(OUT, f"{n}_grid.png")] + GRADE[n]["title"], check=True)
    if names == ["A", "B", "C"]:
        sheet(font, names)
    elif stems:
        sheet2(font, stems)


if __name__ == "__main__":
    main()
