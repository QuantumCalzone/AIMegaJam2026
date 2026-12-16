"""Copies a recorded show's NHOS: log lines into <session>/<name>.nhos.txt, each with its time in the show's .mp4.

    python Docs/ItchMedia/tools/nhos_lines.py Saved/ItchMedia/shows/show1 show1 [--log Saved/Logs/AIMegaJam2026.log]

It keeps the editor log's lines that hold "NHOS:" and fall between the recording's start and stop (record.py's
<name>.start.json and <name>.stop.json), and puts the .mp4 time in front of each: the log's UTC stamp minus the
sync file's mp4_t0. A line reads, for example:

    t=  412.31  [2026.12.16-00.41.02:123] NHOS: LOG scene 1, free talk round 1 | Player 3 | stands still | ...

The LOG and ENTRY lines name actors "Player 1" to "Player 5" (the names the AIs see); the SEATS line gives the seat
order of the persona ids (visionary OpenAI, worrier Anthropic, overclocker SpaceXAI, copycat Meta, human You), and on
screen each "Player N" is swapped for its provider ("You" for the human). A scene turn's LOG lines are all printed
when the turn resolves, before they play out one by one: for when a line is on screen, use play_show.py's
events.jsonl ("say" and "typed"), not the LOG line's time.
"""
import argparse
import calendar
import json
import os
import re
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
STAMP = re.compile(r"^\[(\d{4})\.(\d\d)\.(\d\d)-(\d\d)\.(\d\d)\.(\d\d):(\d{3})\]")


def utc(line):
    m = STAMP.match(line)
    if not m:
        return None
    y, mo, d, h, mi, s, ms = (int(x) for x in m.groups())
    return calendar.timegm((y, mo, d, h, mi, s)) + ms / 1000.0


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("session")
    ap.add_argument("name")
    ap.add_argument("--log", default=os.path.join(ROOT, "Saved", "Logs", "AIMegaJam2026.log"))
    a = ap.parse_args()
    D = a.session
    t0 = json.load(open(os.path.join(D, f"{a.name}.start.json")))["time"]
    t1 = json.load(open(os.path.join(D, f"{a.name}.stop.json")))["time"]
    sync = os.path.join(D, f"{a.name}.sync.json")
    # No sync file (no picture was recorded): times are then seconds into <name>.wav, whose 0 is the start time.
    mp4_t0 = json.load(open(sync))["mp4_t0"] if os.path.exists(sync) else t0
    clock = f"{a.name}.mp4" if os.path.exists(sync) else f"{a.name}.wav (no .mp4)"
    out = []
    with open(a.log, encoding="utf-8", errors="replace") as f:
        for line in f:
            if "NHOS:" not in line:
                continue
            t = utc(line)
            if t is None or t < t0 - 1 or t > t1 + 1:
                continue
            out.append("t=%8.2f  %s" % (t - mp4_t0, line.rstrip("\n").replace("LogBlueprintUserMessages: ", "")))
    path = os.path.join(D, f"{a.name}.nhos.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("# NHOS: lines of %s, %s to %s UTC; t = seconds into %s\n" % (
            a.name, time.strftime("%Y-%m-%d %H:%M:%S", time.gmtime(t0)), time.strftime("%H:%M:%S", time.gmtime(t1)), clock))
        f.write("\n".join(out) + "\n")
    print(f"wrote {path}: {len(out)} lines")


if __name__ == "__main__":
    main()
