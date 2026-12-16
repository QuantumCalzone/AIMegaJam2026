"""Cut the trailer from an edit list (JSON) and recorded clips, with ffmpeg, on the beat of the title music.

    python Docs/ItchMedia/tools/cut_trailer.py Docs/ItchMedia/trailer_edit.json --out Docs/ItchMedia/trailer.mp4 --check
    python Docs/ItchMedia/tools/cut_trailer.py Docs/ItchMedia/trailer_edit.json --validate      # print the timeline, render nothing
    python Docs/ItchMedia/tools/cut_trailer.py Docs/ItchMedia/trailer_edit.json --out x.mp4 --draft   # fast, half size

    --clips-root DIR  look for the clips here instead of the edit file's "clips_root" (for test footage)
    --work DIR        where the intermediate files go (default Saved/ItchMedia/trailer_work, out of git); each shot is
                      cached there and re-rendered only when its entry, its clip or the shot-rendering code changes
    --check           after rendering: ffprobe the file (fails outside 45 to 60 s, over 100 MB, or with no sound),
                      measure its loudness, find its cuts and how far each sits from the music's onsets, measure
                      each music join (a click, a jump in level, the beats after it against the grid), and write
                      to <work>/full/check/ (<work>/draft/check/ with --draft): one frame every 2 s with a contact
                      sheet and a phone-width sheet, cuts.png (the last and first frame at every cut) and
                      captions.png (every caption at its middle, 640 px wide)
    Make test clips for every clip the edit list names with trailer_placeholders.py, to time a cut before the
    footage exists; measure a music file's tempo and downbeat with trailer_beats.py.

Needs Python 3.10+, Pillow, ffmpeg and ffprobe (winget's Links folder is found on its own), and caption.py beside
this file (the captions are drawn by it). Run from anywhere; relative paths in the edit file are from the repo root.

How it works: one ffmpeg run per shot renders a uniform 60 fps intermediate of exactly the shot's frame count, and
the shot's own game sound (or silence) as a WAV of exactly 800 samples a frame (48 kHz / 60 fps). The shots are
joined with ffmpeg's concat demuxer without re-encoding. The audio is mixed in one pass (music segments, the game
sound, one-shots, the ducking envelope), limited if a true peak needs it, then set to -14 LUFS with a two-pass
loudnorm in linear mode. The last pass lays the captions over the picture and encodes the trailer.

THE EDIT FILE

Keys that start with "_" are notes and are ignored. Times on the timeline are written two ways:

    position   "13" = bar 13, beat 1;  "13.3" = bar 13, beat 3;  "13.2.5" = half a beat after beat 2;
               a JSON number = seconds.  Bar 1, beat 1 is at "bar1_at" seconds (default 0).
    duration   "2b" = two beats;  "1bar" = one bar;  "0.5s" or a JSON number = seconds.

The grid's tempo is the music's ("music.bpm"), and every time is rounded to the nearest frame at 60 fps.

    {
      "clips_root": "Saved/ItchMedia",            clip paths are looked up here first, then from the repo root
      "music": {
        "file": "SourceAssets/Audio/music/t100/01_title.flac",
        "bpm": 126.006, "beats_per_bar": 4,
        "beat0": 0.3776,                            source time of the music's beat 0 (measured, trailer_beats.py)
        "first_downbeat": 1.806,                    source time of the first downbeat (beat 3)
        "gain_db": 0,
        "duck": {"attack": 0.12, "release": 0.35},  ramps for a shot's or a sound's "duck"
        "segments": [                               where each stretch of the music plays; joined with a short blend
          {"at": "1",  "src_beat": 3,  "until": "15"},          src_beat: a beat of the music's grid, or "src": s
          {"at": "15", "src_beat": 62, "until": "25"},
          {"at": "25", "src_beat": 129, "until": "28.4", "fade_out": "3b"}
        ]
      },
      "audio": {"loudness": -14, "true_peak": -1.0, "fade_out": 1.5},
      "video": {"crf": 18, "preset": "slow", "maxrate": "12M", "audio_bitrate": "256k"},
      "shots": [                                    in order, end to end: no gaps, no overlaps
        {"clip": "plates/push_in.mp4", "in": 0.5, "len": "2bar", "fade_in": 0.6,
         "move": {"from": [0.5, 0.5, 1.0], "to": [0.5, 0.45, 1.15], "ease": "inout"}},
        {"clip": "plates/closeup_openai.mp4", "len": "2b", "zoom": 1.1, "center": [0.5, 0.4]},
        {"clip": "show1/act_out.mp4", "in": 31.2, "len": "1bar", "speed": 2.0, "game_audio": 12, "duck": 8},
        {"black": true, "len": "1b"}
      ],
      "captions": [                                 any span of the timeline, independent of the shots
        {"kind": "hook", "text": "One of these robots is human.|{you:It's you.}", "at": "2", "until": "3", "veil": 0.4},
        {"kind": "quote", "speaker": "Anthropic", "line": "...word for word...", "at": "13", "len": "2bar"},
        {"kind": "stamp", "text": "CUT!", "at": "20", "len": "1bar"},
        {"kind": "title", "text": "Free on itch.io", "at": "27", "until": "31", "veil": 0.6}
      ],
      "sounds": [
        {"file": "SourceAssets/Audio/show/S_Applause.wav", "at": "27", "gain_db": -4, "fade_out": 1.5}
      ]
    }

Music segments. "at" and "until" (or "len") on the timeline, and where it starts in the file: "src_beat" (a beat
of the music's grid, beat0 + n x beat) or "src" (seconds). Without "until" a segment plays to the file's end.
A segment starts 20 ms early with a fade in and the one before it rings 80 ms past the join, so a join is click-
free and the new downbeat lands on time. "fade_out" (a duration) fades it out by its "until"; "fade_in" too.
The music is lowered under any shot or sound with "duck"; the game sound passes a -3 dBFS limiter.

Shots. "clip" is a video (a record.py clip: 1920 x 1080, 60 fps, 48 kHz stereo) or a still image (png, jpg).
"at" is optional: a shot starts where the one before it ends. Give "until" or "len".
    in          seconds into the clip (default 0), snapped to the nearest frame: 0.4167 is frame 25 at 60 fps
    master      true: take the picture from the recording's 4:4:4 master (<name>.video.mkv beside <name>.mp4,
                lined up with <name>.sync.json), the sound from the .mp4; "in" stays in .mp4 seconds. Use it for
                every zoom into a recording: the .mp4's 4:2:0 colour smears coloured text when it is enlarged
    placeholder what the real shot must show (text): the clip is a stand-in from trailer_placeholders.py, so its
                game_audio and duck are ignored and --validate and --check list it. To put the real footage in,
                change "clip" and "in" and delete "placeholder"
    speed       2.0 plays twice as fast (the clip must hold len x speed seconds after "in"); sound keeps its pitch
    zoom/center a fixed crop: zoom 1 = the whole frame (the largest 16:9 view of a still), center = the view's
                middle as a share of the source's width and height
    move        an animated crop: {"from": [cx, cy, zoom], "to": [cx, cy, zoom], "ease": "inout"|"in"|"out"|"linear"};
                sub-pixel smooth (ffmpeg's perspective filter), the zoom changes at an even rate. A still is
                supersampled 2x first, so a push-in on a still stays sharp
    fade_in, fade_out   from/to black, a duration;  flash: a fade from white at the start, a duration
    game_audio  the clip's own sound, as a gain in dB (absent = muted). record.py's clips are quiet: the game's
                music sits about -42 dB RMS in them, so start near +12 and judge by ear. The clip's sound holds the
                game's own music too, unless it was recorded with the music muted
    duck        dB to lower the music under this shot (for example under a featured game sound)
    black       true (or "color": "#161225"): a plain frame, no clip

Captions are drawn by caption.py (hook, quote, stamp, title), cropped to what they draw and laid over the picture.
    hook   text ("|" breaks a line; {you:..} {gold:..} {red:..} {openai:..} {anthropic:..} {spacexai:..} {meta:..}
           colour a stretch), size (104), y (the block's middle, px; default the frame's middle), x (the left
           edge, px: left-aligned; default centred), veil (0 to 1), panel (true: an ink plate behind each line,
           for a bot's name over the bot itself)
    veil_from  (hook, title) the veil covers only the frame below this y (px), fading in over 240 px
    quote  speaker (OpenAI, Anthropic, SpaceXAI, Meta or You), line (word for word from the show's NHOS: log),
           size (70), max_w (1500)
    stamp  text, size (200), angle (-8)
    title  text (the line under the name; default "Free on itch.io"), size (190), y (the top of the name, px;
           default 24% down), veil
    in     "pop" (hook, stamp, title: a quick scale-down onto the beat), "fade" (quote) or "cut";  in_s, a duration
    out    "fade" (default, 0.1 s ending at "until") or "cut"
The readability rules are enforced: nothing is set under 56 px (a quote's speaker is 0.8 x its size but never under
56 px), a quote is at most two lines and holds the screen 2.5 s plus 0.3 s a word over eight, and what a caption
draws stays inside the title-safe area, 5% in from every edge.

Sounds. Every file must be listed in Docs/Assets.md's Audio section (its name, or its name without trailing digits).
    file, at, gain_db (0), in (seconds into the file), len (a duration; default the whole file), fade_in, fade_out,
    duck

THE MUSIC (SourceAssets/Audio/music/t100/01_title.flac, S_MusicTitle), measured with trailer_beats.py on 2026-12-13

    69.06 s, 44.1 kHz stereo, -14.5 LUFS, true peak -1.1 dBTP. It is the game's loop, cut from the steady middle
    of a 120 s take, so it has no intro and no ending of its own: the file's end runs back into its start.
    Tempo 126.006 BPM (beat 0.47617 s, bar of four 1.9047 s), steady: the strong onsets sit within 11.7 ms rms of
    one straight grid across the whole file. Beat k is at 0.3776 + 0.47617 k s; the file holds 145 beats.
    It is in 4/4, but the bar's phase moves by one beat in the middle (generated music): harmonic changes and the
    tutti arrivals fall on beats 3, 7, 11 ... (downbeats at 1.806 + 1.9047 n s) up to about 28.5 s, and on beats
    62, 66, 70 ... (downbeats at 29.900 + 1.9047 n s) from 29.9 s on. 145 beats is 36 bars and one beat, so the
    game's loop also shifts the bar at its seam. So place each music segment from a downbeat of its own part
    ("src_beat"), and the trailer's grid stays a clean 4/4.
    Cut on the beat. The basses and timpani mark the beats everywhere; in the opening part (to 28.5 s) the upper
    strings also accent the off-beats, half a beat after each beat, as hard as the beats, so trailer_beats.py and
    --check list strong onsets there that sit 238 ms off the grid. They are eighth notes, not a wrong grid.

    beat   time    what
       0    0.38   the loop's seam tail (loud), then a quiet pickup
       3    1.81   the opening tutti lands (G to C): main theme, loud (-12 to -14 dB) through beat 30
      31   15.14   F, then B flat at beat 33: call and response, loud and soft bars, to about 28.5 s
      59   28.47   transition: the basses fade out (skip it: it is three beats long)
      62   29.90   the light part: no basses, quieter (-18 to -21 dB), five bars
      81   38.95   a grand pause (39.1 to 39.4 s, -27 to -32 dB)
      82   39.42   THE BIG HIT: a tutti F major chord, the strongest accent in the piece; hits again on
                   beats 84, 86 and 88 (every second beat), F major held to 43.2 s
      91   43.71   modulation towards G, quieter
     102   48.95   a quiet G major passage (-20 to -27 dB), timpani on beats 106 (50.85 s) and 114 (54.66 s)
     129   61.80   the build: the basses return at 62.7 s, louder at 63.7 s; a sharp tutti attack on beat 135
     137   65.61   THE CLIMAX: G major, the loudest moment (-7.7 dB), a bass and timpani hit under a swell;
                   D major on beats 138 to 139
     140   67.04   the drop: quiet to the file's end (69.06 s)

    The trailer's first edit (trailer_edit.json) plays beats 3-58 under bars 1-14, beats 62-101 under bars 15-24
    (so the big hit lands on bar 20, the stamp, after the grand pause), and beats 129 on under bars 25-28, so the
    climax lands on bar 27, the end card, and the drop fades out under the applause. A natural ending of the piece
    exists only in the full 120 s take (Local/audio/candidates/ on the Mac, per Docs/AudioShortlist.md).
"""
import argparse
import hashlib
import inspect
import json
import math
import os
import re
import shutil
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, HERE)

FPS = 60
SR = 48000
SPF = SR // FPS                         # 800 audio samples a frame
FULL = (1920, 1080)
MIN_PX = 56
LENGTH_RANGE = (45.0, 60.0)
MAX_MB = 100.0
STILLS = {".png", ".jpg", ".jpeg", ".webp", ".bmp", ".tif", ".tiff"}
SPEAKERS = {"OpenAI", "Anthropic", "SpaceXAI", "Meta", "You"}
DEFAULT_SIZE = {"hook": 104, "quote": 70, "stamp": 200, "title": 190}
POP_SCALE = {"hook": 1.12, "stamp": 1.35, "title": 1.08, "quote": 1.06}
VERSION = "2"                           # bump to re-render every cached shot
BT709 = ["-colorspace", "bt709", "-color_primaries", "bt709", "-color_trc", "bt709", "-color_range", "tv"]


class EditError(Exception):
    pass


# ---------------------------------------------------------------- tools

def tool(name):
    links = os.path.join(os.environ.get("LOCALAPPDATA", ""), "Microsoft", "WinGet", "Links", name + ".exe")
    if os.path.exists(links):
        return links
    found = shutil.which(name)
    if not found:
        raise EditError(f"{name} not found: install ffmpeg (winget install Gyan.FFmpeg) or put it on PATH")
    return found


def run(cmd, what):
    p = subprocess.run(cmd, capture_output=True, text=True, encoding="utf-8", errors="replace")
    if p.returncode != 0:
        tail = "\n".join(p.stderr.strip().splitlines()[-15:])
        raise EditError(f"ffmpeg failed on {what}:\n{tail}\n(command: {' '.join(cmd)[:600]} ...)")
    return p.stderr


_probe_cache = {}


def probe(path):
    if path not in _probe_cache:
        p = subprocess.run([tool("ffprobe"), "-v", "error", "-show_format", "-show_streams", "-of", "json", path],
                           capture_output=True, text=True)
        if p.returncode != 0:
            raise EditError(f"ffprobe can't read {path}: {p.stderr.strip()[:300]}")
        _probe_cache[path] = json.loads(p.stdout)
    return _probe_cache[path]


def stream(info, kind):
    return next((s for s in info["streams"] if s["codec_type"] == kind), None)


def duration(info):
    return float(info["format"].get("duration", 0) or 0)


def rel(p):
    try:
        return os.path.relpath(p, REPO).replace("\\", "/")
    except ValueError:
        return p


# ---------------------------------------------------------------- time

POS_RE = re.compile(r"^\s*(\d+)(?:\.(\d+(?:\.\d+)?))?\s*$")
DUR_RE = re.compile(r"^\s*(\d+(?:\.\d+)?)\s*(s|b|beat|beats|bar|bars)?\s*$")


class Grid:
    def __init__(self, bpm, bpb, bar1_at):
        self.bpm, self.bpb, self.bar1_at = bpm, bpb, bar1_at
        self.beat = 60.0 / bpm
        self.bar = self.beat * bpb

    def pos(self, v, where):
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return float(v)
        if isinstance(v, str):
            s = v.strip()
            if s.endswith("s"):
                try:
                    return float(s[:-1])
                except ValueError:
                    pass
            m = POS_RE.match(s)
            if m:
                bar, beat = int(m.group(1)), float(m.group(2) or 1)
                if bar < 1 or not 1 <= beat < self.bpb + 1:
                    raise EditError(f"{where}: {v!r} is not a bar.beat position (bars from 1, beats 1 to {self.bpb})")
                return self.bar1_at + ((bar - 1) * self.bpb + beat - 1) * self.beat
        raise EditError(f'{where}: can\'t read the position {v!r}: write "13" (bar 13), "13.3" (bar 13, beat 3) '
                        f'or a number of seconds')

    def dur(self, v, where):
        if isinstance(v, (int, float)) and not isinstance(v, bool):
            return float(v)
        m = DUR_RE.match(v) if isinstance(v, str) else None
        if not m:
            raise EditError(f'{where}: can\'t read the duration {v!r}: write "2b" (beats), "1bar" or seconds')
        n, unit = float(m.group(1)), (m.group(2) or "s")
        return n * (self.beat if unit.startswith("b") and not unit.startswith("bar") else
                    self.bar if unit.startswith("bar") else 1.0)

    def label(self, t):
        beats = round((t - self.bar1_at) / self.beat, 2)
        bar, beat = int(beats // self.bpb) + 1, beats % self.bpb + 1
        b = f"{beat:.2f}".rstrip("0").rstrip(".")
        return f"{bar}.{b}"


def frame(t):
    return int(round(t * FPS))


def span(d, grid, where, start_default=None):
    """(start, end) in seconds from "at" plus "until" or "len"."""
    if "at" in d:
        a = grid.pos(d["at"], where)
    elif start_default is not None:
        a = start_default
    else:
        raise EditError(f"{where}: needs \"at\"")
    if "until" in d and "len" in d:
        raise EditError(f"{where}: give \"until\" or \"len\", not both")
    if "until" in d:
        b = grid.pos(d["until"], where)
    elif "len" in d:
        b = a + grid.dur(d["len"], where)
    else:
        raise EditError(f"{where}: needs \"until\" or \"len\"")
    if frame(b) <= frame(a):
        raise EditError(f"{where}: ends ({grid.label(b)}, {b:.3f} s) at or before it starts ({grid.label(a)}, {a:.3f} s)")
    return a, b


# ---------------------------------------------------------------- the edit list

def assets_audio_section():
    path = os.path.join(REPO, "Docs", "Assets.md")
    text = open(path, encoding="utf-8").read()
    if "## Audio" not in text:
        raise EditError("Docs/Assets.md has no '## Audio' section")
    sec = text.split("## Audio", 1)[1]
    nxt = re.search(r"\n## ", sec)
    return sec[: nxt.start()] if nxt else sec


def listed_in_assets(path, section):
    stem = os.path.splitext(os.path.basename(path))[0]
    base = os.path.basename(path)
    trimmed = re.sub(r"\d+$", "", stem)
    return base in section or stem in section or (len(trimmed) > 3 and trimmed in section)


def resolve(p, clips_root):
    if os.path.isabs(p):
        return p, [p]
    tried = [os.path.join(clips_root, p), os.path.join(REPO, p)]
    for t in tried:
        if os.path.exists(t):
            return os.path.abspath(t), tried
    return os.path.abspath(tried[0]), tried


def check_view(where, src_w, src_h, a, b, ease, errors):
    """The animated 16:9 view must stay inside the source the whole time."""
    aspect = FULL[0] / FULL[1]
    w0, h0 = (src_h * aspect, src_h) if src_w / src_h > aspect else (src_w, src_w / aspect)
    for name, v in (("from", a), ("to", b)):
        if v[2] < 1.0 - 1e-6:
            errors.append(f"{where}: move/zoom {name} zoom {v[2]} is under 1 (1 = the whole frame)")
            return
    for i in range(21):
        p = i / 20
        e = ease_py(ease, p)
        z = a[2] * (b[2] / a[2]) ** e
        cx, cy = (a[0] + (b[0] - a[0]) * e) * src_w, (a[1] + (b[1] - a[1]) * e) * src_h
        w, h = w0 / z, h0 / z
        if cx - w / 2 < -0.5 or cy - h / 2 < -0.5 or cx + w / 2 > src_w + 0.5 or cy + h / 2 > src_h + 0.5:
            errors.append(f"{where}: at {p:.0%} of the move the view ({cx - w / 2:.0f}, {cy - h / 2:.0f}, "
                          f"{w:.0f} x {h:.0f} px) leaves the {src_w} x {src_h} source: zoom in more or move the "
                          f"center towards the middle")
            return


def master_of(clip, where):
    """A record.py recording's 4:4:4 master: <name>.video.mkv beside <name>.mp4, and the offset that turns an
    .mp4 time into a seek position in it (mp4_t0 - video_t0 from <name>.sync.json; checked frame by frame)."""
    stem = clip[:-4] if clip.lower().endswith(".mp4") else clip
    mkv, sync = stem + ".video.mkv", stem + ".sync.json"
    if not (os.path.exists(mkv) and os.path.exists(sync)):
        raise EditError(f"{where}: \"master\" needs {rel(mkv)} and {rel(sync)} beside the clip")
    js = json.load(open(sync, encoding="utf-8"))
    return mkv, float(js["mp4_t0"]) - float(js["video_t0"])


def ease_py(kind, p):
    return {"linear": p, "in": p * p, "out": 1 - (1 - p) ** 2,
            "inout": 0.5 - 0.5 * math.cos(math.pi * p)}[kind]


def view_of(shot, where):
    """(from, to, ease) as [cx, cy, zoom], or None for the whole frame."""
    if "move" in shot:
        m = shot["move"]
        try:
            a, b = [float(x) for x in m["from"]], [float(x) for x in m["to"]]
            assert len(a) == 3 and len(b) == 3
        except (KeyError, TypeError, ValueError, AssertionError):
            raise EditError(f'{where}: "move" needs "from" and "to" as [cx, cy, zoom]')
        ease = m.get("ease", "inout")
        if ease not in ("linear", "in", "out", "inout"):
            raise EditError(f'{where}: ease {ease!r}: use "inout", "in", "out" or "linear"')
        return a, b, ease
    if "zoom" in shot or "center" in shot:
        c = shot.get("center", [0.5, 0.5])
        v = [float(c[0]), float(c[1]), float(shot.get("zoom", 1.0))]
        return v, v, "linear"
    return None


def caption_sizes(c, size):
    """Every font size each kind sets, from caption.py (a quote's name: quote_sizes; the title's line is 84 px)."""
    import caption as cap
    k = c["kind"]
    if k == "quote":
        return cap.quote_sizes(size)
    if k == "title":
        return {"name": size, "line under the name": 84}
    return {"text": size}


def draw_caption(c, veil=None):
    """The caption as caption.py draws it: a transparent 1920 x 1080 RGBA image (veil=0 leaves the veil out)."""
    import caption as cap
    k = c["kind"]
    size = int(c.get("size", DEFAULT_SIZE[k]))
    v = float(c.get("veil", 0.0)) if veil is None else veil
    if k == "hook":
        return cap.hook(str(c["text"]), size=size, y_center=c.get("y"), veil=v, panel=bool(c.get("panel")),
                        veil_from=c.get("veil_from"), x_left=c.get("x"))
    if k == "quote":
        return cap.quote(c["speaker"], c["line"], size=size, max_w=int(c.get("max_w", 1500)))
    if k == "stamp":
        return cap.stamp(str(c["text"]), size=size, angle=float(c.get("angle", -8)))
    return cap.title(str(c.get("text", "Free on itch.io")), size=size, veil=v, y_top=c.get("y"),
                     veil_from=c.get("veil_from"))


def check_safe_area(c, where, errors):
    """What a caption draws (its solid part, not the soft shadow or the veil) must sit inside the title-safe
    area, 5% in from every edge, so no player crops it and a phone's player bar doesn't cover it."""
    import caption as cap
    try:
        img = draw_caption(c, veil=0.0)
    except (KeyError, ValueError, OSError):
        return                                          # check_caption reports what is wrong with it
    box = img.getchannel("A").point(lambda a: 255 if a >= 128 else 0).getbbox()
    if not box:
        return
    l, t, r, b = cap.SAFE[0], cap.SAFE[1], FULL[0] - cap.SAFE[0], FULL[1] - cap.SAFE[1]
    if box[0] < l or box[1] < t or box[2] > r or box[3] > b:
        errors.append(f"{where}: it draws x {box[0]} to {box[2]}, y {box[1]} to {box[3]}, outside the title-safe "
                      f"area (x {l} to {r}, y {t} to {b}: 5% in from each edge); move it (\"y\") or make it smaller")


def check_caption(c, where, grid, errors):
    import caption as cap
    k = c.get("kind")
    if k not in DEFAULT_SIZE:
        errors.append(f"{where}: kind {k!r}: use hook, quote, stamp or title")
        return
    size = int(c.get("size", DEFAULT_SIZE[k]))
    for what, px in caption_sizes(c, size).items():
        if px < MIN_PX:
            errors.append(f"{where}: the {what} would be set at {px} px, under the {MIN_PX} px minimum "
                          f"(raise \"size\")")
    a, b = c["_span"]
    if k == "quote":
        if c.get("speaker") not in SPEAKERS:
            errors.append(f"{where}: speaker {c.get('speaker')!r}: use the provider's name "
                          f"({', '.join(sorted(SPEAKERS))})")
        line = c.get("line", "")
        if not line.strip():
            errors.append(f"{where}: a quote needs its \"line\"")
        words = len(line.split())
        need = 2.5 + 0.3 * max(0, words - 8)
        if b - a < need - 0.5 / FPS:
            errors.append(f"{where}: a quote of {words} words must hold {need:.2f} s (2.5 s plus 0.3 s a word over "
                          f"eight); it holds {b - a:.2f} s ({grid.label(a)} to {grid.label(b)})")
        lines = cap.quote_lines(line, size, int(c.get("max_w", 1500)))
        if len(lines) > 2:
            errors.append(f"{where}: the quote wraps to {len(lines)} lines at {size} px; the style allows two "
                          f"(pick a shorter line, or raise \"max_w\" up to 1760)")
        if int(c.get("max_w", 1500)) > 1760:
            errors.append(f"{where}: max_w {c.get('max_w')} leaves no margin; keep it at 1760 or under")
    elif k == "hook":
        f = cap.font("Black", size)
        for line in str(c.get("text", "")).split("|"):
            try:
                width = sum(f.getlength(t) for t, _ in cap.runs(line)) + 2 * max(4, size // 14)
            except KeyError as e:
                errors.append(f"{where}: unknown colour {e} in {line!r} (use you, gold, red, openai, anthropic, "
                              f"spacexai, meta, white, quiet, amber)")
                continue
            if width > FULL[0] - 2 * cap.SAFE[0]:
                errors.append(f"{where}: the line {line!r} is {width:.0f} px wide at {size} px; it must fit in "
                              f"{FULL[0] - 2 * cap.SAFE[0]} px (break it with \"|\" or lower \"size\")")
    elif k == "stamp":
        f = cap.font("Black", size)
        if f.getlength(str(c.get("text", ""))) + 120 > FULL[0] - 2 * cap.SAFE[0]:
            errors.append(f"{where}: the stamp {c.get('text')!r} is too wide at {size} px")
    check_safe_area(c, where, errors)


def load(path, clips_root_override=None):
    """Read and check the edit list. Collects every problem, then raises one EditError that lists them all."""
    try:
        d = json.load(open(path, encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        raise EditError(f"can't read {path}: {e}")
    errors, warnings = [], []
    music = d.get("music") or {}
    try:
        grid = Grid(float(music["bpm"]), int(music.get("beats_per_bar", 4)), float(d.get("bar1_at", 0.0)))
    except (KeyError, ValueError, TypeError):
        raise EditError('the edit file needs "music": {"bpm": ..., "beats_per_bar": 4, ...}')
    clips_root = os.path.abspath(clips_root_override or os.path.join(REPO, d.get("clips_root", "Saved/ItchMedia")))
    section = assets_audio_section()

    def guard(where, fn):
        try:
            return fn()
        except EditError as e:
            errors.append(str(e))
            return None

    # shots, end to end
    shots, t = [], grid.bar1_at
    for i, s in enumerate(d.get("shots", [])):
        where = f"shot {i + 1}" + (f" ({s['clip']})" if "clip" in s else "")
        sp = guard(where, lambda: span(s, grid, where, start_default=t))
        if sp is None:
            continue
        a, b = sp
        if frame(a) > frame(t):
            errors.append(f"{where}: a gap of {(a - t):.3f} s before it ({grid.label(t)} to {grid.label(a)}): the "
                          f"shots must run end to end (fill it with a shot or {{\"black\": true}})")
        elif frame(a) < frame(t):
            errors.append(f"{where}: starts at {grid.label(a)} ({a:.3f} s), inside the shot before it, which ends "
                          f"at {grid.label(t)} ({t:.3f} s)")
        s = dict(s)
        s["_span"], s["_frames"] = (a, b), frame(b) - frame(a)
        s["_where"] = where
        n_sec = s["_frames"] / FPS
        s["_speed"] = float(s.get("speed", 1.0))
        if s["_speed"] <= 0:
            errors.append(f"{where}: speed must be above 0")
        for key in ("fade_in", "fade_out", "flash"):
            if key in s:
                v = guard(where, lambda: grid.dur(s[key], f"{where} {key}"))
                if v is not None and v > n_sec:
                    errors.append(f"{where}: {key} ({v:.2f} s) is longer than the shot ({n_sec:.2f} s)")
                s["_" + key] = v or 0.0
        if s.get("black") or "color" in s:
            s["_kind"] = "color"
            if "clip" in s:
                errors.append(f"{where}: a black shot has no clip")
        elif "clip" not in s:
            errors.append(f"{where}: needs \"clip\" (or \"black\": true)")
            s["_kind"] = "missing"
        else:
            p, tried = resolve(s["clip"], clips_root)
            s["_path"] = p
            if not os.path.exists(p):
                errors.append(f"{where}: clip not found; looked for " + " and ".join(rel(x) for x in tried))
                s["_kind"] = "missing"
            else:
                still = os.path.splitext(p)[1].lower() in STILLS
                s["_kind"] = "still" if still else "video"
                info = guard(where, lambda: probe(p))
                if info:
                    v = stream(info, "video")
                    if v is None:
                        errors.append(f"{where}: {rel(p)} has no picture")
                    else:
                        s["_src_wh"] = (int(v["width"]), int(v["height"]))
                    if not still:
                        need = float(s.get("in", 0)) + n_sec * s["_speed"]
                        have = duration(info)
                        if need > have + 0.5 / FPS:
                            errors.append(f"{where}: runs past the end of its clip: in {float(s.get('in', 0)):.2f} s "
                                          f"+ {n_sec:.2f} s x speed {s['_speed']:g} = {need:.2f} s, but the clip is "
                                          f"{have:.2f} s long")
                        if float(s.get("in", 0)) < 0:
                            errors.append(f"{where}: \"in\" is negative")
                    if s.get("game_audio") is not None and not s.get("placeholder"):
                        if still or stream(info, "audio") is None:
                            errors.append(f"{where}: game_audio is set, but {rel(p)} has no sound")
                    view = guard(where, lambda: view_of(s, where))
                    if view and "_src_wh" in s:
                        check_view(where, *s["_src_wh"], *view, errors)
                    s["_view"] = view
                    if s.get("master"):
                        m = guard(where, lambda: master_of(p, where))
                        if m:
                            s["_master"] = m
        shots.append(s)
        t = b
    if not shots:
        errors.append("the edit file has no shots")
    end = t
    if "length" in d:
        want = grid.pos(d["length"], "length")
        if frame(want) != frame(end):
            errors.append(f"\"length\" is {grid.label(want)} ({want:.3f} s), but the shots end at "
                          f"{grid.label(end)} ({end:.3f} s)")
    total = frame(end) / FPS
    if not LENGTH_RANGE[0] <= total <= LENGTH_RANGE[1]:
        warnings.append(f"the cut is {total:.2f} s long; the trailer must be {LENGTH_RANGE[0]:g} to "
                        f"{LENGTH_RANGE[1]:g} s (--check fails it)")

    # music
    mfile = music.get("file", "")
    mpath, _ = resolve(mfile, REPO) if mfile else ("", [])
    mdur = 0.0
    if not mfile or not os.path.exists(mpath):
        errors.append(f"music: file not found: {mfile!r}")
    else:
        mdur = duration(probe(mpath))
        if not listed_in_assets(mpath, section):
            errors.append(f"music: {os.path.basename(mpath)} is not listed in Docs/Assets.md's Audio section")
    beat0 = float(music.get("beat0", 0.0))
    segs = []
    prev_end = None
    for j, g in enumerate(music.get("segments") or [{"at": "1", "src": music.get("first_downbeat", 0.0)}]):
        where = f"music segment {j + 1}"
        try:
            a = grid.pos(g.get("at", "1"), where)
            if "src_beat" in g:
                src = beat0 + float(g["src_beat"]) * grid.beat
            else:
                src = float(g.get("src", music.get("first_downbeat", 0.0)))
            if "until" in g or "len" in g:
                _, b = span(g, grid, where, start_default=a)
            else:
                b = min(end, a + (mdur - src))
            fo = grid.dur(g["fade_out"], where) if "fade_out" in g else 0.0
        except EditError as e:
            errors.append(str(e))
            continue
        if src < -1e-6 or (mdur and src + (b - a) > mdur + 0.02):
            errors.append(f"{where}: plays source {src:.3f} to {src + b - a:.3f} s, outside the music file "
                          f"(0 to {mdur:.2f} s)")
        if prev_end is not None and a < prev_end - 1e-6:
            errors.append(f"{where}: starts at {grid.label(a)}, before the segment before it ends "
                          f"({grid.label(prev_end)})")
        if b > end + 1e-6:
            errors.append(f"{where}: runs to {grid.label(b)}, past the end of the cut ({grid.label(end)})")
        prev_end = b
        segs.append({"at": a, "until": b, "src": src, "fade_out": fo, "fade_in": float(g.get("fade_in", 0.0)),
                     "where": where})

    # captions
    caps = []
    stand_ins = [s for s in shots if s.get("placeholder")]
    if stand_ins:
        warnings.append(f"{len(stand_ins)} of the {len(shots)} shots are placeholders (their game_audio and duck "
                        f"are ignored): " + ", ".join(f"{grid.label(s['_span'][0])} {s.get('clip')}"
                                                       for s in stand_ins))
    for j, c in enumerate(d.get("captions", [])):
        where = f"caption {j + 1} ({c.get('kind')}: {str(c.get('text') or c.get('line') or '')[:40]!r})"
        sp = guard(where, lambda: span(c, grid, where))
        if sp is None:
            continue
        c = dict(c)
        c["_span"] = sp
        if sp[0] < grid.bar1_at - 1e-6 or frame(sp[1]) > frame(end):
            errors.append(f"{where}: runs {grid.label(sp[0])} to {grid.label(sp[1])}, outside the cut "
                          f"(1 to {grid.label(end)})")
        check_caption(c, where, grid, errors)
        for key, default in (("in_s", None), ("out_s", 0.1)):
            if key in c:
                c["_" + key] = guard(where, lambda: grid.dur(c[key], where))
        if "[" in str(c.get("text", "")) + str(c.get("line", "")):
            warnings.append(f"{where}: still holds [placeholder] text")
        caps.append(c)

    # one-shot sounds
    sounds = []
    for j, s in enumerate(d.get("sounds", [])):
        where = f"sound {j + 1} ({s.get('file')})"
        p, tried = resolve(s.get("file", ""), REPO)
        if not os.path.exists(p):
            errors.append(f"{where}: file not found")
            continue
        if not listed_in_assets(p, section):
            errors.append(f"{where}: {os.path.basename(p)} is not listed in Docs/Assets.md's Audio section; the "
                          f"trailer may use only the sounds listed there")
        try:
            a = grid.pos(s.get("at", "1"), where)
            ln = grid.dur(s["len"], where) if "len" in s else None
            fo = grid.dur(s["fade_out"], where) if "fade_out" in s else 0.0
            fi = grid.dur(s["fade_in"], where) if "fade_in" in s else 0.0
        except EditError as e:
            errors.append(str(e))
            continue
        if a >= end:
            errors.append(f"{where}: starts at {grid.label(a)}, after the cut ends")
        sounds.append({"path": p, "at": a, "len": ln, "in": float(s.get("in", 0.0)),
                       "gain_db": float(s.get("gain_db", 0.0)), "fade_out": fo, "fade_in": fi,
                       "duck": float(s.get("duck", 0.0)), "where": where})

    if errors:
        raise EditError(f"{len(errors)} problem(s) in {rel(os.path.abspath(path))}:\n  - " + "\n  - ".join(errors))
    return {"grid": grid, "shots": shots, "captions": caps, "sounds": sounds, "end": end,
            "music": {"path": mpath, "gain_db": float(music.get("gain_db", 0.0)), "segments": segs,
                      "duck": music.get("duck", {}), "dur": mdur},
            "audio": d.get("audio", {}), "video": d.get("video", {}), "warnings": warnings, "file": path}


def print_timeline(e):
    g = e["grid"]
    print(f"timeline: {g.bpm:g} BPM, {g.bpb}/4, bar {g.bar:.4f} s; ends at {g.label(e['end'])} = "
          f"{frame(e['end']) / FPS:.3f} s ({frame(e['end'])} frames)")
    print("\n  #  from    to      seconds          frames  clip")
    for i, s in enumerate(e["shots"]):
        a, b = s["_span"]
        what = s.get("clip") or ("black" if s.get("black") else s.get("color"))
        extra = []
        if "in" in s:
            extra.append(f"in {float(s['in']):.2f}")
        if s["_speed"] != 1:
            extra.append(f"x{s['_speed']:g}")
        if s.get("move"):
            extra.append("move")
        if s.get("game_audio") is not None:
            extra.append(f"sound {s['game_audio']:+g} dB")
        if s.get("duck"):
            extra.append(f"duck {s['duck']} dB")
        print(f"{i + 1:3d}  {g.label(a):7s} {g.label(b):7s} {a:6.3f}-{b:6.3f}  {s['_frames']:5d}  {what}"
              + (f"  ({', '.join(extra)})" if extra else ""))
    print("\n     from    to      caption")
    for c in e["captions"]:
        a, b = c["_span"]
        txt = c.get("line") or c.get("text") or ""
        who = f"{c.get('speaker')}: " if c["kind"] == "quote" else ""
        print(f"     {g.label(a):7s} {g.label(b):7s} {c['kind']:6s} {who}{txt}")
    print("\n     from    to      music (source seconds)")
    for m in e["music"]["segments"]:
        print(f"     {g.label(m['at']):7s} {g.label(m['until']):7s} {m['src']:.3f}-{m['src'] + m['until'] - m['at']:.3f}"
              + (f", fades out over the last {m['fade_out']:.2f} s" if m["fade_out"] else ""))
    for s in e["sounds"]:
        print(f"     {g.label(s['at']):7s}         sound {rel(s['path'])} {s['gain_db']:+g} dB")
    for w in e["warnings"]:
        print(f"WARNING: {w}")


# ---------------------------------------------------------------- rendering

def even(x):
    return max(2, int(round(x / 2)) * 2)


def geometry(s, out_wh, draft):
    """Filters that turn the source into out_wh: cover-fit, or the (animated) 16:9 view through perspective."""
    ow, oh = out_wh
    view = s.get("_view")
    sw, sh = s.get("_src_wh", out_wh)
    if not view:
        if (sw, sh) == (ow, oh):
            return []
        return [f"scale={ow}:{oh}:force_original_aspect_ratio=increase:flags=lanczos", f"crop={ow}:{oh}"]
    a, b, ease = view
    aspect = FULL[0] / FULL[1]
    w0, h0 = (sh * aspect, sh) if sw / sh > aspect else (sw, sw / aspect)
    sup = 2 if (s["_kind"] == "still" and not draft) else 1
    k = sup * ow / w0
    pw, ph = even(sw * k), even(sh * k)
    kx, ky = pw / sw, ph / sh
    n1 = max(1, s["_frames"] - 1)
    p = f"clip(in/{n1},0,1)"
    e = {"linear": p, "in": f"({p}*{p})", "out": f"(1-(1-{p})*(1-{p}))", "inout": f"(0.5-0.5*cos(PI*{p}))"}[ease]
    moving = a != b
    if moving:
        z = f"({a[2]!r}*pow({b[2] / a[2]!r},{e}))"
        cx = f"({a[0] * sw * kx!r}+{(b[0] - a[0]) * sw * kx!r}*{e})"
        cy = f"({a[1] * sh * ky!r}+{(b[1] - a[1]) * sh * ky!r}*{e})"
    else:
        z, cx, cy = repr(a[2]), repr(a[0] * sw * kx), repr(a[1] * sh * ky)
    hw, hh = f"({w0 * kx / 2!r}/{z})", f"({h0 * ky / 2!r}/{z})"
    x0, x1, y0, y1 = f"{cx}-{hw}", f"{cx}+{hw}", f"{cy}-{hh}", f"{cy}+{hh}"
    persp = (f"perspective=x0='{x0}':y0='{y0}':x1='{x1}':y1='{y0}':x2='{x0}':y2='{y1}':x3='{x1}':y3='{y1}'"
             f":interpolation={'linear' if draft else 'cubic'}:sense=source:eval={'frame' if moving else 'init'}")
    return [f"scale={pw}:{ph}:flags=lanczos", persp, f"scale={ow}:{oh}:flags=lanczos"]


def shot_key(s, mode):
    keep = {k: v for k, v in s.items() if not k.startswith("_")}
    st = os.stat(s["_master"][0] if s.get("_master") else s["_path"]) if s.get("_path") else None
    code = inspect.getsource(render_shot) + inspect.getsource(geometry)     # re-render when the shot code changes
    blob = json.dumps([VERSION, mode, keep, s["_frames"], st and [st.st_size, st.st_mtime], code],
                      sort_keys=True, default=str)
    return hashlib.sha1(blob.encode()).hexdigest()


def render_shot(i, s, work, mode, out_wh):
    """One ffmpeg run: exactly N frames of picture and N x 800 samples of sound."""
    draft = mode == "draft"
    n = s["_frames"]
    secs = n / FPS
    base = os.path.join(work, "shots", f"{i + 1:03d}")
    out_v, out_a, out_k = base + ".mp4", base + ".wav", base + ".key"
    key = shot_key(s, mode)
    if os.path.exists(out_v) and os.path.exists(out_a) and os.path.exists(out_k) and open(out_k).read() == key:
        return out_v, out_a, False
    ff = [tool("ffmpeg"), "-y", "-v", "error", "-nostdin"]
    speed = s["_speed"]
    a_skip = 0.0
    if s["_kind"] == "color":
        col = s.get("color", "#000000").lstrip("#")
        ff += ["-f", "lavfi", "-t", f"{secs + 0.2:.4f}", "-i", f"color=c=0x{col}:s={out_wh[0]}x{out_wh[1]}:r={FPS}"]
    elif s["_kind"] == "still":
        ff += ["-loop", "1", "-framerate", str(FPS), "-t", f"{secs + 0.2:.4f}", "-i", s["_path"]]
    else:
        # "in" snaps to the nearest frame, and the seek lands half a frame before it: ffmpeg drops every frame
        # stamped before the seek point, so "in": 0.4167 (frame 25 is at 0.41667) used to start on frame 26.
        f_in = round(float(s.get("in", 0)) * FPS)
        ss = max(0.0, (f_in - 0.5) / FPS)
        a_skip = f_in / FPS - ss                    # the sound starts at that frame too
        dur = f"{secs * speed + 0.25 + a_skip:.4f}"
        if s.get("_master"):                        # the picture from the 4:4:4 master, the sound from the clip
            mkv, off = s["_master"]
            ff += ["-ss", f"{f_in / FPS + off - 0.5 / FPS:.5f}", "-t", dur, "-i", mkv]
        else:
            ff += ["-ss", f"{ss:.5f}", "-t", dur, "-i", s["_path"]]
    has_sound = s.get("game_audio") is not None and s["_kind"] == "video" and not s.get("placeholder")
    if has_sound and s.get("_master"):
        ff += ["-ss", f"{ss:.5f}", "-t", f"{secs * speed + 0.25 + a_skip:.4f}", "-vn", "-i", s["_path"]]
    elif not has_sound:
        ff += ["-f", "lavfi", "-t", f"{secs + 0.2:.4f}", "-i", f"anullsrc=r={SR}:cl=stereo"]
    v = [f"setpts=(PTS-STARTPTS)/{speed!r}" if speed != 1 else "setpts=PTS-STARTPTS", f"fps={FPS}"]
    v += geometry(s, out_wh, draft)
    if s.get("_flash"):
        v.append(f"fade=t=in:st=0:d={s['_flash']:.4f}:color=white")
    if s.get("_fade_in"):
        v.append(f"fade=t=in:st=0:d={s['_fade_in']:.4f}")
    if s.get("_fade_out"):
        v.append(f"fade=t=out:st={secs - s['_fade_out']:.4f}:d={s['_fade_out']:.4f}")
    # Every shot leaves as BT.709 4:2:0 at TV range, whatever its source: the 4:4:4 masters are GBR and the
    # plates BT.709, and a joined stream whose colour tags change between shots made the final encode
    # reconfigure its caption graph mid-way and hang.
    v += [f"scale=out_color_matrix=bt709:out_range=tv", "format=yuv420p", "tpad=stop_mode=clone:stop_duration=1"]
    if has_sound:
        a = ([f"atrim=start={a_skip:.6f}"] if a_skip > 0 else []) + ["asetpts=PTS-STARTPTS"]
        if speed != 1:
            a.append(f"atempo={speed!r}")
        fi, fo = max(0.005, s.get("_fade_in", 0.0)), max(0.005, s.get("_fade_out", 0.0))
        a += [f"aresample={SR}", "aformat=sample_fmts=flt:channel_layouts=stereo",
              f"volume={float(s['game_audio'])!r}dB", f"afade=t=in:st=0:d={fi:.4f}",
              f"afade=t=out:st={secs - fo:.4f}:d={fo:.4f}"]
        src_a = "[1:a]" if s.get("_master") else "[0:a]"
    else:
        a, src_a = ["aformat=sample_fmts=flt:channel_layouts=stereo"], "[1:a]"
    a += ["apad", f"atrim=end_sample={n * SPF}"]
    graph = f"[0:v]{','.join(v)}[v];{src_a}{','.join(a)}[a]"
    crf, preset = ("28", "ultrafast") if draft else ("12", "veryfast")
    ff += ["-filter_complex", graph,
           "-map", "[v]", "-frames:v", str(n), "-c:v", "libx264", "-preset", preset, "-crf", crf, "-bf", "0",
           "-g", str(FPS), "-pix_fmt", "yuv420p", "-r", str(FPS), *BT709, "-an", out_v,
           "-map", "[a]", "-c:a", "pcm_f32le", "-ar", str(SR), "-vn", out_a]
    run(ff, s["_where"])
    open(out_k, "w").write(key)
    return out_v, out_a, True


def concat(paths, out, what):
    lst = out + ".txt"
    with open(lst, "w", encoding="utf-8") as f:
        for p in paths:
            f.write("file '" + p.replace("\\", "/").replace("'", r"'\''") + "'\n")
    run([tool("ffmpeg"), "-y", "-v", "error", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], what)


def render_captions(e, work, scale):
    from PIL import Image
    outdir = os.path.join(work, "captions")
    os.makedirs(outdir, exist_ok=True)
    out = []
    for j, c in enumerate(e["captions"]):
        k = c["kind"]
        img = draw_caption(c)
        box = img.getchannel("A").getbbox() or (0, 0, 2, 2)
        img = img.crop(box)
        x, y = box[0], box[1]
        if scale != 1:
            img = img.resize((max(2, round(img.width * scale)), max(2, round(img.height * scale))), Image.LANCZOS)
            x, y = round(x * scale), round(y * scale)
        p = os.path.join(outdir, f"{j + 1:02d}_{k}.png")
        img.save(p)
        out.append({"path": p, "x": x, "y": y, "w": img.width, "h": img.height, "c": c})
    return out


def duck_expr(e):
    """The music's gain over time, as an ffmpeg expression: dips under shots and sounds that ask for it."""
    d = e["music"]["duck"]
    att, rel_ = float(d.get("attack", 0.12)), float(d.get("release", 0.35))
    wins = [(s["_span"][0], s["_span"][1], float(s["duck"])) for s in e["shots"]
            if s.get("duck") and not s.get("placeholder")]
    for s in e["sounds"]:
        if s["duck"]:
            ln = s["len"] if s["len"] is not None else duration(probe(s["path"])) - s["in"]
            wins.append((s["at"], s["at"] + ln, s["duck"]))
    if not wins:
        return None
    terms = [f"{db!r}*clip(min((t-{a - att:.4f})/{att:.4f},({b + rel_:.4f}-t)/{rel_:.4f}),0,1)" for a, b, db in wins]
    expr = terms[0]
    for t in terms[1:]:
        expr = f"max({expr},{t})"
    return f"pow(10,-({expr})/20)"


def mix_audio(e, work, game_wav):
    """Music segments, the game sound and the one-shots, summed; the music ducked; faded at the end."""
    total = frame(e["end"]) / FPS
    nsamp = frame(e["end"]) * SPF
    m = e["music"]
    segs = m["segments"]
    ff = [tool("ffmpeg"), "-y", "-v", "error", "-nostdin", "-i", game_wav, "-i", m["path"]]
    for s in e["sounds"]:
        ff += ["-i", s["path"]]
    parts = [f"[1:a]aresample={SR},aformat=sample_fmts=flt:channel_layouts=stereo,asplit={len(segs)}"
             + "".join(f"[ms{j}]" for j in range(len(segs)))]
    pre_join, tail_join = 0.02, 0.08
    for j, g in enumerate(segs):
        pre = min(pre_join, g["at"], g["src"]) if j > 0 else 0.0
        last = j == len(segs) - 1
        nxt_at = segs[j + 1]["at"] if not last else None
        tail = 0.0 if (g["fade_out"] or last or (nxt_at is not None and nxt_at > g["until"] + 1e-6)) else tail_join
        tail = min(tail, max(0.0, m["dur"] - (g["src"] + g["until"] - g["at"])))
        s0, s1 = g["src"] - pre, g["src"] + (g["until"] - g["at"]) + tail
        ln = s1 - s0
        chain = [f"atrim=start={s0:.5f}:end={s1:.5f}", "asetpts=PTS-STARTPTS",
                 f"afade=t=in:st=0:d={max(pre, g['fade_in'], 0.005):.4f}"]
        fo = g["fade_out"] if g["fade_out"] else tail
        if fo > 0:
            chain.append(f"afade=t=out:st={ln - fo:.5f}:d={fo:.5f}")
        delay = int(round((g["at"] - pre) * SR))
        chain.append(f"adelay=delays={delay}S:all=1")
        parts.append(f"[ms{j}]{','.join(chain)}[m{j}]")
    parts.append("".join(f"[m{j}]" for j in range(len(segs)))
                 + f"amix=inputs={len(segs)}:normalize=0:duration=longest,volume={m['gain_db']!r}dB,"
                 + "asetnsamples=n=240" + (f",volume='{duck_expr(e)}':eval=frame" if duck_expr(e) else "")
                 + f",apad=whole_len={nsamp},atrim=end_sample={nsamp}[music]")
    parts.append("[music]asplit=2[music1][musicout]")
    ins = ["[music1]", "[game]"]
    parts.append(f"[0:a]aformat=sample_fmts=flt:channel_layouts=stereo,alimiter=limit=0.708:level=false[game]")
    for k, s in enumerate(e["sounds"]):
        chain = [f"aresample={SR}", "aformat=sample_fmts=flt:channel_layouts=stereo"]
        end_s = s["in"] + s["len"] if s["len"] is not None else None
        chain.append(f"atrim=start={s['in']:.4f}" + (f":end={end_s:.4f}" if end_s else ""))
        chain += ["asetpts=PTS-STARTPTS", f"volume={s['gain_db']!r}dB"]
        if s["fade_in"]:
            chain.append(f"afade=t=in:st=0:d={s['fade_in']:.4f}")
        if s["fade_out"]:
            ln = (s["len"] if s["len"] is not None else duration(probe(s["path"])) - s["in"])
            ln = min(ln, total - s["at"])
            chain.append(f"afade=t=out:st={max(0.0, ln - s['fade_out']):.4f}:d={s['fade_out']:.4f}")
        chain.append(f"adelay=delays={int(round(s['at'] * SR))}S:all=1")
        parts.append(f"[{k + 2}:a]{','.join(chain)}[s{k}]")
        ins.append(f"[s{k}]")
    fo = float(e["audio"].get("fade_out", 1.5))
    parts.append("".join(ins) + f"amix=inputs={len(ins)}:normalize=0:duration=longest,"
                 f"apad=whole_len={nsamp},atrim=end_sample={nsamp}"
                 + (f",afade=t=out:st={total - fo:.4f}:d={fo:.4f}" if fo > 0 else "") + "[mix]")
    raw = os.path.join(work, "mix_raw.wav")
    music_wav = os.path.join(work, "music.wav")
    ff += ["-filter_complex", ";".join(parts),
           "-map", "[mix]", "-c:a", "pcm_f32le", raw, "-map", "[musicout]", "-c:a", "pcm_f32le", music_wav]
    run(ff, "the audio mix")
    return raw, music_wav


def loudnorm_measure(path, target, tp, lra=11):
    err = run([tool("ffmpeg"), "-v", "info", "-nostdin", "-i", path, "-af",
               f"loudnorm=I={target}:TP={tp}:LRA={lra}:print_format=json", "-f", "null", "-"], "loudness measure")
    js = err[err.rfind("{"): err.rfind("}") + 1]
    return json.loads(js)


def ebur128(path):
    err = run([tool("ffmpeg"), "-v", "info", "-nostdin", "-i", path, "-af", "ebur128=peak=true", "-f", "null", "-"],
              "ebur128")
    summ = err[err.rfind("Summary:"):]
    i = float(re.search(r"I:\s+(-?[\d.]+) LUFS", summ).group(1))
    lra = float(re.search(r"LRA:\s+(-?[\d.]+) LU", summ).group(1))
    peak = re.search(r"Peak:\s+(-?[\d.]+|-inf) dBFS", summ).group(1)
    return i, float(peak), lra


def master(e, work, raw):
    """Hit the loudness target with a fixed gain: a true-peak limiter first if the gain needs it, then loudnorm
    (two passes, linear) so nothing pumps."""
    target = float(e["audio"].get("loudness", -14.0))
    tp = float(e["audio"].get("true_peak", -1.0))
    m1 = loudnorm_measure(raw, target, tp)
    gain = target - float(m1["input_i"])
    src = raw
    if float(m1["input_tp"]) + gain > tp - 0.3:
        ceiling = tp - 0.5 - gain                       # in the pre-gain mix, dBFS
        lim = os.path.join(work, "mix_limited.wav")
        lin = min(1.0, max(0.0625, 10 ** (ceiling / 20)))
        run([tool("ffmpeg"), "-y", "-v", "error", "-nostdin", "-i", raw, "-af",
             f"aresample={SR * 4},alimiter=limit={lin:.5f}:attack=1:release=60:level=false,aresample={SR}",
             "-c:a", "pcm_f32le", lim], "the true-peak limiter")
        src = lim
        m1 = loudnorm_measure(src, target, tp)
    out = os.path.join(work, "mix.wav")
    err = run([tool("ffmpeg"), "-y", "-v", "info", "-nostdin", "-i", src, "-af",
               f"loudnorm=I={target}:TP={tp}:LRA=20:measured_I={m1['input_i']}:measured_TP={m1['input_tp']}"
               f":measured_LRA={m1['input_lra']}:measured_thresh={m1['input_thresh']}"
               f":offset={m1['target_offset']}:linear=true:print_format=json,aresample={SR}",
               "-c:a", "pcm_f32le", out], "loudnorm")
    js = json.loads(err[err.rfind("{"): err.rfind("}") + 1])
    if js.get("normalization_type") != "linear":
        print(f"WARNING: loudnorm fell back to {js.get('normalization_type')} mode")
    return out


def encode(e, work, picture, mix, caps, out, mode):
    draft = mode == "draft"
    n = frame(e["end"])
    vid = e["video"]
    ff = [tool("ffmpeg"), "-y", "-v", "error", "-nostdin", "-i", picture, "-i", mix]
    parts, last = [], "[0:v]"
    for j, c in enumerate(caps):
        a, b = c["c"]["_span"]
        a, b = frame(a) / FPS, frame(b) / FPS
        # Every caption stream runs from 0 s, in step with the picture, and shows only from a to b. A stream that
        # starts late (setpts to a) made ffmpeg 9 queue its frames until the picture got there: with a 24 s gap
        # between captions the final encode stalled, holding a gigabyte.
        ff += ["-loop", "1", "-framerate", str(FPS), "-t", f"{b:.4f}", "-i", c["path"]]
        kind = c["c"]["kind"]
        how_in = c["c"].get("in", "fade" if kind == "quote" else "pop")
        din = c["c"].get("_in_s") or (0.15 if how_in == "pop" else 0.12)
        how_out = c["c"].get("out", "fade")
        dout = c["c"].get("_out_s") or 0.1
        ch = ["format=rgba"]
        if how_in == "pop":
            ps = float(c["c"].get("pop", POP_SCALE[kind]))
            sc = f"(1+{ps - 1:.4f}*pow(min(1,max(0,1-(t-{a:.4f})/{din:.4f})),3))"
            ch.append(f"scale=w='max(2,2*trunc(iw*{sc}/2))':h='max(2,2*trunc(ih*{sc}/2))':eval=frame")
        if how_in in ("pop", "fade"):
            ch.append(f"fade=t=in:st={a:.4f}:d={din:.4f}:alpha=1")
        if how_out == "fade":
            ch.append(f"fade=t=out:st={max(a, b - dout):.4f}:d={dout:.4f}:alpha=1")
        ch += ["scale=out_color_matrix=bt709:out_range=tv", "format=yuva420p"]     # the picture's colours
        parts.append(f"[{j + 2}:v]{','.join(ch)}[c{j}]")
        cx, cy = c["x"] + c["w"] / 2, c["y"] + c["h"] / 2
        parts.append(f"{last}[c{j}]overlay=x='{cx:.1f}-w/2':y='{cy:.1f}-h/2':eval=frame:eof_action=pass"
                     f":enable='between(t,{a:.4f},{b - 0.5 / FPS:.4f})'[v{j}]")
        last = f"[v{j}]"
    if parts:
        ff += ["-filter_complex", ";".join(parts), "-map", last]
    else:
        ff += ["-map", "0:v"]
    ff += ["-map", "1:a", "-frames:v", str(n), "-c:v", "libx264", "-pix_fmt", "yuv420p", "-r", str(FPS), *BT709]
    if draft:
        ff += ["-preset", "ultrafast", "-crf", "30"]
    else:
        ff += ["-profile:v", "high", "-preset", str(vid.get("preset", "slow")), "-crf", str(vid.get("crf", 18)),
               "-maxrate", str(vid.get("maxrate", "12M")), "-bufsize", str(vid.get("bufsize", "24M")),
               "-g", str(FPS * 2), "-bf", "2"]
    ff += ["-c:a", "aac", "-b:a", str(vid.get("audio_bitrate", "256k")), "-ar", str(SR), "-ac", "2",
           "-movflags", "+faststart", out]
    run(ff, "the final encode")


def render(e, out, work, mode):
    out_wh = FULL if mode == "full" else (FULL[0] // 2, FULL[1] // 2)
    work = os.path.join(work, mode)
    os.makedirs(os.path.join(work, "shots"), exist_ok=True)
    vids, wavs, fresh = [], [], 0
    for i, s in enumerate(e["shots"]):
        v, a, new = render_shot(i, s, work, mode, out_wh)
        vids.append(v)
        wavs.append(a)
        fresh += new
        print(f"  shot {i + 1:2d}/{len(e['shots'])} {'rendered' if new else 'cached  '} {s.get('clip', 'black')}")
    picture, game = os.path.join(work, "picture.mp4"), os.path.join(work, "game.wav")
    concat(vids, picture, "joining the shots")
    concat(wavs, game, "joining the shots' sound")
    n = int(subprocess.run([tool("ffprobe"), "-v", "error", "-count_packets", "-select_streams", "v:0", "-show_entries",
                            "stream=nb_read_packets", "-of", "csv=p=0", picture],
                           capture_output=True, text=True).stdout.strip() or 0)
    if n != frame(e["end"]):
        raise EditError(f"the joined picture has {n} frames, expected {frame(e['end'])}")
    print(f"  joined {len(vids)} shots: {n} frames ({fresh} rendered, {len(vids) - fresh} from the cache)")
    caps = render_captions(e, work, 1.0 if mode == "full" else 0.5)
    print(f"  drew {len(caps)} captions with caption.py")
    raw, music_wav = mix_audio(e, work, game)
    mix = master(e, work, raw)
    print("  mixed and mastered the sound")
    os.makedirs(os.path.dirname(os.path.abspath(out)) or ".", exist_ok=True)
    encode(e, work, picture, mix, caps, out, mode)
    print(f"wrote {out}")
    return work, music_wav


# ---------------------------------------------------------------- check

def pull_frames(video, frames, fdir):
    """Exact frames (by number) from a video in one ffmpeg pass; returns {frame: png path}."""
    if os.path.isdir(fdir):
        shutil.rmtree(fdir)
    os.makedirs(fdir)
    uniq = sorted(set(n for n in frames if n >= 0))
    sel = "+".join(f"eq(n\\,{n})" for n in uniq)
    run([tool("ffmpeg"), "-y", "-v", "error", "-nostdin", "-i", video, "-vf", f"select='{sel}'",
         "-fps_mode", "passthrough", os.path.join(fdir, "g%04d.png")], "pulling frames")
    got = sorted(f for f in os.listdir(fdir) if f.startswith("g"))
    return {n: os.path.join(fdir, f) for n, f in zip(uniq, got)}


def tile_sheet(tiles, tile_w, cols, path, label_px=18):
    """tiles: [(png path or None, label)]; a grid of them, each tile_w wide (16:9), a label under each."""
    from PIL import Image, ImageDraw
    import caption as cap
    tile_h = round(tile_w * 9 / 16)
    lab = label_px + 10
    rows = max(1, math.ceil(len(tiles) / cols))
    img = Image.new("RGB", (cols * (tile_w + 8) + 8, rows * (tile_h + lab + 8) + 8), (40, 40, 44))
    d = ImageDraw.Draw(img)
    lf = cap.font("Bold", label_px)
    for k, (p, label) in enumerate(tiles):
        x, y = 8 + (k % cols) * (tile_w + 8), 8 + (k // cols) * (tile_h + lab + 8)
        if p:
            img.paste(Image.open(p).convert("RGB").resize((tile_w, tile_h), Image.LANCZOS), (x, y))
        d.text((x, y + tile_h + 4), label, font=lf, fill=(230, 230, 230))
    img.save(path)


def look_sheets(e, out, cdir):
    """The frames a cut is judged on: the last and first frame at every planned cut (cuts.png, 400 px a frame),
    and the middle of every caption at 640 px wide, a small player's width (captions.png)."""
    g = e["grid"]
    cut_frames = [frame(s["_span"][0]) for s in e["shots"][1:]]
    cap_frames = [(frame(c["_span"][0]) + frame(c["_span"][1])) // 2 for c in e["captions"]]
    mid_frames = [(frame(s["_span"][0]) + frame(s["_span"][1])) // 2 for s in e["shots"]]
    got = pull_frames(out, [n - 1 for n in cut_frames] + cut_frames + cap_frames + mid_frames,
                      os.path.join(cdir, "look"))
    tiles = []
    for s, n in zip(e["shots"], mid_frames):
        name = os.path.splitext(os.path.basename(s.get("clip") or "black"))[0][:16]
        tiles.append((got.get(n), f"{g.label(n / FPS)} {name}" + (f" @{float(s['in']):.2f}" if "in" in s else "")))
    shots_path = os.path.join(cdir, "shots.png")
    tile_sheet(tiles, 640, 3, shots_path, 20)
    print(f"  every shot at its middle, 640 px wide (a bubble's words must read here): {rel(shots_path)}")
    tiles = []
    for i, n in enumerate(cut_frames):
        a, b = e["shots"][i], e["shots"][i + 1]
        name = lambda s: os.path.splitext(os.path.basename(s.get("clip") or "black"))[0][:22]
        tiles.append((got.get(n - 1), f"{g.label(n / FPS)} out: {name(a)}"))
        tiles.append((got.get(n), f"in: {name(b)}"))
    cuts_path = os.path.join(cdir, "cuts.png")
    tile_sheet(tiles, 400, 4, cuts_path)
    tiles = []
    for c, n in zip(e["captions"], cap_frames):
        txt = re.sub(r"\{\w+:|\}", "", c.get("line") or c.get("text") or "").replace("|", " ")
        tiles.append((got.get(n), f"{g.label(n / FPS)} {c['kind']}: {txt[:44]}"))
    caps_path = os.path.join(cdir, "captions.png")
    tile_sheet(tiles, 640, 3, caps_path, 20)
    print(f"  every cut, its last and first frame: {rel(cuts_path)}")
    print(f"  every caption at its middle, 640 px wide: {rel(caps_path)}")


def decode_pcm(path, sr=SR, ch=2):
    from array import array
    raw = subprocess.run([tool("ffmpeg"), "-v", "error", "-i", path, "-ac", str(ch), "-ar", str(sr), "-f", "f32le", "-"],
                         capture_output=True, check=True).stdout
    a = array("f")
    a.frombytes(raw[: len(raw) // 4 * 4])
    if sys.byteorder != "little":
        a.byteswap()
    return [a[c::ch] for c in range(ch)]


def music_joins(e, music_wav, out, env, av):
    """At every join of two music segments: is there a click (the biggest sample step and second difference in
    the blend, against the biggest in the second around it), does the level jump (RMS just before and after,
    on the music alone and in the finished file), and do the beats after it stay on the trailer's grid."""
    import trailer_beats as tb
    g = e["grid"]
    segs = e["music"]["segments"]
    joins = [segs[j + 1]["at"] for j in range(len(segs) - 1) if abs(segs[j + 1]["at"] - segs[j]["until"]) < 1e-3]
    if not joins:
        return
    music, final = decode_pcm(music_wav), decode_pcm(out)

    def win(chs, t0, t1):
        i0, i1 = max(0, int(t0 * SR)), min(len(chs[0]), int(t1 * SR))
        return [c[i0:i1] for c in chs]

    def rms_db(chs, t0, t1):
        w = win(chs, t0, t1)
        n = sum(len(c) for c in w)
        return 10 * math.log10(sum(v * v for c in w for v in c) / max(1, n) + 1e-12)

    def steps(chs, t0, t1):
        d1 = d2 = 0.0
        for c in win(chs, t0, t1):
            for i in range(2, len(c)):
                d1 = max(d1, abs(c[i] - c[i - 1]))
                d2 = max(d2, abs(c[i] - 2 * c[i - 1] + c[i - 2]))
        return d1, d2

    print("  music joins (the blend: the new segment fades in from 20 ms before the join, the old one rings 80 ms "
          "past it):")
    for t in joins:
        b1, b2 = steps(music, t - 0.03, t + 0.10)
        r1 = [steps(music, t - 1.0, t - 0.1), steps(music, t + 0.15, t + 1.0)]
        n1, n2 = max(r[0] for r in r1), max(r[1] for r in r1)
        click = b1 > n1 * 1.05 or b2 > n2 * 1.05
        print(f"    join at bar {g.label(t)} ({t:.3f} s): in the blend the biggest sample step is {b1:.4f} and second "
              f"difference {b2:.4f}; in the second around it, {n1:.4f} and {n2:.4f}: "
              + ("A STEP BIGGER THAN THE MUSIC'S OWN, LISTEN FOR A CLICK" if click else "no step bigger than the "
                 "music's own (no click)"))
        print(f"      RMS on the music bus: 50 ms windows {rms_db(music, t - 0.10, t - 0.05):.1f} / "
              f"{rms_db(music, t - 0.05, t):.1f} | {rms_db(music, t, t + 0.05):.1f} / {rms_db(music, t + 0.05, t + 0.10):.1f}"
              f" dBFS; 0.5 s before {rms_db(music, t - 0.5, t):.1f}, after {rms_db(music, t, t + 0.5):.1f} dBFS")
        print(f"      RMS in the finished file: 0.5 s before {rms_db(final, t - 0.5 + av, t + av):.1f}, after "
              f"{rms_db(final, t + av, t + 0.5 + av):.1f} dBFS")
        offs = []
        for k in range(8):
            bt = t + k * g.beat
            ot, w = tb.peak_near(env, bt, min(0.06, g.beat * 0.2))
            offs.append(None if ot is None or w <= 0 else (ot - bt) * 1000)
        got = [o for o in offs if o is not None]
        print("      the 8 beats after it, onset minus beat (ms): "
              + ", ".join("-" if o is None else f"{o:+.0f}" for o in offs)
              + (f"; mean {sum(got) / len(got):+.1f}, rms {math.sqrt(sum(o * o for o in got) / len(got)):.1f}"
                 if got else ""))


def check(e, out, work, music_wav, mode):
    from PIL import Image, ImageDraw
    import caption as cap
    import trailer_beats as tb
    g = e["grid"]
    fails = []
    _probe_cache.pop(out, None)
    info = probe(out)
    dur = duration(info)
    size = os.path.getsize(out) / 1e6
    v, a = stream(info, "video"), stream(info, "audio")
    print(f"\ncheck: {rel(os.path.abspath(out))}")
    print(f"  length {dur:.3f} s, {size:.1f} MB, overall {float(info['format'].get('bit_rate', 0)) / 1e6:.1f} Mbit/s")
    if v:
        print(f"  video: {v['codec_name']} {v.get('profile')} {v['width']}x{v['height']} {v.get('pix_fmt')} "
              f"{v.get('r_frame_rate')} fps, {v.get('nb_frames', '?')} frames")
    if a:
        print(f"  audio: {a['codec_name']} {a.get('sample_rate')} Hz, {a.get('channels')} channels, "
              f"{int(a.get('bit_rate', 0)) // 1000} kbit/s")
    if not LENGTH_RANGE[0] <= dur <= LENGTH_RANGE[1]:
        fails.append(f"length {dur:.2f} s is outside {LENGTH_RANGE[0]:g} to {LENGTH_RANGE[1]:g} s")
    if size > MAX_MB:
        fails.append(f"size {size:.1f} MB is over {MAX_MB:g} MB")
    if a is None:
        fails.append("no sound stream")
    if v is None:
        fails.append("no video stream")
    elif mode == "full":
        want = {"codec_name": "h264", "profile": "High", "pix_fmt": "yuv420p", "r_frame_rate": f"{FPS}/1",
                "width": FULL[0], "height": FULL[1]}
        for k, w in want.items():
            if v.get(k) != w:
                fails.append(f"video {k} is {v.get(k)}, expected {w}")
    if a is not None and (a.get("codec_name") != "aac" or a.get("sample_rate") != str(SR) or a.get("channels") != 2):
        fails.append("the sound is not AAC 48 kHz stereo")

    i_lufs, peak, lra = ebur128(out)
    target, tp = float(e["audio"].get("loudness", -14.0)), float(e["audio"].get("true_peak", -1.0))
    print(f"  loudness (ebur128 on the file): {i_lufs:.1f} LUFS integrated, true peak {peak:.1f} dBTP, LRA {lra:.1f} LU")
    if abs(i_lufs - target) > 1.0:
        fails.append(f"integrated loudness {i_lufs:.1f} LUFS is more than 1 LU from {target:g}")
    if peak > tp + 0.2:
        fails.append(f"true peak {peak:.1f} dBTP is over {tp:g}")

    # Frames every 2 s (at 1, 3, 5 ... s), and two contact sheets.
    cdir = os.path.join(work, "check")
    fdir = os.path.join(cdir, "frames")
    if os.path.isdir(fdir):
        shutil.rmtree(fdir)
    os.makedirs(fdir)
    run([tool("ffmpeg"), "-y", "-v", "error", "-nostdin", "-i", out, "-vf", f"select='eq(mod(n\\,{2 * FPS})\\,{FPS})'",
         "-fps_mode", "passthrough", os.path.join(fdir, "f%03d.png")], "pulling the check frames")
    files = sorted(os.listdir(fdir))
    times = [1.0 + 2 * k for k in range(len(files))]
    named = []
    for f, t in zip(files, times):
        nf = f"t{t:05.1f}s_bar{g.label(t)}.png"
        os.replace(os.path.join(fdir, f), os.path.join(fdir, nf))
        named.append((os.path.join(fdir, nf), t))

    def sheet(tile_w, cols, path, label_px):
        tile_h = round(tile_w * 9 / 16)
        lab = label_px + 10
        rows = math.ceil(len(named) / cols)
        img = Image.new("RGB", (cols * (tile_w + 8) + 8, rows * (tile_h + lab + 8) + 8), (40, 40, 44))
        d = ImageDraw.Draw(img)
        lf = cap.font("Bold", label_px)
        for k, (p, t) in enumerate(named):
            x, y = 8 + (k % cols) * (tile_w + 8), 8 + (k // cols) * (tile_h + lab + 8)
            img.paste(Image.open(p).convert("RGB").resize((tile_w, tile_h), Image.LANCZOS), (x, y))
            d.text((x, y + tile_h + 4), f"{t:.0f} s  bar {g.label(t)}", font=lf, fill=(230, 230, 230))
        img.save(path)

    sheet_path, phone_path = os.path.join(cdir, "contact_sheet.png"), os.path.join(cdir, "contact_sheet_phone.png")
    sheet(480, 5, sheet_path, 20)
    sheet(390, 4, phone_path, 16)
    print(f"  {len(named)} frames, one every 2 s: {rel(fdir)}")
    print(f"  contact sheet: {rel(sheet_path)}")
    print(f"  phone sheet (390 px a frame): {rel(phone_path)}")
    look_sheets(e, out, cdir)
    print("  what each frame should show:")
    for p, t in named:
        shot = next((s for s in e["shots"] if s["_span"][0] <= t < s["_span"][1]), None)
        cs = [c for c in e["captions"] if c["_span"][0] <= t < c["_span"][1]]
        desc = ", ".join(f"{c['kind']} {str(c.get('line') or c.get('text'))[:34]!r}" for c in cs) or "no caption"
        print(f"    {t:5.1f} s  bar {g.label(t):6s} {str(shot.get('clip') if shot else '-')[:34]:34s} {desc}")

    # Where the cuts really are in the file: frames whose scene-change score spikes over their neighbours'.
    err = run([tool("ffmpeg"), "-v", "info", "-nostdin", "-i", out, "-an", "-vf",
               "select='gte(scene\\,0)',metadata=print:key=lavfi.scene_score", "-f", "null", "-"], "finding the cuts")
    sc = [(int(n), float(v)) for n, v in
          re.findall(r"frame:(\d+)\s+pts:\S+\s+pts_time:[\d.]+\s*\n[^\n]*lavfi\.scene_score=([\d.]+)", err)]
    vals = [v for _, v in sc]
    cuts = []
    for i, (n, v) in enumerate(sc):
        around = sorted(vals[max(0, i - 30): i] + vals[i + 1: i + 31])
        med = around[len(around) // 2] if around else 0.0
        if v >= 0.04 and v >= 8 * med and v == max(vals[max(0, i - 2): i + 3]):
            cuts.append(n)
    planned = [frame(s["_span"][0]) for s in e["shots"][1:]]
    missed = [n for n in planned if n not in cuts]
    extra = [n for n in cuts if n not in planned]
    print(f"\n  cuts found in the file: {len(cuts)}; {len(planned) - len(missed)} of the {len(planned)} planned cuts "
          f"are on their planned frame")
    for n in missed:
        print(f"    WARNING: no clear cut at frame {n} ({g.label(n / FPS)}): two shots alike there?")
    for n in extra:
        print(f"    another picture change at frame {n} ({g.label(n / FPS)}, {n / FPS:.3f} s): a veiled caption, a fade "
              f"or a cut inside the clip")

    # Is the file's sound where the mix put it? Cross-correlate their onsets at 1.5 ms steps.
    def fine_onsets(x, hop=32):
        e_ = [sum(v * v for v in x[i:i + hop]) / hop for i in range(0, len(x) - hop, hop)]
        le = [10 * math.log10(v + 1e-10) for v in e_]
        return [max(0.0, le[i] - le[i - 1]) for i in range(1, len(le))]
    fa, fm = fine_onsets(tb.decode(out)), fine_onsets(tb.decode(os.path.join(work, "mix.wav")))
    n_ = min(len(fa), len(fm)) - 80
    lag = max(range(-70, 71), key=lambda L: sum(fa[i + L] * fm[i] for i in range(80, n_, 2)))
    av = lag * 32 / tb.SR
    print(f"  the file's sound against the mix: {av * 1000:+.1f} ms (cross-correlation of onsets)")
    if abs(av) > 0.5 / FPS:
        fails.append(f"the sound in the file is {av * 1000:+.1f} ms off the mix")

    # The music's onsets, the cuts and the beat grid, measured on the music alone (work/music.wav).
    env = tb.onsets(music_wav)[0]
    fps_env = tb.SR / tb.HOP
    peaks = [i for i in range(1, len(env) - 1)
             if env[i] > 0 and env[i] == max(env[max(0, i - int(0.1 * fps_env)): i + int(0.1 * fps_env) + 1])]
    ranked = sorted((env[i] for i in peaks), reverse=True)
    strong = ranked[max(0, len(ranked) // 4 - 1)] if ranked else 0.0
    print(f"  the strongest music onsets on the timeline (time in the file = in the mix {av * 1000:+.1f} ms):")
    print("     onset at  bar      from the beat   nearest cut")
    for i in sorted(sorted(peaks, key=lambda i: -env[i])[:8]):
        t = i / fps_env + av
        nb = g.bar1_at + round((t - g.bar1_at) / g.beat) * g.beat
        nc = min(planned + [0], key=lambda n: abs(n / FPS - t)) / FPS
        print(f"    {t:8.3f}   {g.label(nb):7s}  {(t - nb) * 1000:+6.1f} ms      "
              + (f"{(nc - t) * 1000:+6.1f} ms (frame {round(nc * FPS)})" if abs(nc - t) < 0.2 else "none near"))
    print(f"  each planned cut found in the file against the music's onset nearest to it (within 80 ms; 'hit' = a "
          f"top-quarter onset, strength {strong:.1f} or more):")
    offs = []
    for n in [n for n in cuts if n in planned]:
        t = n / FPS
        ot, w = tb.peak_near(env, t - av, 0.08)
        nb = g.bar1_at + round((t - g.bar1_at) / g.beat) * g.beat
        if ot is None or w <= 0:
            txt = "no onset within 80 ms"
        else:
            txt = f"{(t - (ot + av)) * 1000:+6.1f} ms, strength {w:4.1f}" + ("  hit" if w >= strong else "")
            if w >= strong:
                offs.append(t - (ot + av))
        print(f"    frame {n:5d}  {t:7.3f} s  bar {g.label(t):8s} {(t - nb) * 1000:+5.1f} ms from the beat;  {txt}")
    if offs:
        print(f"  cut to music hit: {len(offs)} cuts on a hit, mean {1000 * sum(offs) / len(offs):+.1f} ms, "
              f"worst {1000 * max(abs(o) for o in offs):.1f} ms (a frame is {1000 / FPS:.1f} ms)")
    # The whole music bus against the trailer's grid, per segment.
    for m in e["music"]["segments"]:
        errs = []
        k = math.ceil((m["at"] - g.bar1_at) / g.beat)
        while g.bar1_at + k * g.beat < m["until"] - 0.1:
            bt = g.bar1_at + k * g.beat
            ot, w = tb.peak_near(env, bt, min(0.06, g.beat * 0.2))
            if ot is not None and w > 0:
                errs.append((w, ot - bt))
            k += 1
        errs.sort(key=lambda x: -x[0])
        top = [x for _, x in errs[: max(1, len(errs) // 2)]]
        if top:
            print(f"  music {g.label(m['at'])} to {g.label(m['until'])}: the stronger half of its onsets sit "
                  f"{1000 * sum(top) / len(top):+.1f} ms on average from the trailer's beats "
                  f"(rms {1000 * math.sqrt(sum(x * x for x in top) / len(top)):.1f} ms)")
    music_joins(e, music_wav, out, env, av)
    for w in e["warnings"]:
        print(f"  WARNING: {w}")
    if fails:
        print("\nCHECK FAILED:\n  - " + "\n  - ".join(fails))
        return False
    print("\ncheck passed")
    return True


# ---------------------------------------------------------------- main

def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("edit")
    ap.add_argument("--out")
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--draft", action="store_true")
    ap.add_argument("--validate", action="store_true")
    ap.add_argument("--clips-root")
    ap.add_argument("--work", default=os.path.join(REPO, "Saved", "ItchMedia", "trailer_work"))
    a = ap.parse_args()
    try:
        e = load(a.edit, a.clips_root and os.path.abspath(a.clips_root))
        print_timeline(e)
        if a.validate:
            print("\nthe edit list is valid")
            return 0
        if not a.out:
            raise EditError("give --out <file.mp4> (or --validate)")
        mode = "draft" if a.draft else "full"
        print(f"\nrendering ({mode}) into {rel(os.path.abspath(a.work))}")
        work, music_wav = render(e, a.out, os.path.abspath(a.work), mode)
        if a.check:
            return 0 if check(e, a.out, work, music_wav, mode) else 1
        return 0
    except EditError as err:
        print(f"\nERROR: {err}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
