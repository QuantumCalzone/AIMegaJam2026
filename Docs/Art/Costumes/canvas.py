"""T129: the canvases and sheets for the costume edits, in Pillow, so that gen.py and fit.py run on a
computer with no swift and no sips (the PC). It does what canvas.swift and Docs/Art/Props/sheet.swift do,
with the same sizes and places. gen.py and fit.py use this file when Pillow is installed, and the Mac's
own tools when it is not. Run from anywhere:

  python Docs/Art/Costumes/canvas.py pad <in.png> <out.png> <W> <H>
      Scales the source to width W, puts it at the bottom, and fills the headroom above by stretching its
      top 24 px (the lineup's curtain folds run straight up, so they continue cleanly).
  python Docs/Art/Costumes/canvas.py tile <out.png> <W> <H> <img|-> [<img|-> ...]
      Equal panels side by side on plain light gray (#D9D9D9), each image scaled to fit its panel and
      centred; "-" leaves a panel empty.
  python Docs/Art/Costumes/canvas.py sheet <out.png> <panelW> <panelH> <label> <img> [<label> <img> ...]
      A fit sheet: the panels side by side on dark plum, each image scaled to fit, its label above it.
  python Docs/Art/Costumes/canvas.py grid <out.png> <cols> <cellW> <cellH> <label> <img> [...]
      Labeled cells in rows of <cols>, filled row by row, each image scaled to fit its cell.
  python Docs/Art/Costumes/canvas.py crop <in.png> <out.png> <x> <y> <w> <h>
      A crop in top-left pixel coordinates.
  python Docs/Art/Costumes/canvas.py cands <out.png> <rows> <label> <img> [<img> ...] <label> <img> ...
      A contact sheet of candidates, one column per costume: a label, then exactly <rows> images
      ("-" leaves a cell empty), numbered when there is a choice.
  python Docs/Art/Costumes/canvas.py png <file> [...]
      Rewrites each file as a real PNG (Leonardo serves JPEG data under a .png name).
  python Docs/Art/Costumes/canvas.py tint <in.png> <out.png> <#RRGGBB>
      A free preview of a color: the one object on plain gray, repainted in one flat clay color with its
      shading kept, as M_Clay tints a one-color model. For picking a role's color.
  python Docs/Art/Costumes/canvas.py chip <out.png> <#RRGGBB>
      A plain square of a color, to set beside a tint.
  python Docs/Art/Costumes/canvas.py stack <out.png> <img> [<img> ...]
      The images one above the other, each scaled to the first one's width: two parts of a set in one picture.
  python Docs/Art/Costumes/canvas.py rows <base.png> <from.png> <out.png> <y0> <y1>
      The base image with rows y0 to y1 of the second image laid over it (both the same size). It cuts a
      part out of one take and keeps the rest of another, where an edit removed too much.
"""
import sys
from pathlib import Path

from PIL import Image, ImageChops, ImageDraw, ImageFilter, ImageFont

GRAY = (217, 217, 217)      # 0.85: the plain light gray of every canvas
PLUM = (33, 26, 28)         # 0.13, 0.10, 0.11: the sheets' background
CREAM = (240, 227, 196)     # 0.94, 0.89, 0.77: the labels
FONTS = ["/System/Library/Fonts/Helvetica.ttc", "arialbd.ttf", "Arial Bold.ttf", "DejaVuSans-Bold.ttf"]


def load(path):
    """The image as RGB, with anything see-through laid over the canvas gray."""
    im = Image.open(path)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        flat = Image.new("RGB", im.size, GRAY)
        flat.paste(im, mask=im.getchannel("A"))
        return flat
    return im.convert("RGB")


def font(size):
    for name in FONTS:
        try:
            return ImageFont.truetype(name, size, index=1 if name.endswith(".ttc") else 0)
        except OSError:
            continue
    return ImageFont.load_default(size)


def fit(im, w, h):
    """The image scaled to fit inside w x h, and its top-left offset that centres it there."""
    s = min(w / im.width, h / im.height)
    nw, nh = max(1, round(im.width * s)), max(1, round(im.height * s))
    return im.resize((nw, nh), Image.LANCZOS), (round((w - nw) / 2), round((h - nh) / 2))


def save(im, out):
    Path(out).parent.mkdir(parents=True, exist_ok=True)
    im.save(out, "PNG")


def pad(src, out, W, H):
    im = load(src)
    ih = round(im.height * W / im.width)
    c = Image.new("RGB", (W, H), GRAY)
    if H > ih:
        c.paste(im.crop((0, 0, im.width, 24)).resize((W, H - ih + 1), Image.LANCZOS), (0, 0))
    c.paste(im.resize((W, ih), Image.LANCZOS), (0, H - ih))
    save(c, out)


def tile(out, W, H, paths):
    c, pw = Image.new("RGB", (W, H), GRAY), W / len(paths)
    for i, p in enumerate(paths):
        if str(p) == "-":
            continue
        im, (dx, dy) = fit(load(p), pw, H)
        c.paste(im, (round(pw * i) + dx, dy))
    save(c, out)


def sheet(out, pw, ph, pairs):
    gap, head, n = 12, 44, len(pairs)
    c = Image.new("RGB", (n * pw + (n + 1) * gap, head + ph + 2 * gap), PLUM)
    d, f = ImageDraw.Draw(c), font(24)
    for i, (label, p) in enumerate(pairs):
        x = gap + i * (pw + gap)
        d.text((x + pw / 2, gap + 30), label, font=f, fill=CREAM, anchor="ms")
        im, (dx, dy) = fit(load(p), pw, ph)
        c.paste(im, (x + dx, head + gap + dy))
    save(c, out)


def grid(out, cols, cw, ch, pairs):
    gap, head, n = 12, 34, len(pairs)
    rows = (n + cols - 1) // cols
    c = Image.new("RGB", (cols * cw + (cols + 1) * gap, rows * (head + ch) + (rows + 1) * gap), PLUM)
    d, f = ImageDraw.Draw(c), font(22)
    for i, (label, p) in enumerate(pairs):
        x, top = gap + (i % cols) * (cw + gap), gap + (i // cols) * (head + ch + gap)
        d.text((x + 4, top + 26), label, font=f, fill=CREAM, anchor="ls")
        im, (dx, dy) = fit(load(p), cw, ch)
        c.paste(im, (x + dx, top + head + dy))
    save(c, out)


def crop(src, out, x, y, w, h):
    save(load(src).crop((x, y, x + w, y + h)), out)


def cands(out, rows, columns):
    """columns: a list of (label, [path or "-", ...]) with rows paths each."""
    cell, gap, head, tag = 420, 16, 56, 30 if rows > 1 else 0
    n = len(columns)
    c = Image.new("RGB", (n * cell + (n + 1) * gap, head + rows * (cell + tag) + (rows + 1) * gap), PLUM)
    d = ImageDraw.Draw(c)
    for i, (label, paths) in enumerate(columns):
        x = gap + i * (cell + gap)
        d.text((x + cell / 2, gap + 32), label, font=font(26), fill=CREAM, anchor="ms")
        for r, p in enumerate(paths):
            top = head + gap + r * (cell + tag + gap)
            if str(p) != "-":
                c.paste(load(p).resize((cell, cell), Image.LANCZOS), (x, top))
            if rows > 1:
                d.text((x + cell / 2, top + cell + 24), str(r + 1), font=font(22), fill=CREAM, anchor="ms")
    save(c, out)


def to_png(files):
    for f in files:
        with Image.open(f) as im:
            if im.format == "PNG":
                continue
            im.load()
        im.save(f, "PNG")


def size(path):
    with Image.open(path) as im:
        return im.size


def rgb(hexcolor):
    h = hexcolor.lstrip("#")
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def tint(src, out, hexcolor):
    im = load(src)
    _, sat, val = im.convert("HSV").split()
    back = val.crop((0, 0, im.width, 8)).resize((1, 1), Image.BOX).getpixel((0, 0))   # the gray's brightness
    mask = ImageChops.lighter(sat.point(lambda v: 255 if v > 46 else 0),
                              val.point(lambda v: 255 if v < 0.78 * back else 0))
    mask = mask.filter(ImageFilter.MedianFilter(5)).filter(ImageFilter.GaussianBlur(1.5))
    lum = im.convert("L")
    hist = lum.histogram(mask.point(lambda v: 255 if v > 127 else 0))
    lit, seen = 255, 0
    for level, count in enumerate(hist):   # the object's lit side (its 80th percentile) gets the color itself
        seen += count
        if seen >= 0.8 * sum(hist):
            lit = max(1, level)
            break
    flat = Image.merge("RGB", [lum.point(lambda v, c=c: min(255, round(c * v / lit))) for c in rgb(hexcolor)])
    save(Image.composite(flat, im, mask), out)


def chip(out, hexcolor, side=420):
    c = Image.new("RGB", (side, side), GRAY)
    ImageDraw.Draw(c).rounded_rectangle((side * 0.2, side * 0.2, side * 0.8, side * 0.8), side * 0.08, fill=rgb(hexcolor))
    save(c, out)


def stack(out, paths):
    ims = [load(p) for p in paths]
    ims = [im if im.width == ims[0].width else im.resize((ims[0].width, round(im.height * ims[0].width / im.width)),
                                                          Image.LANCZOS) for im in ims]
    c, y = Image.new("RGB", (ims[0].width, sum(im.height for im in ims)), GRAY), 0
    for im in ims:
        c.paste(im, (0, y))
        y += im.height
    save(c, out)


def lay_rows(base, other, out, y0, y1):
    c, o = load(base), load(other)
    c.paste(o.crop((0, y0, o.width, y1)), (0, y0))
    save(c, out)


def pairs(args):
    return list(zip(args[0::2], args[1::2]))


def main(a):
    cmd = a[0] if a else ""
    if cmd == "pad":
        pad(a[1], a[2], int(a[3]), int(a[4]))
    elif cmd == "tile":
        tile(a[1], int(a[2]), int(a[3]), a[4:])
    elif cmd == "sheet":
        sheet(a[1], int(a[2]), int(a[3]), pairs(a[4:]))
    elif cmd == "grid":
        grid(a[1], int(a[2]), int(a[3]), int(a[4]), pairs(a[5:]))
    elif cmd == "crop":
        crop(a[1], a[2], *map(int, a[3:7]))
    elif cmd == "cands":
        rows, rest, columns = int(a[2]), a[3:], []
        while rest:
            columns.append((rest[0], rest[1:rows + 1]))
            rest = rest[rows + 1:]
        cands(a[1], rows, columns)
    elif cmd == "png":
        to_png(a[1:])
    elif cmd == "tint":
        tint(a[1], a[2], a[3])
    elif cmd == "chip":
        chip(a[1], a[2])
    elif cmd == "stack":
        stack(a[1], a[2:])
    elif cmd == "rows":
        lay_rows(a[1], a[2], a[3], int(a[4]), int(a[5]))
    else:
        sys.exit("pad, tile, sheet, grid, crop, cands, png, tint, chip, stack or rows")


if __name__ == "__main__":
    main(sys.argv[1:])
