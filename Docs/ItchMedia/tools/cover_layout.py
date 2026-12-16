"""The face-led cover's layout (T113, after cover_brief.md): a smaller name at the bottom and an optional hook line.

cover_title.py sets the name across the top third, as the jam's cover had it; that layout stays for rebuilding the old
covers. This one follows the brief: the faces keep the top of the tile, and the name sits in the bottom third, over
the bodies, in the same style (Roboto Black, UIStyle's Gold as a light-to-deep gradient, an InkSolid outline, a soft
shadow), at most a quarter of the tile's height. A hook line, if any, goes on in the game's stamp style (caption.py's
stamp: a tilted curtain-red slab, white Roboto Black, a white rim) or on an ink panel with old-gold trim.

    python Docs/ItchMedia/tools/cover_layout.py <render.png> <out_full.png> [--small out_630.png]
        [--tile out_255.png] [--phone out_172.png] [--crop-x N] [--crop-y N]
        [--name-cap 0.09] [--name-bottom 0.955] [--lines "NO HUMANS|ON SET"] [--shade 0.34]
        [--hook "You're the|only human."] [--hook-cap 0.07] [--hook-x 0.5] [--hook-y auto] [--hook-angle -5]
        [--hook-style stamp|panel]

Every size is a share of the cover's height. --name-cap is the height of each line's capitals (the brief: at least
0.09, so 12 px on a 137 px phone tile); --name-bottom is where the last line's baseline sits. --hook-cap is the hook's
capital height (the brief: at least 0.07); "|" breaks a line; --hook-y auto puts the slab just above the name. --tile and --phone write the sizes itch.io shows in its
grids: 255 x 202 on a laptop, 172 x 137 on a phone. Needs Pillow; the fonts come from the engine (UE_ROOT).
"""
import argparse
import os

from PIL import Image, ImageDraw, ImageFilter, ImageFont

from cover_title import CAP, GOLD, INK, SHAPE, gradient, line_masks

UE_ROOT = os.environ.get("UE_ROOT", "E:/Epic Games/UE_5.8")
FONTS = os.path.join(UE_ROOT, "Engine", "Content", "Slate", "Fonts")
RED = (0xC8, 0x20, 0x2F)            # curtain red, the vote and the cut
OLD_GOLD = (0xA9, 0x87, 0x3A)
WHITE = (255, 255, 255)
TRACKING = 0.04


def font(weight, size):
    return ImageFont.truetype(os.path.join(FONTS, f"Roboto-{weight}.ttf"), size)


def ramp_up(w, h, y0, a0):
    """An alpha ramp that is 0 above y0 and rises to a0 at the bottom edge."""
    col = Image.new("L", (1, h))
    for y in range(h):
        k = min(max((y - y0) / max(h - y0, 1), 0.0), 1.0)
        col.putpixel((0, y), round(255 * a0 * k ** 1.3))
    return col.resize((w, h))


def name(img, lines, cap, bottom, shade):
    W, H = img.size
    size = round(cap * H / CAP)
    f = font("Black", size)
    stroke = max(2, round(size * 0.06))
    if shade > 0:
        img = Image.composite(Image.new("RGB", img.size, INK), img, ramp_up(W, H, H * (1 - shade), 0.78))
    gap = round(size * 0.16)
    n = len(lines)
    bases = [round(bottom * H - (n - 1 - i) * (cap * H + gap)) for i in range(n)]
    fills, outlines = [], []
    for text, base in zip(lines, bases):
        fl, ol = line_masks(img.size, f, text, size, TRACKING, base, stroke)
        fills.append((fl, base))
        outlines.append(ol)
    outline = outlines[0]
    for o in outlines[1:]:
        outline = Image.composite(o, outline, o)
    shadow = Image.new("L", img.size, 0)
    shadow.paste(outline.filter(ImageFilter.GaussianBlur(stroke * 1.0)).point(lambda v: round(v * 0.75)),
                 (0, round(stroke * 0.9)))
    img = Image.composite(Image.new("RGB", img.size, (0, 0, 0)), img, shadow)
    img = Image.composite(Image.new("RGB", img.size, INK), img, outline)
    for fl, base in fills:
        top = round(base - cap * H)
        gold = Image.new("RGB", img.size, GOLD[1][1])
        gold.paste(gradient(W, round(cap * H), GOLD), (0, top))
        img = Image.composite(gold, img, fl)
    return img, bases[0] - cap * H


def hook(img, text, cap, cx, cy, angle, style, above=None):
    W, H = img.size
    size = round(cap * H / CAP)
    f = font("Black", size)
    lines = text.split("|")
    lead = round(size * 1.08)
    tw = max(f.getlength(t) for t in lines)
    padx, pady = round(size * 0.32), round(size * 0.22)
    sw, sh = round(tw + 2 * padx), round(lead * (len(lines) - 1) + cap * H + 2 * pady)
    slab = Image.new("RGBA", (sw, sh), (0, 0, 0, 0))
    d = ImageDraw.Draw(slab)
    rim = max(3, round(size * 0.05))
    if style == "stamp":
        d.rounded_rectangle((rim, rim, sw - rim, sh - rim), round(size * 0.12), fill=RED + (255,), outline=WHITE,
                            width=rim)
        color = WHITE
    else:
        d.rounded_rectangle((rim, rim, sw - rim, sh - rim), round(size * 0.12), fill=INK + (240,), outline=OLD_GOLD,
                            width=rim)
        color = GOLD[1][1]
    for i, t in enumerate(lines):
        base = pady + cap * H + i * lead
        d.text((sw / 2, base), t, font=f, fill=color, anchor="ms")
    slab = slab.rotate(-angle, expand=True, resample=Image.BICUBIC)
    if above is not None:               # "auto": the slab's lowest corner sits just over the name's capitals
        cy = (above - 0.012 * H - slab.height / 2) / H
    pos = (round(cx * W - slab.width / 2), round(cy * H - slab.height / 2))
    canvas = img.convert("RGBA")
    shadow = Image.new("RGBA", canvas.size, (0, 0, 0, 0))
    shadow.paste((0, 0, 0, 170), (pos[0] + rim * 2, pos[1] + rim * 3), slab)
    canvas.alpha_composite(shadow.filter(ImageFilter.GaussianBlur(rim * 2.5)))
    canvas.alpha_composite(slab, pos)
    return canvas.convert("RGB")


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("render")
    ap.add_argument("out")
    ap.add_argument("--small")
    ap.add_argument("--tile")
    ap.add_argument("--phone")
    ap.add_argument("--crop-x", type=int)
    ap.add_argument("--crop-y", type=int)
    ap.add_argument("--lines", default="NO HUMANS|ON SET")
    ap.add_argument("--name-cap", type=float, default=0.09)
    ap.add_argument("--name-bottom", type=float, default=0.955)
    ap.add_argument("--shade", type=float, default=0.34)
    ap.add_argument("--hook")
    ap.add_argument("--hook-cap", type=float, default=0.07)
    ap.add_argument("--hook-x", type=float, default=0.5)
    ap.add_argument("--hook-y", default="auto", help="the slab's centre as a share of the height, or auto")
    ap.add_argument("--hook-angle", type=float, default=-5)
    ap.add_argument("--hook-style", choices=["stamp", "panel"], default="stamp")
    a = ap.parse_args()

    art = Image.open(a.render).convert("RGB")
    H = art.height
    W = round(H * SHAPE)
    if W > art.width:
        W, H = art.width, round(art.width / SHAPE)
    cx = a.crop_x if a.crop_x is not None else (art.width - W) // 2
    cy = a.crop_y if a.crop_y is not None else (art.height - H) // 2
    img = art.crop((cx, cy, cx + W, cy + H))
    img, name_top = name(img, a.lines.split("|"), a.name_cap, a.name_bottom, a.shade)
    if a.hook:
        auto = a.hook_y == "auto"
        img = hook(img, a.hook, a.hook_cap, a.hook_x, 0.0 if auto else float(a.hook_y), a.hook_angle, a.hook_style,
                   above=name_top if auto else None)
    img.save(a.out, optimize=True)
    print(f"wrote {a.out} ({W} x {H}); the name's caps start at {name_top / H:.2f} of the height")
    for path, size in ((a.small, (630, 500)), (a.tile, (255, 202)), (a.phone, (172, 137))):
        if path:
            img.resize(size, Image.LANCZOS).save(path, optimize=True)
            print(f"wrote {path} ({size[0]} x {size[1]})")


if __name__ == "__main__":
    main()
