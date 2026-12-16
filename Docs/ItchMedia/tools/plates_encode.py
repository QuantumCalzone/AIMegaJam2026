"""Encodes plates.py's PNG frames into the trailer's plate clips, and checks them.

    python Docs/ItchMedia/tools/plates_encode.py <plate> [<plate> ...]     or  --all
    python Docs/ItchMedia/tools/plates_encode.py --check <plate>          frame-step check of a finished clip

Reads Saved/ItchMedia/plates/<plate>/f_%05d.png (1920 x 1080, one PNG per 1/60 s of game time) and writes
Saved/ItchMedia/plates/<plate>.mp4: 60 fps H.264 (libx264, CRF 14, yuv420p, BT.709 tags), with no sound stream, which
cut_trailer.py accepts (a shot without "game_audio" is muted anyway). It refuses a plate with a missing frame.

--check pulls the clip's frames back, measures how far each frame moves from the one before (mean absolute
difference of a 480 x 270 copy), and lists any frame that repeats the one before or jumps more than 3 times the
median: a stutter in a camera move shows up there. It also writes <plate>_check.png, a sheet of 8 frames.
"""
import argparse
import glob
import os
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
PLATES = os.path.join(ROOT, "Saved", "ItchMedia", "plates")
FFMPEG = os.path.expandvars(r"%LOCALAPPDATA%\Microsoft\WinGet\Links\ffmpeg.exe")


def encode(name, start=0):
    d = os.path.join(PLATES, name)
    frames = sorted(glob.glob(os.path.join(d, "f_*.png")))[start:]
    if not frames:
        print(f"{name}: no frames")
        return False
    idx = [int(os.path.basename(f)[2:7]) for f in frames]
    if idx != list(range(start, start + len(idx))):
        print(f"{name}: frames missing ({len(idx)} found, last {idx[-1]})")
        return False
    out = os.path.join(PLATES, f"{name}.mp4")
    subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-y", "-framerate", "60", "-start_number", str(start),
                    "-i", os.path.join(d, "f_%05d.png"),
                    "-vf", "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p", "-c:v", "libx264", "-preset", "slow", "-crf", "14",
                    "-color_primaries", "bt709", "-color_trc", "bt709", "-colorspace", "bt709",
                    "-movflags", "+faststart", out], check=True)
    print(f"{name}: {len(frames)} frames, {len(frames) / 60:.2f} s -> {out}")
    return True


def check(name):
    from PIL import Image, ImageChops, ImageStat
    clip = os.path.join(PLATES, f"{name}.mp4")
    raw = subprocess.run([FFMPEG, "-hide_banner", "-loglevel", "error", "-i", clip, "-vf", "scale=480:270",
                          "-f", "rawvideo", "-pix_fmt", "gray", "-"], capture_output=True, check=True).stdout
    n = len(raw) // (480 * 270)
    fr = [Image.frombytes("L", (480, 270), raw[i * 129600:(i + 1) * 129600]) for i in range(n)]
    diffs = [ImageStat.Stat(ImageChops.difference(a, b)).mean[0] for a, b in zip(fr, fr[1:])]
    med = sorted(diffs)[len(diffs) // 2] if diffs else 0
    still = [i + 1 for i, x in enumerate(diffs) if x < 0.02]
    jumps = [(i + 1, round(x, 2)) for i, x in enumerate(diffs) if med > 0 and x > 3 * med and x > 1.0]
    print(f"{name}: {n} frames, median change {med:.3f}, repeated frames {still[:20]}{'...' if len(still) > 20 else ''}, "
          f"jumps {jumps[:20]}")
    sheet = Image.new("L", (480 * 4, 270 * 2))
    for k in range(8):
        sheet.paste(fr[min(n - 1, k * (n - 1) // 7)], ((k % 4) * 480, (k // 4) * 270))
    sheet.save(os.path.join(PLATES, f"{name}_check.png"))
    return diffs


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("plates", nargs="*")
    ap.add_argument("--all", action="store_true")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--start", type=int, default=0, help="first frame to use (push_in: 1, its frame 0 is off)")
    a = ap.parse_args()
    names = a.plates
    if a.all:
        names = sorted(n for n in os.listdir(PLATES) if os.path.isdir(os.path.join(PLATES, n)) and n != "preview")
    for n in names:
        if a.check:
            check(n)
        else:
            encode(n, a.start)


if __name__ == "__main__":
    sys.exit(main())
