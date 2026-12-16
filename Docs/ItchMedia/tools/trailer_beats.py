"""Measure a music file's tempo, first downbeat and the shape of its bars, for the trailer's beat grid.

Plain Python and ffmpeg, no numpy. ffmpeg decodes the file to mono PCM in three bands (full, low under
200 Hz for the timpani and basses, high over 2 kHz for the string and harpsichord attacks); this script
builds an onset envelope from each (the rise of the log energy every 5.8 ms), finds the beat period by
autocorrelation, then fits a straight line through the onset peaks nearest each beat (weighted least
squares), which gives the tempo to a hundredth of a BPM and the time of beat 1. The downbeat is the one of
the four beat phases that carries the most low-band attack. It then prints one row per bar: loudness,
low-band loudness, and how hard the downbeat hits, which is how the sections show up.

    python Docs/ItchMedia/tools/trailer_beats.py SourceAssets/Audio/music/t100/01_title.flac [--beats-per-bar 4]
    python Docs/ItchMedia/tools/trailer_beats.py <music> --check <bpm> <downbeat_s>   # how far real onsets sit from a grid

Run it again if the trailer's music changes, and copy the numbers into trailer_edit.json's "music".
"""
import argparse
import math
import os
import subprocess
import sys
from array import array

SR = 22050
HOP = 128                     # 5.8 ms
WIN = 512


def ffmpeg_bin(name):
    links = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Links", name + ".exe")
    return links if os.path.exists(links) else name


def decode(path, af=None):
    cmd = [ffmpeg_bin("ffmpeg"), "-v", "error", "-i", path, "-ac", "1", "-ar", str(SR)]
    if af:
        cmd += ["-af", af]
    cmd += ["-f", "f32le", "-"]
    raw = subprocess.run(cmd, capture_output=True, check=True).stdout
    a = array("f")
    a.frombytes(raw[: len(raw) // 4 * 4])
    if sys.byteorder != "little":
        a.byteswap()
    return a


def energy_frames(x):
    """Mean square in a WIN window every HOP samples."""
    cs = [0.0]
    acc = 0.0
    for v in x:
        acc += v * v
        cs.append(acc)
    n = (len(x) - WIN) // HOP
    return [(cs[i * HOP + WIN] - cs[i * HOP]) / WIN for i in range(n)]


def onset_env(e):
    """Half-wave rectified rise of log energy against the max of the 3 frames before, minus a 0.25 s local mean."""
    le = [10 * math.log10(v + 1e-10) for v in e]
    d = [0.0] * len(le)
    for i in range(3, len(le)):
        d[i] = max(0.0, le[i] - max(le[i - 3], le[i - 2], le[i - 1]))
    k = int(0.25 * SR / HOP)
    cs = [0.0]
    for v in d:
        cs.append(cs[-1] + v)
    out = []
    for i, v in enumerate(d):
        a, b = max(0, i - k), min(len(d), i + k + 1)
        out.append(max(0.0, v - (cs[b] - cs[a]) / (b - a)))
    return out


def onsets(path):
    """The onset envelope used everywhere: all bands, plus the low band (timpani, basses) and the high band
    (string and harpsichord attacks), so a bass hit under a held chord still counts. Returns (env, low, full
    energy frames, low energy frames, high energy frames)."""
    ef = energy_frames(decode(path))
    el = energy_frames(decode(path, "lowpass=f=200,lowpass=f=200"))
    eh = energy_frames(decode(path, "highpass=f=2000,highpass=f=2000"))
    on_f, on_l, on_h = onset_env(ef), onset_env(el), onset_env(eh)
    return [f + 0.7 * l + 0.7 * h for f, l, h in zip(on_f, on_l, on_h)], on_l, ef, el, eh


def autocorr_period(env, bpm_lo=70, bpm_hi=180):
    fps = SR / HOP
    best = None
    n = len(env)
    m = sum(env) / n
    z = [v - m for v in env]
    for lag in range(int(60 * fps / bpm_hi), int(60 * fps / bpm_lo) + 1):
        s = sum(z[i] * z[i + lag] for i in range(0, n - lag, 2))
        # favour the period a listener taps: weight by a broad window around 120 BPM
        bpm = 60 * fps / lag
        w = math.exp(-0.5 * (math.log2(bpm / 120) / 0.6) ** 2)
        if best is None or s * w > best[0]:
            best = (s * w, lag)
    return best[1] / fps


def interp(env, t):
    fps = SR / HOP
    x = t * fps
    i = int(x)
    if i < 0 or i + 1 >= len(env):
        return 0.0
    f = x - i
    return env[i] * (1 - f) + env[i + 1] * f


def comb(env, period, dur):
    """Best phase for a beat period: the one whose beats land on the most onset strength."""
    fps = SR / HOP
    best = (-1, 0.0)
    steps = int(period * fps)
    for p in range(steps):
        t0 = p / fps
        s, t = 0.0, t0
        while t < dur:
            s += interp(env, t)
            t += period
        if s > best[0]:
            best = (s, t0)
    return best[1]


def peak_near(env, t, radius=0.06):
    fps = SR / HOP
    i0, i1 = max(1, int((t - radius) * fps)), min(len(env) - 2, int((t + radius) * fps))
    if i1 <= i0:
        return None, 0.0
    i = max(range(i0, i1 + 1), key=lambda j: env[j])
    a, b, c = env[i - 1], env[i], env[i + 1]
    den = a - 2 * b + c
    off = 0.5 * (a - c) / den if den != 0 else 0.0       # parabolic sub-frame peak
    return (i + off) / fps, b


def fit_grid(env, period, phase, dur, rounds=3):
    """Weighted least squares of onset peak time against beat number."""
    for _ in range(rounds):
        pts = []
        k = 0
        while phase + k * period < dur:
            t, w = peak_near(env, phase + k * period, radius=min(0.06, period * 0.2))
            if t is not None and w > 0:
                pts.append((k, t, w))
            k += 1
        sw = sum(w for _, _, w in pts)
        mk = sum(k * w for k, _, w in pts) / sw
        mt = sum(t * w for _, t, w in pts) / sw
        num = sum(w * (k - mk) * (t - mt) for k, t, w in pts)
        den = sum(w * (k - mk) ** 2 for k, _, w in pts)
        period = num / den
        phase = mt - period * mk
    # residuals of the stronger half of the beats
    pts.sort(key=lambda p: -p[2])
    strong = pts[: max(1, len(pts) // 2)]
    res = [t - (phase + k * period) for k, t, _ in strong]
    rms = math.sqrt(sum(r * r for r in res) / len(res))
    return period, phase, rms, len(pts)


def db(v):
    return 10 * math.log10(v + 1e-12)


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("music")
    ap.add_argument("--beats-per-bar", type=int, default=4)
    ap.add_argument("--check", nargs=2, type=float, metavar=("BPM", "DOWNBEAT"),
                    help="only report how far the onsets sit from this grid")
    a = ap.parse_args()

    env, on_l, ef, el, eh = onsets(a.music)
    dur = (len(ef) * HOP + WIN) / SR
    print(f"{a.music}: {dur:.3f} s")

    if a.check:
        bpm, down = a.check
        period = 60 / bpm
        k0 = math.ceil((0 - down) / period)
        errs = []
        k = k0
        while down + k * period < dur - 0.1:
            t, w = peak_near(env, down + k * period, radius=min(0.06, period * 0.2))
            if t is not None:
                errs.append((w, t - (down + k * period)))
            k += 1
        errs.sort(key=lambda e: -e[0])
        strong = [e for _, e in errs[: len(errs) // 2]]
        print(f"grid {bpm} BPM from {down:.4f} s: strong-half onsets sit {1000 * sum(strong) / len(strong):+.1f} ms "
              f"on average from the grid, rms {1000 * math.sqrt(sum(e * e for e in strong) / len(strong)):.1f} ms")
        return

    p0 = autocorr_period(env)
    ph0 = comb(env, p0, dur)
    period, phase, rms, n = fit_grid(env, p0, ph0, dur)
    bpm = 60 / period
    print(f"autocorrelation: {60 / p0:.2f} BPM; least-squares fit over {n} beats: {bpm:.3f} BPM "
          f"(beat {period * 1000:.2f} ms), beat grid from {phase:.4f} s, strong-beat rms {rms * 1000:.1f} ms")

    # Downbeat: which beat phase (mod beats-per-bar) carries the most low-band attack, then full-band.
    bpb = a.beats_per_bar
    score = [0.0] * bpb
    score_f = [0.0] * bpb
    k = 0
    while phase + k * period < dur:
        t = phase + k * period
        _, wl = peak_near(on_l, t, 0.04)
        _, wf = peak_near(env, t, 0.04)
        score[k % bpb] += wl
        score_f[k % bpb] += wf
        k += 1
    tot = [l + 0.5 * f for l, f in zip(score, score_f)]
    dphase = max(range(bpb), key=lambda i: tot[i])
    down = phase + dphase * period
    while down - period * bpb >= -0.02:
        down -= period * bpb
    bar = period * bpb
    print("attack by beat of the bar (low band / all bands): " +
          ", ".join(f"beat {i + 1 - dphase if i >= dphase else i + 1 - dphase + bpb}: {score[i]:.1f}/{score_f[i]:.1f}"
                    for i in range(bpb)))
    print(f"first downbeat {down:.4f} s; bar {bar:.4f} s; {dur / bar:.3f} bars in the file")
    print(f"loop check: the file holds {(dur - down) / bar:.3f} bars after the first downbeat; "
          f"{dur / bar:.3f} bars in all (a whole number means the loop keeps the grid when it wraps)")

    # One row per bar.
    fps = SR / HOP
    print("\n bar  start s   RMS dB  low dB  high dB  downbeat hit  (# = louder)")
    rows = []
    b = 0
    while down + b * bar < dur:
        t0, t1 = down + b * bar, min(dur, down + (b + 1) * bar)
        i0, i1 = int(t0 * fps), min(len(ef), int(t1 * fps))
        if i1 - i0 < 10:
            break
        rf = db(sum(ef[i0:i1]) / (i1 - i0))
        rl = db(sum(el[i0:i1]) / (i1 - i0))
        rh = db(sum(eh[i0:i1]) / (i1 - i0))
        _, hit = peak_near(on_l, t0, 0.05)
        rows.append((b + 1, t0, rf, rl, rh, hit))
        b += 1
    lo = min(r[2] for r in rows)
    for n_, t0, rf, rl, rh, hit in rows:
        print(f"{n_:4d}  {t0:7.3f}  {rf:7.1f} {rl:7.1f} {rh:8.1f}  {hit:8.2f}      {'#' * max(0, round(rf - lo))}")
    if down > 0.05:
        i1 = int(down * fps)
        print(f"   (pickup before bar 1: 0.000 to {down:.3f} s, {db(sum(ef[:i1]) / max(1, i1)):.1f} dB)")


if __name__ == "__main__":
    main()
