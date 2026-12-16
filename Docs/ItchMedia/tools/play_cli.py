"""The player's side of play_show.py: wait for my move, read what the AIs said, send a move (T113's recorded shows).

    python Docs/ItchMedia/tools/play_cli.py --port 8031 begin <session dir> [--mute] [--shots]   start play_show.py
    python Docs/ItchMedia/tools/play_cli.py wait <session dir> [--timeout 540]       block until the game needs me
    python Docs/ItchMedia/tools/play_cli.py send <session dir> '<json command>'      e.g. '{"do": "say", "text": "..."}'
    python Docs/ItchMedia/tools/play_cli.py state <session dir>
    python Docs/ItchMedia/tools/play_cli.py --port 8031 end                             stop play_show.py

"wait" prints, since its last call: the show's NHOS: lines that matter to a player (each AI's LOG line with the
"Player N" names swapped for the screen names, the banners, the clue, the votes and results), then the screen's
state: the header, the turn, my card, the builder's chips or the ballot. It returns when I can type, the ballot or
Scene Prep's Start waits, See the results shows, the end screen or the title is up, or the time runs out. The
editor log is the checkout's Saved/Logs/AIMegaJam2026.log (UTC times).

The commands are play_show.py's (its docstring lists them). Play is only clicked by {"do": "play", "confirm": "PLAY"}.
"""
import argparse
import glob
import json
import os
import re
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
LOG = os.path.join(ROOT, "Saved", "Logs", "AIMegaJam2026.log")
KINDS = ("LOG", "BANNER", "SETUP", "CLUE", "RESULT", "TALLY", "CUT", "TIE", "PASSED", "ENDING", "CLOSING", "WIN REACT",
         "RIVALS", "SEATS", "MODE", "DRAW", "HUMAN ", "UNMASK", "LASTWORD", "TITLE play", "HEALTH")


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            return json.load(f)
    except Exception:
        return default


def need(st):
    if not st:
        return None
    if st.get("end"):
        return "end screen"
    if st.get("cont"):
        return "See the results"
    if st.get("start"):
        return "Scene Prep: Start"
    if st.get("title"):
        return "title"
    if st.get("ballot") and st.get("hdr") == "THE CUT" and "YOUR VOTE" in (st.get("turn") or ""):
        return "ballot"
    if st.get("can"):
        return "my move (%s)" % st.get("hdr")
    return None


def swap(line, seats):
    for n, l in sorted(seats.items(), key=lambda x: -len(x[0])):
        line = line.replace(n, "%s" % l)
    return line


def new_log(D, cur, seats):
    out = []
    try:
        size = os.path.getsize(LOG)
    except OSError:
        return out
    off = cur.get("log_off")
    if off is None or off > size:
        off = max(0, size - 4000)
    with open(LOG, "rb") as f:
        f.seek(off)
        data = f.read()
    cur["log_off"] = off + len(data.rsplit(b"\n", 1)[0]) + 1 if b"\n" in data else off
    text = data.rsplit(b"\n", 1)[0].decode("utf-8", "replace") if b"\n" in data else ""
    for line in text.splitlines():
        m = re.search(r"NHOS: (.*)", line)
        if not m:
            continue
        body = m.group(1)
        if body.startswith("LLM ") and " ok " not in body:
            out.append("!! " + body[:300])
            continue
        if any(body.startswith(k) for k in KINDS):
            if body.startswith("LOG "):
                body = "LOG " + swap(body[4:], seats)
            out.append(body[:400])
    return out


def main():
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--port", type=int, default=8031)
    ap.add_argument("what", choices=["begin", "wait", "send", "state", "end"])
    ap.add_argument("session", nargs="?")
    ap.add_argument("cmd", nargs="?")
    ap.add_argument("--timeout", type=float, default=540)
    ap.add_argument("--mute", action="store_true", help="begin: mute the game's music (SC_Music) at run time")
    ap.add_argument("--shots", action="store_true", help="begin: take a shot showui at each moment that may make a still")
    a = ap.parse_args()
    if a.what in ("begin", "end"):
        sys.path.insert(0, HERE)
        from mcp import Mcp
        m = Mcp(a.port)
        script = os.path.join(HERE, "play_show.py").replace("\\", "/")
        if a.what == "begin":
            D = os.path.abspath(a.session).replace("\\", "/")
            os.makedirs(D, exist_ok=True)
            m.py(f'{script}" "start" "{D}' + ('" "mute' if a.mute else "") + ('" "shots' if a.shots else ""))
            # play_show.py writes "started" first; the cursor starts at the end of the log
            cur = {"log_off": os.path.getsize(LOG), "ev": 0}
            json.dump(cur, open(os.path.join(D, "drive", "cli.json") if os.path.isdir(os.path.join(D, "drive")) else os.path.join(D, "cli.json"), "w"))
            print("started play_show.py in", D)
        else:
            m.py(f'{script}" "stop')
            print("stopped")
        return
    D = os.path.abspath(a.session)
    drive = os.path.join(D, "drive")
    if a.what == "send":
        c = json.loads(a.cmd)
        os.makedirs(os.path.join(drive, "cmd"), exist_ok=True)
        n = len(glob.glob(os.path.join(drive, "cmd", "*.json")))
        name = os.path.join(drive, "cmd", "%04d.json" % (n + 1000))
        with open(name + ".tmp", "w", encoding="utf-8") as f:
            json.dump(c, f, ensure_ascii=False)
        os.replace(name + ".tmp", name)
        done = name[:-5] + ".done.json"
        t0 = time.time()
        while time.time() - t0 < 60 and not os.path.exists(done):
            time.sleep(0.2)
        print(json.dumps(load(done, {"result": "not done after 60 s"}).get("result"), ensure_ascii=False))
        return
    cpath = os.path.join(drive, "cli.json")
    if not os.path.exists(cpath) and os.path.exists(os.path.join(D, "cli.json")):
        os.replace(os.path.join(D, "cli.json"), cpath)
    cur = load(cpath, {"ev": 0})
    st = load(os.path.join(drive, "state.json"), {})
    if a.what == "wait":
        t0 = time.time()
        time.sleep(1.0)
        while time.time() - t0 < a.timeout:
            st = load(os.path.join(drive, "state.json"), {})
            if need(st) and time.time() - st.get("t", 0) < 3:
                break
            time.sleep(0.5)
        time.sleep(0.3)
        st = load(os.path.join(drive, "state.json"), st)
    seats = st.get("seats", {})
    for line in new_log(D, cur, seats):
        print(line)
    evs = []
    try:
        with open(os.path.join(drive, "events.jsonl"), encoding="utf-8") as f:
            evs = f.readlines()
    except OSError:
        pass
    for line in evs[cur.get("ev", 0):]:
        e = json.loads(line)
        if e["k"] in ("error", "call_error", "cmd_done", "shot_failed", "stamp_full", "mute"):
            print("EV", e["k"], json.dumps({k: v for k, v in e.items() if k not in ("t", "k")}, ensure_ascii=False)[:300])
    cur["ev"] = len(evs)
    json.dump(cur, open(cpath, "w"))
    keep = ("hdr", "turn", "result", "banner", "can", "ballot", "cont", "end", "start", "stamp", "RoleText", "WantText",
            "NoteText", "ClueText", "SceneTitle", "PropsText", "PlacesText", "YouAre", "votes", "picked", "fps", "fps_min",
            "bubbles", "muted", "tick_ms")
    print("STATE", json.dumps({k: st.get(k) for k in keep if st.get(k) not in (None, "", [], {})}, ensure_ascii=False))
    if st.get("chips"):
        print("CHIPS", ", ".join("%s:%s" % (c["role"], c["label"]) for c in st["chips"]))
    print("NEED", need(st), "| age %.1f s" % (time.time() - st.get("t", 0)))


if __name__ == "__main__":
    main()
