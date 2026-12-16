"""Writes a recorded show's timeline in .mp4 time, from play_show.py's events.jsonl and record.py's sync file.

    python Docs/ItchMedia/tools/show_timeline.py Saved/ItchMedia/shows/show2 show2

Writes <session>/<name>.timeline.txt: one line per change the screen showed, at its time in <name>.mp4: the header
(SCENE PREP, THE SCENE, FREE TALK, LAST WORD, THE CUT, REACTIONS, THE REVEAL), banners, results, the stamp (when it
appears and when it has landed: "stamp_full"), the ballot and the end screen, and each speech bubble: "say" when it
appears (with the exact on-screen words, "Player N" already swapped for the provider by the game) and "typed" when
the last letter is in. A line is fully readable from its "typed" time until its bubble's "gone".
"""
import json
import os
import sys

KEEP = ("hdr", "banner", "result", "stamp", "stamp_full", "ballot", "end", "cont", "say", "typed", "gone", "cmd")


def main(session, name):
    sync = json.load(open(os.path.join(session, f"{name}.sync.json")))
    t0 = sync["mp4_t0"]
    out = []
    for line in open(os.path.join(session, "drive", "events.jsonl"), encoding="utf-8"):
        e = json.loads(line)
        k = e["k"]
        if k not in KEEP:
            continue
        v = e.get("v")
        if k in ("banner", "result", "stamp") and not v:
            continue
        if k == "cmd":
            c = e.get("cmd", {})
            if c.get("do") not in ("act", "say", "vote", "pass", "start", "continue", "play"):
                continue
            v = "my %s: %s" % (c.get("do"), json.dumps({x: y for x, y in c.items() if x != "do"}, ensure_ascii=False))
        elif k in ("say", "typed"):
            who = v
            words = e.get("speech") or e.get("action") or ""
            lead = e.get("lead")
            v = "%-9s %s%s" % (who, ("[%s] " % lead) if lead else "", words)
        elif isinstance(v, str):
            v = v.replace("\n", " ")
        out.append("%8.2f  %-10s %s" % (e["t"] - t0, k, v))
    path = os.path.join(session, f"{name}.timeline.txt")
    with open(path, "w", encoding="utf-8") as f:
        f.write("# %s: times in seconds into %s.mp4 (mp4_t0 %.3f)\n" % (name, name, t0))
        f.write("\n".join(out) + "\n")
    print(f"wrote {path}: {len(out)} lines")


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
