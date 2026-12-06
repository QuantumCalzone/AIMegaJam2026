#!/usr/bin/env python3
"""Report the game's analytics events, read from the relay's GET /stats (T67).

Python 3.10+, no packages. The key comes from Local/stats.json (an example is in
Docs/stats.example.json). It never goes in Local/llm_key.json, which ships next to the
packaged game. The relay address comes from stats.json's "relay", or else from
"relay" in Content/NHOS/Data/llm.json.

    python Tools/analytics_report.py                    every real event
    python Tools/analytics_report.py --since 2026-11-20 events from that UTC day on
    python Tools/analytics_report.py --test             real and "test" events together
    python Tools/analytics_report.py --build 2026-11-20-10f8540
                                                        one build's events alone
    python Tools/analytics_report.py --new-key          write Local/stats.json with a fresh
                                                        key (prints no key; paste it into
                                                        the Worker's STATS_KEY secret)
    python Tools/analytics_report.py --open            the same, and the report as a page,
                                                        Local/analytics.html, in the browser
                                                        (--html writes it without opening it)

On Windows, double-click Tools/analytics.bat: it runs the report with --open.

Other options: --config <path to stats.json>, --relay <address>, --top <n> (rows in the
long lists, 15 by default). Player ids listed in stats.json's "ignore_players" (our own
machines) are always left out, and so are the ids on the relay's own list (its var
IGNORE_PLAYERS, which GET /stats answers as "ignore_players"; T117). The relay's dashboard
(GET /dashboard) shows the same numbers in a browser.

Builds (T111): every event carries the build that sent it. A build that Tools/deploy_itch.py
makes reports its version label, <commit date>-<short sha>, the label of its file on
itch.io; the editor and builds packaged by hand report "local", and builds from before T111
"2026-11-15". The builds table lists players, shows and events per build, newest first (by
the build's first event). It marks the releases: labels of the form YYYY-MM-DD-<sha> whose
commit is on main (git merge-base --is-ancestor against origin/main as last fetched, or
main, when the script runs in the repo). It says "?" when git can't tell (no repo, or a
commit this clone hasn't fetched). Everything else is not a release.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import re
import secrets
import subprocess
import sys
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DEFAULT_CONFIG = ROOT / "Local" / "stats.json"
LLM_JSON = ROOT / "Content" / "NHOS" / "Data" / "llm.json"
# Cloudflare answers 403 to Python's default User-Agent.
USER_AGENT = "nhos-analytics-report/1"
PAGE = 5000
# A build that Tools/deploy_itch.py made: <commit date (UTC)>-<short sha> (T111).
VERSION_LABEL = re.compile(r"^\d{4}-\d{2}-\d{2}-(?P<sha>[0-9a-f]{7,40})$")


def fail(text: str) -> None:
    print(f"analytics_report: {text}", file=sys.stderr)
    sys.exit(1)


def new_key(path: Path) -> None:
    if path.exists():
        fail(f"{path} already exists; delete it first if you want a new key")
    path.parent.mkdir(parents=True, exist_ok=True)
    body = {
        "_readme": "The key for GET /stats on the relay (Tools/analytics_report.py). Paste stats_key into the Worker's STATS_KEY secret. Never commit this file.",
        "relay": "",
        "stats_key": secrets.token_hex(32),
        "ignore_players": [],
    }
    path.write_text(json.dumps(body, indent="\t") + "\n", encoding="utf-8")
    try:
        path.chmod(0o600)
    except OSError:
        pass
    print(f"Wrote a new key to {path}. Open the file, copy stats_key and add it as the")
    print("Worker secret STATS_KEY (Settings > Variables and secrets > Add variable, tick")
    print('Secret, then "Add variable and deploy").')


def load_config(path: Path, relay_arg: str | None) -> tuple[str, str, set[str]]:
    if not path.exists():
        fail(f"no {path}; copy Docs/stats.example.json there, or run with --new-key")
    try:
        cfg = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as e:
        fail(f"can't read {path}: {e}")
    key = str(cfg.get("stats_key") or "")
    if len(key) < 16:
        fail(f"stats_key in {path} is missing or shorter than 16 characters")
    relay = relay_arg or str(cfg.get("relay") or "")
    if not relay:
        try:
            relay = json.loads(LLM_JSON.read_text(encoding="utf-8")).get("relay", "")
        except (OSError, json.JSONDecodeError):
            relay = ""
    if not relay:
        fail(f'no relay address: set "relay" in {path} or pass --relay')
    ignore = {str(p).strip().lower() for p in cfg.get("ignore_players") or [] if str(p).strip()}
    return relay.rstrip("/"), key, ignore


def fetch_events(relay: str, key: str, since: str, test: bool) -> tuple[list[dict], set[str]]:
    """Every event, oldest first, and the relay's own list of player ids to leave out (T117)."""
    events: list[dict] = []
    ignore: set[str] = set()
    after = 0
    while True:
        query = {"after": after, "limit": PAGE, "test": "1" if test else "0"}
        if since:
            query["since"] = since
        req = urllib.request.Request(
            f"{relay}/stats?{urllib.parse.urlencode(query)}",
            headers={"authorization": f"Bearer {key}", "user-agent": USER_AGENT},
        )
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                page = json.load(r)
        except urllib.error.HTTPError as e:
            if e.code == 404:
                fail("the relay answered not_found: the key is wrong, STATS_KEY isn't set on the relay, or the relay has no /stats yet")
            fail(f"the relay answered HTTP {e.code}: {e.read()[:300]!r}")
        except (urllib.error.URLError, TimeoutError, json.JSONDecodeError) as e:
            fail(f"can't read {relay}/stats: {e}")
        events.extend(page.get("events", []))
        # A relay from before T117 answers no list.
        ignore |= {str(p).strip().lower() for p in page.get("ignore_players") or [] if str(p).strip()}
        if page.get("next") is None:
            return events, ignore
        after = page["next"]


def release_ref() -> str | None:
    """origin/main (as last fetched), else main, when the script runs in the repo; None when git can't say."""
    for ref in ("origin/main", "main"):
        try:
            proc = subprocess.run(["git", "rev-parse", "--verify", "--quiet", f"{ref}^{{commit}}"],
                                  cwd=ROOT, capture_output=True, text=True)
        except OSError:
            return None
        if proc.returncode == 0:
            return ref
    return None


def is_release(label: str, ref: str | None) -> str:
    """"yes" for a version label whose commit is on ref, "no" for any other label, "?" when git can't tell."""
    m = VERSION_LABEL.match(label)
    if not m:
        return "no"
    if ref is None:
        return "?"
    try:
        proc = subprocess.run(["git", "merge-base", "--is-ancestor", m.group("sha"), ref],
                              cwd=ROOT, capture_output=True, text=True)
    except OSError:
        return "?"
    # 0: an ancestor; 1: not one; anything else: git doesn't know the commit.
    return {0: "yes", 1: "no"}.get(proc.returncode, "?")


def build_of(e: dict) -> str:
    return str(e.get("build") or "")


def heading(text: str) -> None:
    print()
    print(f"== {text}")


def table(rows: list[list], header: list[str]) -> None:
    if not rows:
        print("  (none)")
        return
    # Numbers line up on the right, text on the left.
    right = [all(isinstance(r[i], int) for r in rows) for i in range(len(header))]
    cells = [[str(c) for c in header]] + [[str(c) for c in r] for r in rows]
    widths = [max(len(r[i]) for r in cells) for i in range(len(header))]
    for n, r in enumerate(cells):
        print("  " + "  ".join(c.rjust(widths[i]) if right[i] else c.ljust(widths[i]) for i, c in enumerate(r)).rstrip())
        if n == 0:
            print("  " + "  ".join("-" * w for w in widths))


def analyze(events: list[dict], top: int) -> dict:
    """Every number the report shows, worked out once for the text and the page."""
    def f(e: dict, name: str, default=None):
        return (e.get("fields") or {}).get(name, default)

    d: dict = {"events": len(events), "days": sorted({e["ts"][:10] for e in events})}

    # players, and players and shows per UTC day
    seen_days: dict[str, set] = defaultdict(set)
    launches: dict[str, int] = defaultdict(int)
    day_players: dict[str, set] = defaultdict(set)
    day_shows: Counter = Counter()
    for e in events:
        seen_days[e["player"]].add(e["ts"][:10])
        day_players[e["ts"][:10]].add(e["player"])
        if e["event"] == "launch":
            launches[e["player"]] = max(launches[e["player"]], int(f(e, "launches", 1) or 1))
        if e["event"] == "show_start":
            day_shows[e["ts"][:10]] += 1
    d["players"] = len(seen_days)
    d["came_back"] = len([p for p in seen_days if launches[p] > 1 or len(seen_days[p]) > 1])
    d["day_players"] = {k: len(v) for k, v in day_players.items()}
    d["day_shows"] = dict(day_shows)

    # builds: players, shows and events per build, newest first (by the build's first event)
    players: dict[str, set] = defaultdict(set)
    shows_of: dict[str, set] = defaultdict(set)
    count: Counter = Counter()
    first: dict[str, dict] = {}
    last: dict[str, dict] = {}
    for e in sorted(events, key=lambda e: e["id"]):
        b = build_of(e)
        players[b].add(e["player"])
        if e["event"] == "show_start":
            shows_of[b].add(e["session"])
        count[b] += 1
        first.setdefault(b, e)
        last[b] = e
    ref = release_ref()
    d["release_ref"] = ref
    d["builds"] = [[b or "(none)", is_release(b, ref), len(players[b]), len(shows_of[b]), count[b], first[b]["ts"][:10], last[b]["ts"][:10]]
                   for b in sorted(count, key=lambda b: -first[b]["id"])]

    # modes
    starts = [e for e in events if e["event"] == "show_start"]
    mode_players: dict[str, set] = defaultdict(set)
    for e in events:
        # launch comes before a mode is picked, so it says nothing about the mode played.
        if e.get("mode") and e["event"] != "launch":
            mode_players[e["mode"]].add(e["player"])
    mode_shows = Counter(e.get("mode") or "(none)" for e in starts)
    names = sorted(set(mode_players) | set(mode_shows), key=lambda m: (-mode_shows.get(m, 0), m))
    d["modes"] = [[m, len(mode_players.get(m, ())), mode_shows.get(m, 0)] for m in names]

    # drop-off: a show is a session with a show_start; its drop-off point is the last phase it sent.
    shows = {e["session"] for e in starts}
    by_show: dict[str, list[dict]] = defaultdict(list)
    for e in events:
        if e["session"] in shows:
            by_show[e["session"]].append(e)
    reached: dict[tuple, set] = defaultdict(set)
    order: dict[str, list[int]] = defaultdict(list)
    ended: set = set()
    last_phase: Counter = Counter()
    for s, evs in by_show.items():
        evs.sort(key=lambda e: e["id"])
        phases = [e for e in evs if e["event"] == "phase"]
        # A phase's place in the list is its mean place inside its scene, over every show that sent it.
        # (Its place in the whole show put a phase that only some scenes have, last_word, after vote.)
        in_scene: Counter = Counter()
        for e in phases:
            name = str(f(e, "phase", "") or "(none)")
            scene = int(f(e, "scene", 0) or 0)
            reached[(scene, name)].add(s)
            order[name].append(in_scene[scene])
            in_scene[scene] += 1
        if any(e["event"] == "show_end" for e in evs):
            ended.add(s)
        elif phases:
            p = phases[-1]
            last_phase[f"scene {f(p, 'scene', 0)}, {f(p, 'phase', '(none)')}"] += 1
        else:
            last_phase["(no phase)"] += 1
    mean = {n: sum(v) / len(v) for n, v in order.items()}
    keys = sorted(reached, key=lambda k: (k[0], mean.get(k[1], 0), k[1]))
    d["shows"], d["ended"] = len(shows), len(ended)
    d["dropoff"] = [[f"scene {sc}, {ph}", len(reached[(sc, ph)])] for sc, ph in keys]
    results = Counter((str(f(e, "result", "") or "(none)"), str(f(e, "reason", "") or "(none)"))
                      for e in events if e["event"] == "show_end")
    d["results"] = [[r, why, n] for (r, why), n in results.most_common()]
    d["no_end"] = [[k, n] for k, n in last_phase.most_common()]

    # calls
    calls: dict[tuple, list[int]] = defaultdict(lambda: [0, 0, 0, 0])
    for e in events:
        if e["event"] == "calls":
            c = calls[(str(f(e, "provider", "") or "(none)"), str(f(e, "model", "") or "(none)"))]
            for i, name in enumerate(["calls", "failed", "tokens_in", "tokens_out"]):
                c[i] += int(f(e, name, 0) or 0)
    d["calls"] = [[p, m, *v] for (p, m), v in sorted(calls.items(), key=lambda kv: -kv[1][0])]

    # errors
    errors = Counter(str(f(e, "kind", "") or "(none)") for e in events if e["event"] == "error")
    d["errors"] = [[k, n] for k, n in errors.most_common()]

    # unsupported actions: the most common words, newest first among ties
    words: Counter = Counter()
    latest: dict[tuple, int] = {}
    for e in events:
        if e["event"] == "unsupported":
            k = (str(f(e, "words", "") or "").strip().lower(), str(f(e, "source", "") or ""))
            words[k] += 1
            latest[k] = e["id"]
    rows = sorted(words.items(), key=lambda kv: (-kv[1], -latest[kv[0]]))[:top]
    d["unsupported"] = [[w or "(empty)", src, n] for (w, src), n in rows]
    d["unsupported_more"] = max(0, len(words) - top)

    d["turned_off"] = len({e["player"] for e in events if e["event"] == "analytics_off"})
    return d


def print_report(d: dict) -> None:
    days = d["days"]
    print(f"{d['events']} events" + (f", {days[0]} to {days[-1]} (UTC)" if days else ""))
    heading("players")
    table([["players", d["players"]], ["came back (launches over 1, or seen on 2+ days)", d["came_back"]]], ["", "count"])
    ref = d["release_ref"]
    heading("builds" + (f" (release: its commit is on {ref})" if ref else " (release: ? = not in the repo, so git can't tell)"))
    table(d["builds"], ["build", "release", "players", "shows", "events", "first seen", "last seen"])
    heading("modes")
    table(d["modes"], ["mode", "players", "shows"])
    heading(f"drop-off ({d['shows']} shows, {d['ended']} ended)")
    table(d["dropoff"], ["phase reached", "shows"])
    print()
    table(d["results"], ["show_end result", "reason", "shows"])
    print()
    table(d["no_end"], ["no show_end: last phase", "shows"])
    heading("calls")
    table(d["calls"], ["provider", "model", "calls", "failed", "tokens in", "tokens out"])
    heading("errors")
    table(d["errors"], ["kind", "count"])
    heading("unsupported actions")
    table(d["unsupported"], ["words", "source", "count"])
    if d["unsupported_more"]:
        print(f"  ... and {d['unsupported_more']} more (--top)")
    if d["turned_off"]:
        heading("turned off")
        table([["players who turned analytics off", d["turned_off"]]], ["", "count"])


# ---------------------------------------------------------------- the page (--html)

CHART_DAYS_MAX = 120


def per_day(counts: dict[str, int], start: dt.date, end: dt.date) -> list[tuple[dt.date, int]]:
    """A count for every UTC day from start to end, zero where nothing happened."""
    days = [start + dt.timedelta(days=i) for i in range((end - start).days + 1)]
    return [(day, counts.get(day.isoformat(), 0)) for day in days]


def page_html(d: dict, meta: dict) -> str:
    """The report as a page: tiles, charts and tables, in the look of Tools/balances.py (Tools/pagekit.py)."""
    from pagekit import card, column_chart, esc, hbars, page, tiles
    from pagekit import table as html_table

    days, now = d["days"], meta["now"]
    today = now.date()
    start = dt.date.fromisoformat(meta["since"]) if meta["since"] else (dt.date.fromisoformat(days[0]) if days else today)
    start = min(max(start, today - dt.timedelta(days=CHART_DAYS_MAX - 1)), today)
    span = f"{days[0]} to {days[-1]} (UTC)" if days else "none"
    what = ["test events included" if meta["test"] else "real events only"]
    if meta["build"] is not None:
        what.append(f"build {meta['build']} alone")
    if meta["since"]:
        what.append(f"from {meta['since']} on")
    if meta["left_out"]:
        what.append(f"{meta['left_out']:,} events from our own machines left out")
    sub = (f"Checked {esc(f'{now:%b %d, %Y at %H:%M} UTC')} by <code>Tools/analytics_report.py</code>. "
           f"{d['events']:,} events, {esc(span)}: {esc(', '.join(what))}.")

    calls = sum(r[2] for r in d["calls"])
    failed = sum(r[3] for r in d["calls"])
    tile_rows = [
        ("Players", f"{d['players']:,}", f"{d['came_back']:,} came back"),
        ("Shows", f"{d['shows']:,}", f"{d['ended']:,} reached the end"),
        ("AI calls", f"{calls:,}", f"{failed:,} failed" + (f" ({failed / calls:.1%})" if calls else "")),
        ("Errors", f"{sum(n for _, n in d['errors']):,}", "of every kind"),
    ]
    if d["turned_off"]:
        tile_rows.append(("Turned stats off", f"{d['turned_off']:,}", "players"))

    caption = f"Per day, {start:%b %d} to {today:%b %d} (UTC)"
    ended = html_table(["Result", "Reason", "Shows"], d["results"], empty="No show reached its end.")
    if d["no_end"]:
        ended += "<h3>Shows that never ended: the last phase they sent</h3>" + html_table(["Last phase", "Shows"], d["no_end"])
    more = f'<p class="note">And {d["unsupported_more"]:,} more (--top).</p>' if d["unsupported_more"] else ""
    calls_rows = [[p, m, c, fl, f"{fl / c:.1%}" if c else "-", ti, to] for p, m, c, fl, ti, to in d["calls"]]
    # Small cards fill the gaps beside the wide ones (grid-auto-flow: dense), so this order reads well
    # at three columns, at two and at one.
    cards = [
        card("Players", column_chart(per_day(d["day_players"], start, today), caption=caption, name="Players per day",
                                     empty="No players in this time.", head=("Day", "Players"), whole=True),
             sub="Different players who sent an event that day"),
        card("Shows", column_chart(per_day(d["day_shows"], start, today), caption=caption, name="Shows per day",
                                   empty="No shows in this time.", head=("Day", "Shows"), whole=True),
             sub="Shows started that day"),
        card("Modes", html_table(["Mode", "Players", "Shows"], d["modes"]), sub="Players who played each mode, and shows started"),
        card("How far shows got", hbars(d["dropoff"], name="Shows that reached each phase", empty="No show sent a phase."),
             sub=f"Shows that reached each phase, of {d['shows']:,} started; {d['ended']:,} reached the end", wide=True),
        card("How shows ended", ended, sub="The result and reason of each show that reached its end"),
        card("Errors", hbars(d["errors"], name="Errors by kind", empty="No errors."), sub="By kind"),
        card("Unsupported actions", html_table(["Words", "Source", "Count"], d["unsupported"]) + more,
             sub="What players asked for that the stage can't do, most common first"),
        card("AI calls", html_table(["Provider", "Model", "Calls", "Failed", "Failed %", "Tokens in", "Tokens out"], calls_rows,
                                    numeric=[False, False, True, True, True, True, True]),
             sub="Per provider and model", wide=True),
        card("Builds", html_table(["Build", "Release", "Players", "Shows", "Events", "First seen", "Last seen"], d["builds"]),
             sub="Newest first. A release is a build whose commit is on " + (d["release_ref"] or "main (? when git can't tell)"),
             wide=True),
    ]
    footer = ("A player is an anonymous player id, and a show is a session that sent show_start. The player ids of our own "
              "machines (ignore_players in <code>Local/stats.json</code>, and the relay's IGNORE_PLAYERS) never count. Days are UTC.")
    return page("Play stats", sub, tiles(tile_rows) + '<div class="cards">' + "\n".join(cards) + "</div>", footer)


def main() -> None:
    ap = argparse.ArgumentParser(description="Report the game's analytics events from the relay.")
    ap.add_argument("--since", default="", help="only events from this UTC day on (YYYY-MM-DD)")
    ap.add_argument("--test", action="store_true", help='include "test" events')
    ap.add_argument("--build", default=None,
                    help='only events from this build (a version label such as 2026-11-20-10f8540, or "local")')
    ap.add_argument("--config", type=Path, default=DEFAULT_CONFIG, help="path to stats.json")
    ap.add_argument("--relay", default=None, help="relay address (overrides stats.json)")
    ap.add_argument("--top", type=int, default=15, help="rows in the long lists")
    ap.add_argument("--new-key", action="store_true", help="write a stats.json with a fresh key")
    ap.add_argument("--html", action="store_true",
                    help="also write the report as a page, analytics.html, next to stats.json (Local/)")
    ap.add_argument("--open", action="store_true", help="write the page and open it in the browser")
    args = ap.parse_args()

    if args.new_key:
        new_key(args.config)
        return
    if args.since and not (len(args.since) == 10 and args.since[4] == "-" and args.since[7] == "-"):
        fail("--since must be YYYY-MM-DD")
    if args.build is not None and not 1 <= len(args.build) <= 20:
        fail("--build must be 1 to 20 characters (a build's label, as the builds table lists it)")
    relay, key, ignore = load_config(args.config, args.relay)
    events, relay_ignore = fetch_events(relay, key, args.since, args.test)
    # Our own machines' player ids never count: ignore_players in stats.json, and the relay's own list (T117).
    ignore |= relay_ignore
    kept = [e for e in events if e["player"] not in ignore]
    left_out = 0
    print(f"relay: {relay}" + ("  (test events included)" if args.test else ""))
    if len(kept) < len(events):
        left_out = len(events) - len(kept)
        gone = len({e["player"] for e in events} & ignore)
        print(f"left out {left_out} events from ignored players ({gone} of the {len(ignore)} ids in {args.config.name} and the relay's IGNORE_PLAYERS)")
    events = kept
    if args.build is not None:
        one = [e for e in events if build_of(e) == args.build]
        if not one:
            builds = sorted({build_of(e) or "(none)" for e in events})
            print(f"no events from build {args.build}; the builds with events are: {', '.join(builds) or 'none'}")
            return
        print(f"build: {args.build} alone ({len(one)} of {len(events)} events)")
        events = one
    d = analyze(events, args.top)
    print_report(d)
    if args.html or args.open:
        out = args.config.parent / "analytics.html"
        meta = {"now": dt.datetime.now(dt.timezone.utc), "since": args.since, "test": args.test,
                "build": args.build, "left_out": left_out}
        out.write_text(page_html(d, meta), encoding="utf-8")
        print()
        print(f"Page: {out}")
        if args.open:
            webbrowser.open(out.resolve().as_uri())


if __name__ == "__main__":
    main()
