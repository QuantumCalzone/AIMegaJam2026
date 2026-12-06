#!/usr/bin/env python3
"""Made-up play stats for a LOCAL relay, to look at the dashboard (GET /dashboard, T117).

Python 3.10+, no packages. It sends events that are NOT marked as tests, so it refuses any
address but 127.0.0.1 or localhost. Start the relay with a high event limit first, because
the script sends about 1,300 events from one address:

    cd Relay
    npx wrangler dev --var IP_DAILY_EVENTS:100000

    python Relay/test/seed_dashboard.py                 send the events
    python Relay/test/seed_dashboard.py --backdate      spread them over 14 days (see below)

What it sends, and what the dashboard should do with it:

  - Six players on two prod builds (a release label, and the old label 2026-11-15), in all
    three modes: shows that end, shows that stop early, calls, errors, unsupported actions.
    The dashboard shows these.
  - One more player, IGNORED below, on a release build. Put the id in Relay/.dev.vars as
    IGNORE_PLAYERS=<id> and restart the relay: the player drops out of every number, and
    comes back with the switch "Show test events and ignored players".
  - One player on the build "local" (the editor, or a build packaged by hand): only with the switch.
  - One player whose events are all test events ("test": true): only with the switch. Their
    unsupported action reads "test event from the seed script".

--backdate: the relay stamps each event with the time it arrives, so everything the script
sends is from today. To see the charts over many days, run the script again with
--backdate. That moves each seeded event to the day its session id names, in wrangler's
local store (Relay/.wrangler/state; --state <folder> names another). It worked with the
relay running (Windows, wrangler 4.162, T117); if it says it can't change the store, stop
the relay, run it again and start the relay again. It never touches a deployed relay, and
it changes only events whose session id starts with "seed-".
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import random
import sqlite3
import sys
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

RELAY_DIR = Path(__file__).resolve().parent.parent
USER_AGENT = "nhos-seed-dashboard/1"
DAYS = 14

RELEASE = "2026-11-20-10f8540"
OLD_LABEL = "2026-11-15"
PLAYERS = [f"a{n:031x}" for n in range(1, 7)]
IGNORED = "e" * 32
LOCAL_PLAYER = "d" * 32
TEST_PLAYER = "c" * 32

MODELS = {"anthropic": "claude-haiku-5-5", "openai": "gpt-6-luna", "xai": "grok-4.3", "meta": "muse-ember-1.0"}
SCENE_PHASES = ["scene_prep", "turn_1", "turn_2", "turn_3", "free_talk_1", "free_talk_2", "last_word", "vote", "reactions"]
UNSUPPORTED = ["do a backflip", "fly to the moon", "set the stage on fire", "do a backflip", "sing an opera",
               "juggle the props", "do a backflip", "fly to the moon", "open a portal", "ride a horse"]


def fail(text: str) -> None:
    print(f"seed_dashboard: {text}", file=sys.stderr)
    sys.exit(1)


class Plan:
    """The events to send, in order. A session id names its day: seed-<today>-d<days ago>-<name>."""

    def __init__(self, today: dt.date) -> None:
        self.today = today
        self.rng = random.Random(117)
        self.events: list[dict] = []
        self.launches: dict[str, int] = {}
        self.n = 0

    def session(self, ago: int, name: str) -> str:
        self.n += 1
        return f"seed-{self.today:%Y%m%d}-d{ago:02d}-{name}{self.n}"

    def add(self, player: str, session: str, build: str, mode: str, event: str, fields: dict | None = None,
            test: bool = False) -> None:
        ev = {"player": player, "session": session, "build": build, "mode": mode, "event": event, "test": test}
        if fields:
            ev["fields"] = fields
        self.events.append(ev)

    def launch(self, player: str, ago: int, build: str, test: bool = False) -> None:
        self.launches[player] = self.launches.get(player, 0) + 1
        first = self.today - dt.timedelta(days=DAYS - 1)
        self.add(player, self.session(ago, "launch"), build, "", "launch",
                 {"launches": self.launches[player], "first_seen": first.isoformat()}, test)

    def show(self, player: str, ago: int, build: str, mode: str, stop_after: int | None = None, test: bool = False) -> None:
        """One show. stop_after: how many phases it sends before the player quits (None = to the end)."""
        rng = self.rng
        s = self.session(ago, "show")
        self.add(player, s, build, mode, "show_start", None, test)
        providers = list(MODELS) if mode != "free" else []
        sent = 0

        def calls() -> None:
            for p in providers:
                failed = 1 if rng.random() < 0.15 else 0
                self.add(player, s, build, mode, "calls",
                         {"provider": p, "model": MODELS[p], "calls": rng.randint(9, 14), "failed": failed,
                          "tokens_in": rng.randint(20000, 60000), "tokens_out": rng.randint(900, 2600)}, test)

        for scene in (1, 2, 3):
            for phase in SCENE_PHASES:
                if phase == "last_word" and rng.random() < 0.5:
                    continue
                if stop_after is not None and sent >= stop_after:
                    return
                self.add(player, s, build, mode, "phase", {"phase": phase, "scene": scene}, test)
                sent += 1
                if phase == "scene_prep":
                    calls()
                if phase in ("turn_2", "free_talk_1") and rng.random() < 0.3:
                    words = "test event from the seed script" if test else rng.choice(UNSUPPORTED)
                    self.add(player, s, build, mode, "unsupported", {"words": words, "source": "typed", "phase": phase}, test)
                if phase == "turn_3" and mode != "free" and rng.random() < 0.12:
                    self.add(player, s, build, mode, "error", {"kind": rng.choice(["overloaded", "overloaded", "timeout", "down_budget"])}, test)
        if stop_after is not None and sent >= stop_after:
            return
        self.add(player, s, build, mode, "phase", {"phase": "closing", "scene": 3}, test)
        calls()
        result, reason = rng.choice([("win", "final_two"), ("win", "final_two"), ("loss", "voted_out"), ("loss", "voted_out"), ("loss", "tie_break")])
        self.add(player, s, build, mode, "show_end", {"result": result, "reason": reason}, test)


def make_plan(today: dt.date) -> Plan:
    plan = Plan(today)
    rng = plan.rng
    # The six prod players: each plays on a few of the last 14 days, oldest day first.
    for ago in range(DAYS - 1, -1, -1):
        for i, player in enumerate(PLAYERS):
            # Player 1 plays most days, player 6 only now and then.
            if rng.random() > 0.62 - 0.09 * i:
                continue
            build = OLD_LABEL if ago >= 9 else RELEASE
            plan.launch(player, ago, build)
            for _ in range(rng.choice([1, 1, 1, 2])):
                mode = rng.choice(["free", "free", "free", "relay", "relay", "keys"])
                stop = rng.choice([None, None, None, 2, 6, 11, 17])
                plan.show(player, ago, build, mode, stop)
    # The player to put in IGNORE_PLAYERS: three shows on the release build.
    for ago in (5, 2, 0):
        plan.launch(IGNORED, ago, RELEASE)
        plan.show(IGNORED, ago, RELEASE, "relay")
    # A build packaged by hand.
    plan.launch(LOCAL_PLAYER, 1, "local")
    plan.show(LOCAL_PLAYER, 1, "local", "free", 8)
    # Test events.
    plan.launch(TEST_PLAYER, 0, RELEASE, test=True)
    plan.show(TEST_PLAYER, 0, RELEASE, "free", None, test=True)
    plan.add(TEST_PLAYER, plan.session(0, "show"), RELEASE, "free", "unsupported",
             {"words": "test event from the seed script", "source": "typed", "phase": "turn_1"}, True)
    return plan


def send(url: str, plan: Plan) -> None:
    for n, ev in enumerate(plan.events, 1):
        req = urllib.request.Request(f"{url}/event", data=json.dumps(ev).encode(), method="POST",
                                     headers={"content-type": "application/json", "user-agent": USER_AGENT})
        try:
            with urllib.request.urlopen(req, timeout=30) as r:
                r.read()
        except urllib.error.HTTPError as e:
            body = e.read()[:300].decode(errors="replace")
            if "player_limit" in body:
                fail(f"the relay's event limit stopped event {n}. Start it with: npx wrangler dev --var IP_DAILY_EVENTS:100000")
            fail(f"the relay refused event {n} ({ev['event']}): HTTP {e.code} {body}")
        except (urllib.error.URLError, TimeoutError) as e:
            fail(f"can't reach {url}: {e}. Start the relay first (cd Relay, then npx wrangler dev --var IP_DAILY_EVENTS:100000)")
        if n % 200 == 0:
            print(f"  {n} of {len(plan.events)} sent")


def backdate(state: Path) -> None:
    """Move each seeded event to the day its session id names: seed-<YYYYMMDD>-d<NN>-..."""
    stores = []
    for path in sorted(state.rglob("*.sqlite")):
        try:
            db = sqlite3.connect(path)
            has = db.execute("SELECT 1 FROM sqlite_master WHERE type = 'table' AND name = 'events'").fetchone()
        except sqlite3.Error:
            continue
        if has:
            stores.append((path, db))
        else:
            db.close()
    if not stores:
        fail(f"no events table under {state}. Start the relay and run the script without --backdate first.")
    for path, db in stores:
        moved = 0
        try:
            rows = db.execute("SELECT id, ts, session FROM events WHERE session LIKE 'seed-%'").fetchall()
            for row_id, ts, session in rows:
                parts = session.split("-")
                try:
                    day = dt.datetime.strptime(parts[1], "%Y%m%d").date() - dt.timedelta(days=int(parts[2][1:]))
                except (IndexError, ValueError):
                    continue
                new = day.isoformat() + ts[10:]
                if new != ts:
                    db.execute("UPDATE events SET ts = ? WHERE id = ?", (new, row_id))
                    moved += 1
            db.commit()
        except sqlite3.Error as e:
            fail(f"can't change {path}: {e}. Stop the relay (wrangler dev) first, then run --backdate again.")
        finally:
            db.close()
        print(f"moved {moved} of {len(rows)} seeded events to their days in {path}")
    print("Click Refresh on the dashboard. (If you stopped the relay, start it again first.)")


def main() -> None:
    ap = argparse.ArgumentParser(description="Send made-up play stats to a local relay, for the dashboard.")
    ap.add_argument("url", nargs="?", default="http://127.0.0.1:8787", help="the local relay (default http://127.0.0.1:8787)")
    ap.add_argument("--backdate", action="store_true",
                    help="send nothing; move the seeded events to their days in the local store")
    ap.add_argument("--state", type=Path, default=RELAY_DIR / ".wrangler" / "state", help="wrangler's local state folder")
    args = ap.parse_args()

    if args.backdate:
        backdate(args.state)
        return
    url = args.url.rstrip("/")
    host = urllib.parse.urlparse(url).hostname or ""
    if host not in ("127.0.0.1", "localhost", "::1"):
        fail(f"{url} is not a local relay. This script sends events that are not marked as tests, so it runs only against 127.0.0.1 or localhost.")
    plan = make_plan(dt.datetime.now(dt.timezone.utc).date())
    print(f"sending {len(plan.events)} events to {url}")
    send(url, plan)
    shows = sum(1 for e in plan.events if e["event"] == "show_start")
    print(f"sent {len(plan.events)} events: {shows} shows from {len(PLAYERS) + 3} players")
    print(f"  prod players:    {len(PLAYERS)} (builds {RELEASE} and {OLD_LABEL})")
    print(f"  ignored player:  {IGNORED}  (put it in Relay/.dev.vars as IGNORE_PLAYERS=..., then restart the relay)")
    print(f"  local build:     {LOCAL_PLAYER}")
    print(f"  test events:     {TEST_PLAYER}")
    print("To spread them over 14 days, run this script again with --backdate.")


if __name__ == "__main__":
    main()
