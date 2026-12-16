"""Make a labelled test clip for every clip an edit list names, so the cut can be timed before the footage exists.

    python Docs/ItchMedia/tools/trailer_placeholders.py Docs/ItchMedia/trailer_edit.json Saved/ItchMedia
    python Docs/ItchMedia/tools/trailer_placeholders.py Docs/ItchMedia/trailer_edit.json Saved/ItchMedia/pipeline_test/clips
    python Docs/ItchMedia/tools/cut_trailer.py Docs/ItchMedia/trailer_edit.json --clips-root Saved/ItchMedia/pipeline_test/clips --out x.mp4 --check

It makes every clip the edit list names that is not in OUT_DIR yet. With OUT_DIR the edit's clips_root
(Saved/ItchMedia), that is only the stand-ins (the plates and recordings are there already); with an empty
folder it is every clip, for a timing test of the whole cut.

Each clip is what record.py writes (1920 x 1080, constant 60 fps H.264, 48 kHz stereo AAC), long enough for its
shot ("in" + length x speed + 2 s): a flat colour of its own, ffmpeg's moving test pattern (to see speed changes
and cuts), its running source time burned in, and a quiet tone of its own pitch (about -30 dBFS). A shot with
"placeholder" (the text of what the real shot must show) gets a stand-in that says so: PLACEHOLDER, its bars and
that text across the top half; the bottom half stays plain, so the captions over it can be judged. A shot
without it gets the clip's name. A still (png, jpg) gets a labelled frame.

Existing files are kept. --force makes again only the files this script made (it tags them), never real footage.
Write them under Saved/, never into Docs/.
"""
import argparse
import colorsys
import hashlib
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import cut_trailer as ct  # noqa: E402  (the same time grid and ffmpeg lookup)
import caption as cap  # noqa: E402  (the same fonts)

FONT = os.path.join(cap.FONTS, "Roboto-Bold.ttf")
TAG = "trailer_placeholder"


def esc(s):
    """Escape a value for an ffmpeg filter argument inside single quotes."""
    return s.replace("\\", "/").replace(":", "\\:").replace("'", "’")


def colour(name):
    h = int(hashlib.md5(name.encode()).hexdigest()[:6], 16) / 0xFFFFFF
    r, g, b = colorsys.hsv_to_rgb(h, 0.45, 0.42)
    return f"0x{round(r * 255):02X}{round(g * 255):02X}{round(b * 255):02X}", 220 + int(h * 660)


def is_ours(path):
    p = subprocess.run([ct.tool("ffprobe"), "-v", "error", "-show_entries", "format_tags=comment", "-of",
                        "csv=p=0", path], capture_output=True, text=True)
    return TAG in p.stdout


def label_png(path, bars, clip, want):
    """The stand-in's label: PLACEHOLDER, its bars, the clip name and what the real shot must show."""
    from PIL import Image, ImageDraw
    img = Image.new("RGBA", (cap.W, cap.H), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    x, y = cap.SAFE[0], cap.SAFE[1] + 10
    big, mid, small = cap.font("Black", 76), cap.font("Bold", 46), cap.font("Bold", 34)
    d.text((x, y), "PLACEHOLDER", font=big, fill=cap.COLORS["amber"], stroke_width=4, stroke_fill=cap.INK)
    d.text((x + big.getlength("PLACEHOLDER") + 40, y), bars, font=big, fill=cap.WHITE, stroke_width=4,
           stroke_fill=cap.INK)
    y += 100
    d.text((x, y), clip, font=small, fill=cap.QUIET)
    y += 54
    for line in cap.wrap(want, mid, 1160)[:7]:
        d.text((x, y), line, font=mid, fill=cap.WHITE, stroke_width=3, stroke_fill=cap.INK)
        y += 58
    img.save(path)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edit")
    ap.add_argument("out_dir")
    ap.add_argument("--force", action="store_true", help="make again the files this script made")
    a = ap.parse_args()
    d = json.load(open(a.edit, encoding="utf-8"))
    m = d["music"]
    grid = ct.Grid(float(m["bpm"]), int(m.get("beats_per_bar", 4)), float(d.get("bar1_at", 0.0)))
    need, t = {}, grid.bar1_at
    for i, s in enumerate(d["shots"]):
        start, end = ct.span(s, grid, f"shot {i + 1}", start_default=t)
        t = end
        if "clip" not in s or os.path.isabs(s["clip"]) or os.path.exists(os.path.join(ct.REPO, s["clip"])):
            continue
        secs = float(s.get("in", 0)) + (end - start) * float(s.get("speed", 1.0)) + 2.0
        n = need.setdefault(s["clip"], {"secs": 0.0, "bars": [], "want": []})
        n["secs"] = max(n["secs"], secs)
        n["bars"].append(f"bar {grid.label(start)} to {grid.label(end)}")
        if s.get("placeholder"):
            n["want"].append(str(s["placeholder"]))
    font = esc(FONT)
    made = 0
    tmp = tempfile.mkdtemp()
    for clip, n in sorted(need.items()):
        out = os.path.join(a.out_dir, clip)
        if os.path.exists(out):
            if not a.force:
                continue
            if not is_ours(out):
                print(f"kept {ct.rel(os.path.abspath(out))}: it is not a placeholder this script made")
                continue
        os.makedirs(os.path.dirname(out), exist_ok=True)
        secs = n["secs"]
        bg, hz = colour(clip)
        meta = ["-metadata", f"comment={TAG}"]
        if os.path.splitext(clip)[1].lower() in ct.STILLS:
            cmd = [ct.tool("ffmpeg"), "-y", "-v", "error", "-f", "lavfi", "-i",
                   f"color=c={bg}:s=1920x1080,drawtext=fontfile='{font}':text='STILL {esc(clip)}':fontsize=80:"
                   f"fontcolor=white:x=(w-tw)/2:y=(h-th)/2", "-frames:v", "1", out]
        else:
            ins = ["-f", "lavfi", "-i", f"color=c={bg}:s=1920x1080:r=60:d={secs:.3f}",
                   "-f", "lavfi", "-i", f"testsrc2=s=1280x720:r=60:d={secs:.3f}",
                   "-f", "lavfi", "-i", f"sine=f={hz}:r=48000:d={secs:.3f}"]
            clock = (f"drawtext=fontfile='{font}':text='src %{{pts\\:hms}}  frame %{{n}}':fontsize=40:"
                     f"fontcolor=white:borderw=3:bordercolor=black")
            if n["want"]:
                png = os.path.join(tmp, f"label{made}.png")
                label_png(png, ", ".join(dict.fromkeys(n["bars"])), clip, " / ".join(dict.fromkeys(n["want"])))
                ins += ["-i", png]
                px, py = 1920 - cap.SAFE[0] - 480, cap.SAFE[1] + 10
                vf = (f"[1:v]scale=480:270[ts];[0:v][ts]overlay={px}:{py}[a];[a][3:v]overlay=0:0,"
                      f"{clock}:x={px}:y={py + 285},format=yuv420p[v]")
            else:
                vf = (f"[1:v]scale=640:360[ts];[0:v][ts]overlay=(W-w)/2:(H-h)/2,"
                      f"drawtext=fontfile='{font}':text='{esc(clip)}':fontsize=84:fontcolor=white:borderw=5:"
                      f"bordercolor=black:x=(w-tw)/2:y=120,{clock}:x=(w-tw)/2:y=240,format=yuv420p[v]")
            cmd = [ct.tool("ffmpeg"), "-y", "-v", "error", *ins,
                   "-filter_complex", vf + ";[2:a]volume=-24dB,aformat=channel_layouts=stereo[a]",
                   "-map", "[v]", "-map", "[a]", "-c:v", "libx264", "-preset", "ultrafast", "-crf", "20",
                   "-r", "60", "-c:a", "aac", "-b:a", "128k", "-ar", "48000", "-ac", "2", *meta, out]
        ct.run(cmd, f"the placeholder {clip}")
        made += 1
        print(f"made {ct.rel(os.path.abspath(out))} ({secs:.1f} s, {hz} Hz)")
    print(f"{made} placeholder(s) made, {len(need) - made} already there, in {ct.rel(os.path.abspath(a.out_dir))}")


if __name__ == "__main__":
    main()
