"""Puts a candidate cover in a real itch.io browse grid, so it is judged among real neighbours (T113).

Run from the repo root:

    python Docs/ItchMedia/tools/grid_test.py <tile.png> [more tiles...] --grid <capture.png> --out <out.png>

The capture is a screenshot of an itch.io grid, taken at 1:1, with a JSON file of the same name beside it
(capture.json) that holds each tile slot's rectangle, the label boxes under it and the grid's label style. The
captures and their JSON files live in Saved/ItchMedia/grid/ (out of git: they show other people's covers, and are
for our own comparison only). Four were taken on 2026-12-15: popular, comedy, social_deduction (slot 3 is our own
live tile) and jam_entries.

To take a new one: signed out, set the browser's viewport to 790 x 600 (itch.io then shows 3 columns of 238 x 189
tiles and hides the filter sidebar), scroll so a row starts 12 px from the top, screenshot at 1:1, and read each
slot's boxes from the page (.game_thumb, .game_title a, .game_text, .game_author, .game_genre; the jam pages use
.label a.title, .user_row and .short_text). Two screens 500 px apart stack into three rows. Copy the JSON layout of
an existing capture. Placing our live cover in its real slot (social_deduction, slot 3) reproduces the real tile
to a mean difference of 8 of 255; the platform icons under the label are left out.

For each tile, it scales the tile the way itch.io does (fill 315 x 250, centre crop, then down to the slot's size),
pastes it over one slot (--slot, or the JSON's default_slot), and writes the game's name, short text and author
under it in the grid's own label style. It writes:
    out.png             the grid with the candidate in it (with several tiles: one panel per tile, side by side)
    out_squint.png      the squint test: the same at half the width and height (a quarter of the pixels), blurred
    out-<tile>.png      with several tiles, also each panel on its own, and its _squint copy
and prints, for every tile in the grid, two rough "pull" numbers: colourfulness (Hasler and Suesstrunk) and
big-shape contrast (the spread of brightness once the tile is shrunk to 12 x 10 pixels, which is what a squint
sees). They are proxies, not eye tracking: look at the images too.

Options: --slot N, --title, --text, --author, --genre (the label lines), --blur (squint blur radius, default 3).
"""
import argparse
import json
import os
import sys
from collections import Counter

from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageStat

ITCH_THUMB = (315, 250)  # the size itch.io serves a cover at in its grids ("315x250#c": fill, centre crop)
DEFAULTS = {
    "title": "No Humans On Set",
    "text": "A 15-minute social-deduction game: pose as a bot and fool an all-AI improv cast.",
    "author": "QuantumCalzone",
    "genre": "",
}
FONT_DIRS = [
    os.path.join(os.environ.get("WINDIR", r"C:\Windows"), "Fonts"),
    os.path.expanduser("~/Library/Fonts"),
    "/Library/Fonts",
    "/System/Library/Fonts/Supplemental",
    "/usr/share/fonts/truetype/lato",
]
FALLBACK = {"bold": ["Lato-Bold.ttf", "arialbd.ttf", "Arial Bold.ttf"],
            "regular": ["Lato-Regular.ttf", "arial.ttf", "Arial.ttf"]}


def find_font(name, size):
    bold = "Bold" in name
    for candidate in [name] + FALLBACK["bold" if bold else "regular"]:
        if os.path.isabs(candidate) and os.path.exists(candidate):
            return ImageFont.truetype(candidate, size)
        for d in FONT_DIRS:
            p = os.path.join(d, candidate)
            if os.path.exists(p):
                return ImageFont.truetype(p, size)
    print(f"warning: no font for {name}; using Pillow's default", file=sys.stderr)
    return ImageFont.load_default(size)


def fit_cover(tile, w, h):
    """Scale like itch.io: fill 315 x 250 and centre-crop, then the browser scales that to the slot."""
    tw, th = ITCH_THUMB
    s = max(tw / tile.width, th / tile.height)
    big = tile.resize((max(tw, round(tile.width * s)), max(th, round(tile.height * s))), Image.LANCZOS)
    x, y = (big.width - tw) // 2, (big.height - th) // 2
    return big.crop((x, y, x + tw, y + th)).resize((w, h), Image.LANCZOS)


def text_width(font, s):
    return font.getlength(s)


def ellipsize(font, s, width):
    if text_width(font, s) <= width:
        return s
    while s and text_width(font, s + "\u2026") > width:
        s = s[:-1]
    return s + "\u2026"


def wrap(font, s, width, lines):
    """Word-wrap into at most `lines` lines; the last line holds the rest, cut with an ellipsis like the browser."""
    words, out = s.split(), []
    while words and len(out) < lines - 1:
        cur = words.pop(0)
        while words and text_width(font, cur + " " + words[0]) <= width:
            cur += " " + words.pop(0)
        out.append(cur)
    if words:
        out.append(ellipsize(font, " ".join(words), width))
    return out


def draw_label(img, grid, slot, labels):
    """Clear the old label and write ours in the grid's own style, line by line as itch.io stacks them."""
    st = grid["styles"]
    x, ty, w, th = slot["thumb"]
    top = ty + th + 1
    data = slot.get("data") or [x, top, w, 110]
    clear_h = max(data[1] + data[3] - top, 110)
    box = (x, top, x + w, min(img.height, top + clear_h))
    bg = Counter(img.crop(box).get_flattened_data() if hasattr(img, "get_flattened_data")
                 else img.crop(box).getdata()).most_common(1)[0][0]  # the label area's own background
    d = ImageDraw.Draw(img)
    d.rectangle([box[0], box[1], box[2] - 1, box[3] - 1], fill=bg)
    y = (slot.get("title_box") or [x, top + 1])[1]
    # itch.io stacks the label rows 23 px apart after the title and 22 px after the others; a wrapped line adds
    # its own line height (19 px for the 16 px title). A style may override with "lines" and "line_height".
    for key in slot.get("order") or ["title", "text", "author", "genre"]:
        value = labels.get(key, "")
        if not value or key not in st:
            continue
        s = st[key]
        font = find_font(s["font"], s["size"])
        lines = wrap(font, value, w, s.get("lines", 2 if key == "title" else 1))
        line_h = s.get("line_height", 19 if key == "title" else 17)
        for j, line in enumerate(lines):
            d.text((x, round(y + j * line_h)), line, font=font, fill=tuple(s["color"]))
        y += (len(lines) - 1) * line_h + (23 if key == "title" else 22)


def colorfulness(tile):
    img = tile.convert("RGB")
    px = list(img.get_flattened_data() if hasattr(img, "get_flattened_data") else img.getdata())
    n = len(px)
    rg = [r - g for r, g, b in px]
    yb = [0.5 * (r + g) - b for r, g, b in px]
    m_rg, m_yb = sum(rg) / n, sum(yb) / n
    s_rg = (sum((v - m_rg) ** 2 for v in rg) / n) ** 0.5
    s_yb = (sum((v - m_yb) ** 2 for v in yb) / n) ** 0.5
    return (s_rg ** 2 + s_yb ** 2) ** 0.5 + 0.3 * (m_rg ** 2 + m_yb ** 2) ** 0.5


def big_shape_contrast(tile):
    small = tile.convert("L").resize((12, 10), Image.BOX)
    return ImageStat.Stat(small).stddev[0]


def stats(panel, grid, ours):
    rows = []
    for i, s in enumerate(grid["slots"]):
        x, y, w, h = s["thumb"]
        if y + h > panel.height:
            continue
        t = panel.crop((x, y, x + w, y + h))
        name = "OURS" if i == ours else (s.get("title") or f"slot {i}")[:28]
        rows.append((name, colorfulness(t), big_shape_contrast(t), ImageStat.Stat(t.convert("L")).mean[0]))
    for key, label in ((1, "colourfulness"), (2, "big-shape contrast")):
        ranked = sorted(rows, key=lambda r: -r[key])
        place = [r[0] for r in ranked].index("OURS") + 1
        print(f"  {label}: ours {ranked[place - 1][key]:.0f}, rank {place} of {len(rows)}"
              f" (top: {ranked[0][0]} {ranked[0][key]:.0f}; median {ranked[len(rows) // 2][key]:.0f})")
    mean = [r for r in rows if r[0] == "OURS"][0][3]
    print(f"  mean brightness: ours {mean:.0f} of 255 (page {sum(grid['page_bg']) / 3:.0f})")


def squint(img, radius):
    half = img.resize((max(1, img.width // 2), max(1, img.height // 2)), Image.LANCZOS)
    return half.filter(ImageFilter.GaussianBlur(radius))


def stem(p):
    return os.path.splitext(os.path.basename(p))[0]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("tiles", nargs="+", help="candidate cover images (any size; 630 x 500 is itch.io's shape)")
    ap.add_argument("--grid", required=True, help="a captured grid PNG with its slot JSON beside it")
    ap.add_argument("--out", required=True, help="output PNG")
    ap.add_argument("--slot", type=int, help="which slot to replace (index in the JSON); default: its default_slot")
    ap.add_argument("--blur", type=float, default=3.0, help="squint blur radius at half size (default 3)")
    for k, v in DEFAULTS.items():
        ap.add_argument(f"--{k}", default=v, help=f"label line (default: {v!r})")
    a = ap.parse_args()
    sys.stdout.reconfigure(errors="replace")  # other games' titles may not fit the console's code page

    meta_path = os.path.splitext(a.grid)[0] + ".json"
    with open(meta_path, encoding="utf-8") as f:
        grid = json.load(f)
    base = Image.open(a.grid).convert("RGB")
    slot_i = grid.get("default_slot", 0) if a.slot is None else a.slot
    slot = grid["slots"][slot_i]
    x, y, w, h = slot["thumb"]
    labels = {k: getattr(a, k) for k in DEFAULTS}

    panels = []
    for path in a.tiles:
        panel = base.copy()
        panel.paste(fit_cover(Image.open(path).convert("RGB"), w, h), (x, y))
        draw_label(panel, grid, slot, labels)
        print(f"{os.path.basename(path)} in {os.path.basename(a.grid)}, slot {slot_i} (was: {slot.get('title')}),"
              f" tile {w} x {h}")
        stats(panel, grid, slot_i)
        panels.append((path, panel))

    out_stem, ext = os.path.splitext(a.out)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    if len(panels) == 1:
        sheet = panels[0][1]
    else:
        cap, gap = 30, 16
        sheet = Image.new("RGB", (len(panels) * (base.width + gap) - gap, base.height + cap), (34, 34, 34))
        d = ImageDraw.Draw(sheet)
        font = find_font("LatoWeb-Bold.ttf", 18)
        for i, (path, panel) in enumerate(panels):
            px = i * (base.width + gap)
            d.text((px + 8, 5), os.path.basename(path), font=font, fill=(255, 255, 255))
            sheet.paste(panel, (px, cap))
            one = f"{out_stem}-{stem(path)}"
            panel.save(one + ext)
            squint(panel, a.blur).save(one + "_squint" + ext)
    sheet.save(a.out)
    squint(sheet, a.blur).save(out_stem + "_squint" + ext)
    print("wrote", a.out, "and", out_stem + "_squint" + ext)


if __name__ == "__main__":
    main()
