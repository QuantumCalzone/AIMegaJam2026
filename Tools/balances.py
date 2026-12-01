#!/usr/bin/env python3
"""Show what is left on every API we pay for (T130), as a table and as a page.

Usage (from anywhere; Python 3.10+, standard library only):

    python Tools/balances.py               # ask every service, print a table, write Local/balances.html
    python Tools/balances.py --open        # the same, then open the page in the browser
    python Tools/balances.py --local DIR   # read the keys from another Local/ folder (a git
                                           # worktree has none); the page is written there too
    python Tools/balances.py --self-test   # check the parsers on sample replies, with no call

On Windows, double-click Tools/balances.bat: it runs the script with --open.

Every call only reads, and none costs anything. A service with no key, or one that fails, says
why in its row; it never stops the others. The script never prints a key.

What each service can tell us (checked against each provider's docs on 2026-11-26):

  Anthropic  Spend per day, in US dollars, from the Admin API's cost report (GET
             /v1/organizations/cost_report, which the docs call legacy but supported; its
             successor, /v1/organizations/analytics/cost, is a beta that lags up to a day). No API
             gives the credit balance, so the script takes the spend since a balance you noted
             (balance_on in Local/billing.json) away from it. The key is an Admin API key
             (sk-ant-admin01-...), made by an organization admin at
             https://platform.claude.com/settings/admin-keys. An individual Console account has
             none until it sets up an organization. The key can also manage the organization's
             members, workspaces and keys. Without one (our Console is an individual organization,
             2026-12-01), the card shows the balance noted in balance_on as it is.
  OpenAI     Spend per day, in US dollars, from the Costs API, and the same estimate. The key is
             an Admin key (sk-admin-...), made by an organization owner at
             https://platform.openai.com/settings/organization/admin-keys. It can also manage
             the organization's members, projects and keys.
  xAI        The prepaid credit left, from the Management API's invoice preview (the credit this
             billing cycle has, less what its spend has used). The key is a management key, made at
             https://console.x.ai under Settings > Management Keys, with Billing set to Read only
             and nothing else. team_id is the id in the console's address; when it is empty, the
             script asks the API for the key's team (a path that hasn't been tried).
  Meta       Billed after use (at a payment threshold, or monthly), and no API reports usage,
             spend or what is owed, so the row only links the console.
  Leonardo   The API credit balance, from GET /me, with Local/leonardo_key.json. Leonardo has
             moved its API to pay-as-you-go in dollars; GET /me still reports credits, so if the
             account converts, compare the row with the console.
  Meshy      The credit balance, from GET /v1/balance, with Local/meshy_key.json.
  Stability  The credit balance (a credit is $0.01), from GET /v1/user/balance, with
             Local/stability_key.json ({"api_key": "..."}, the Mac's file from T100). Stable Audio
             made our music and most sounds (T100, T101). The account can go below zero before
             the API refuses (T100 saw -103), so a negative balance is real.

For Anthropic and OpenAI, "expiring" in Local/billing.json lists credit grants that run out (a plan's
promotional credits do, each month): the card shows when, and asks for a new noted balance once one has.

Local/billing.json holds the admin keys and the balances you noted: copy it from
Docs/billing.example.json, whose _readme explains each field. Never put an admin key in
Local/llm_key.json, the relay or a build: Tools/check_build_secrets.py looks for every key in
Local/billing.json.
"""

from __future__ import annotations

import argparse
import datetime as dt
import json
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import webbrowser
from pathlib import Path

from pagekit import column_chart, esc, nice_step, page

ROOT = Path(__file__).resolve().parent.parent
UA = "nhos-balances/1.0"
TIMEOUT = 30
CHART_DAYS = 30
MAX_PAGES = 50

# Each service: its name, what we use it for, and the console page where its balance is shown.
SERVICES = {
    "anthropic": ("Anthropic", "the Anthropic actor and the input LLM", "https://platform.claude.com/settings/billing"),
    "openai": ("OpenAI", "the OpenAI actor", "https://platform.openai.com/settings/organization/billing/overview"),
    "xai": ("xAI", "the SpaceXAI actor", "https://console.x.ai"),
    "meta": ("Meta", "the Meta actor", "https://dev.meta.ai/billing"),
    "leonardo": ("Leonardo", "concept art (Tools/art_gen.py)", "https://app.leonardo.ai/api-access"),
    "meshy": ("Meshy", "3D props (Tools/art_gen.py)", "https://www.meshy.ai/settings/api"),
    "stability": ("Stability AI", "music and sounds (Stable Audio)", "https://platform.stability.ai/account/credits"),
}


class ServiceError(Exception):
    """A call or a setting failed. The message is shown in the service's row, so it never holds a key."""


class NotSetUp(Exception):
    """The service has no key (or no noted balance): the message says what it needs."""


# ---------------------------------------------------------------- calls and settings

def get_json(url: str, headers: dict[str, str], retries: int = 2) -> dict:
    """GET a JSON reply. A 429 waits for Retry-After (up to 20 s) and tries again: OpenAI's admin limit
    (30 calls a minute) counts its own Console's calls too, so a run while that page is open can hit it."""
    req = urllib.request.Request(url, headers={"Accept": "application/json", "User-Agent": UA, **headers})
    try:
        with urllib.request.urlopen(req, timeout=TIMEOUT) as r:
            return json.loads(r.read().decode() or "{}")
    except urllib.error.HTTPError as e:
        if e.code == 429 and retries > 0:
            try:
                wait = min(float(e.headers.get("Retry-After") or 10), 20)
            except ValueError:
                wait = 10
            time.sleep(wait)
            return get_json(url, headers, retries - 1)
        body = e.read().decode(errors="replace")
        try:
            msg = json.loads(body)
            msg = msg.get("error", msg) if isinstance(msg, dict) else msg
            if isinstance(msg, dict):
                msg = msg.get("message") or msg.get("type") or json.dumps(msg)
        except ValueError:
            msg = body
        raise ServiceError(f"HTTP {e.code}: {' '.join(str(msg).split())[:160]}") from None
    except urllib.error.URLError as e:
        raise ServiceError(f"no answer: {e.reason}") from None
    except (TimeoutError, ValueError) as e:
        raise ServiceError(f"bad answer: {e}") from None


def paged(url: str, params: dict[str, str], headers: dict[str, str]) -> list[dict]:
    """Every page of a list that answers has_more and next_page (Anthropic and OpenAI both do)."""
    pages, cursors = [], set()
    while len(pages) < MAX_PAGES:
        page = get_json(url + "?" + urllib.parse.urlencode(params), headers)
        pages.append(page)
        cursor = str(page.get("next_page") or "")
        if not page.get("has_more") or not cursor or cursor in cursors:  # a cursor seen before would loop
            break
        cursors.add(cursor)
        params = {**params, "page": cursor}
    return pages


def read_json(path: Path) -> dict:
    if not path.is_file():
        return {}
    try:
        data = json.loads(path.read_text(encoding="utf-8-sig"))
    except ValueError as e:
        raise ServiceError(f"Local/{path.name} is not valid JSON ({e})") from None
    return data if isinstance(data, dict) else {}


def simple_key(local: Path, name: str) -> str:
    """The key in Local/<name>_key.json ({"key": "..."} as Tools/art_gen.py reads it, or {"api_key": "..."}), or ''."""
    data = read_json(local / f"{name}_key.json")
    return str(data.get("key") or data.get("api_key") or "").strip()


def day(s: str) -> dt.date:
    return dt.date.fromisoformat(str(s).strip()[:10])


def utc_midnight(d: dt.date) -> dt.datetime:
    return dt.datetime.combine(d, dt.time(), dt.timezone.utc)


# ---------------------------------------------------------------- spend and noted balances

def noted(conf: dict) -> tuple[dt.date, float, float] | None:
    """(the date of the noted balance, that balance, the top-ups on or after it) from a billing.json entry."""
    b = conf.get("balance_on") or {}
    if not str(b.get("date", "")).strip():
        return None
    try:
        since = day(b["date"])
        usd = float(b.get("usd", 0))
        tops = sum(float(t.get("usd", 0)) for t in conf.get("top_ups") or []
                   if str(t.get("date", "")).strip() and day(t["date"]) >= since)
    except (ValueError, TypeError, KeyError, AttributeError) as e:
        raise ServiceError(f"balance_on or top_ups in Local/billing.json can't be read ({e})") from None
    return since, usd, tops


def first_day(conf: dict, today: dt.date) -> dt.date:
    """The first day whose spend we need: the chart's, this month's, or the noted balance's."""
    start = min(today - dt.timedelta(days=CHART_DAYS - 1), today.replace(day=1))
    n = noted(conf)
    return min(start, n[0]) if n else start


def spend_row(conf: dict, daily: dict[dt.date, float], today: dt.date) -> dict:
    """The spend windows and, with a noted balance, the estimate, from US dollars per UTC day."""
    week = today - dt.timedelta(days=6)
    month = today.replace(day=1)
    chart = [today - dt.timedelta(days=i) for i in range(CHART_DAYS - 1, -1, -1)]
    spend = {
        "today": daily.get(today, 0.0),
        "week": sum(v for d, v in daily.items() if week <= d <= today),
        "month": sum(v for d, v in daily.items() if month <= d <= today),
        "daily": [(d, daily.get(d, 0.0)) for d in chart],
    }
    row: dict = {"spend": spend}
    n = noted(conf)
    if n:
        since, usd, tops = n
        gone = sum(v for d, v in daily.items() if d >= since)
        row["balance"] = {
            "amount": usd + tops - gone, "unit": "USD", "kind": "estimate",
            "detail": f"{money(usd)} noted {since:%b %d}" + (f", {money(tops)} topped up" if tops else "")
                      + f", {money(gone)} spent since",
        }
    else:
        row["message"] = "Note a balance in Local/billing.json to see an estimate"
    return row


def noted_row(conf: dict) -> dict:
    """A balance noted by hand, as it is: with no admin key there is no spend to take away."""
    since, usd, tops = noted(conf)
    return {"balance": {
        "amount": usd + tops, "unit": "USD", "kind": "noted",
        "detail": f"as noted {since:%b %d}" + (f", with {money(tops)} topped up since" if tops else "")
                  + "; no admin key, so spend since then isn't taken away",
    }}


def with_expiry(row: dict, conf: dict, today: dt.date) -> dict:
    """Add the credit grants that expire ("expiring" in billing.json) to the row, and warn once one has."""
    try:
        grants = sorted((day(g["date"]), float(g.get("usd", 0)))
                        for g in conf.get("expiring") or [] if str(g.get("date", "")).strip())
    except (ValueError, TypeError, KeyError, AttributeError) as e:
        raise ServiceError(f"expiring in Local/billing.json can't be read ({e})") from None
    coming = "; ".join(f"{money(usd)} expires {d:%b %d}" for d, usd in grants if d >= today)
    if coming and row.get("balance"):
        row["balance"]["detail"] += f"; {coming}"
    gone = [d for d, _ in grants if d < today]
    if gone:
        row["message"] = f"A grant expired on {gone[-1]:%b %d}: note the balance again in Local/billing.json"
    return row


# ---------------------------------------------------------------- the services

def anthropic_daily(pages: list[dict]) -> dict[dt.date, float]:
    """Cost report pages -> US dollars per UTC day. Each amount is a decimal string in cents."""
    daily: dict[dt.date, float] = {}
    for page in pages:
        for bucket in page.get("data") or []:
            d = day(bucket["starting_at"])
            for r in bucket.get("results") or []:
                if str(r.get("currency") or "USD").upper() != "USD":
                    raise ServiceError(f"a cost in {r.get('currency')}, not USD")
                daily[d] = daily.get(d, 0.0) + float(r.get("amount") or 0) / 100.0
    return daily


def anthropic(local: Path, billing: dict, today: dt.date) -> dict:
    conf = billing.get("anthropic") or {}
    key = str(conf.get("admin_key", "")).strip()
    if not key:
        if not noted(conf):
            raise NotSetUp("Needs an Admin API key (sk-ant-admin...) or a noted balance in Local/billing.json")
        return with_expiry(noted_row(conf), conf, today)
    params = {  # with no ending_at, the report runs to now
        "starting_at": utc_midnight(first_day(conf, today)).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "bucket_width": "1d",
        "limit": "31",
    }
    pages = paged("https://api.anthropic.com/v1/organizations/cost_report", params,
                  {"x-api-key": key, "anthropic-version": "2026-10-21"})
    return with_expiry(spend_row(conf, anthropic_daily(pages), today), conf, today)


def openai_daily(pages: list[dict]) -> dict[dt.date, float]:
    """Costs API pages -> US dollars per UTC day. A bucket starts at a Unix time; each amount is in dollars."""
    daily: dict[dt.date, float] = {}
    for page in pages:
        for bucket in page.get("data") or []:
            d = dt.datetime.fromtimestamp(int(bucket["start_time"]), dt.timezone.utc).date()
            for r in bucket.get("results") or []:
                amount = r.get("amount") or {}
                if str(amount.get("currency") or "usd").lower() != "usd":
                    raise ServiceError(f"a cost in {amount.get('currency')}, not USD")
                daily[d] = daily.get(d, 0.0) + float(amount.get("value") or 0)
    return daily


def openai(local: Path, billing: dict, today: dt.date) -> dict:
    conf = billing.get("openai") or {}
    key = str(conf.get("admin_key", "")).strip()
    if not key:
        if not noted(conf):
            raise NotSetUp("Needs an Admin key (sk-admin-...) or a noted balance in Local/billing.json")
        return with_expiry(noted_row(conf), conf, today)
    params = {
        "start_time": str(int(utc_midnight(first_day(conf, today)).timestamp())),
        "bucket_width": "1d",
        "limit": "180",
    }
    pages = paged("https://api.openai.com/v1/organization/costs", params, {"Authorization": f"Bearer {key}"})
    return with_expiry(spend_row(conf, openai_daily(pages), today), conf, today)


def xai_credits(reply: dict) -> tuple[float, str]:
    """The invoice preview reply -> (US dollars of prepaid credit left, a detail line).
    coreInvoice.prepaidCredits is the credit this billing cycle has and prepaidCreditsUsed what its spend
    has used so far, each a string in US cents that xAI signs as a credit (negative). The prepaid balance
    endpoint is no good for this: its total is the sum of top-ups, and spend shows there only later."""
    inv = reply.get("coreInvoice") or {}
    cents = lambda f: abs(float((inv.get(f) or {}).get("val") or 0))
    have, used = cents("prepaidCredits"), cents("prepaidCreditsUsed")
    return (have - used) / 100.0, f"prepaid credits: {money(have / 100)} this billing cycle, {money(used / 100)} used so far"


def xai(local: Path, billing: dict, today: dt.date) -> dict:
    conf = billing.get("xai") or {}
    key = str(conf.get("management_key", "")).strip()
    if not key:
        raise NotSetUp("Needs a management key in Local/billing.json")
    auth = {"Authorization": f"Bearer {key}"}
    team = str(conf.get("team_id", "")).strip()
    if not team:
        try:
            v = get_json("https://management-api.x.ai/auth/management-keys/validation", auth)
        except ServiceError as e:
            raise ServiceError(f"couldn't find the key's team ({e}); set team_id in Local/billing.json") from None
        team = str(v.get("scopeId") or v.get("teamId") or "").strip()
        if not team:
            raise ServiceError("the key names no team; set team_id in Local/billing.json")
    left, detail = xai_credits(get_json(
        f"https://management-api.x.ai/v1/billing/teams/{urllib.parse.quote(team, safe='')}/postpaid/invoice/preview", auth))
    return {"balance": {"amount": left, "unit": "USD", "kind": "exact", "detail": detail}}


def meta(local: Path, billing: dict, today: dt.date) -> dict:
    return {"message": "Billed after use, at a payment threshold or monthly; no API reports usage or spend"}


def leonardo_credits(reply: dict) -> tuple[int, str]:
    """GET /me -> (API credits, a detail line). The API spends apiPaidTokens and apiSubscriptionTokens;
    paidTokens and subscriptionTokens are the web app's own."""
    u = (reply.get("user_details") or [{}])[0] or {}
    paid = int(u.get("apiPaidTokens") or 0)
    plan = int(u.get("apiSubscriptionTokens") or 0)
    parts = [f"{paid:,} paid"] + ([f"{plan:,} from the API plan"] if plan else [])
    if u.get("apiPlanTokenRenewalDate"):
        parts.append(f"API plan renews {str(u['apiPlanTokenRenewalDate'])[:10]}")
    app = int(u.get("subscriptionTokens") or 0) + int(u.get("paidTokens") or 0)
    parts.append(f"web app: {app:,} more")
    return paid + plan, "; ".join(parts)


def leonardo(local: Path, billing: dict, today: dt.date) -> dict:
    key = simple_key(local, "leonardo")
    if not key:
        raise NotSetUp("Needs Local/leonardo_key.json")
    credits, detail = leonardo_credits(get_json("https://cloud.leonardo.ai/api/rest/v1/me",
                                                {"Authorization": f"Bearer {key}"}))
    return {"balance": {"amount": credits, "unit": "credits", "kind": "exact", "detail": detail}}


def meshy_credits(reply: dict) -> tuple[int, str]:
    """GET /v1/balance -> (credits, a detail line)."""
    parts = [f"{int(reply.get('monthly_credits') or 0):,} monthly", f"{int(reply.get('permanent_credits') or 0):,} permanent"]
    if reply.get("monthly_resets_at"):
        resets = dt.datetime.fromtimestamp(int(reply["monthly_resets_at"]) / 1000, dt.timezone.utc)
        parts.append(f"monthly credits reset {resets:%b %d}")
    return int(reply.get("balance") or 0), "; ".join(parts)


def meshy(local: Path, billing: dict, today: dt.date) -> dict:
    key = simple_key(local, "meshy")
    if not key:
        raise NotSetUp("Needs Local/meshy_key.json")
    credits, detail = meshy_credits(get_json("https://api.meshy.ai/openapi/v1/balance",
                                             {"Authorization": f"Bearer {key}"}))
    return {"balance": {"amount": credits, "unit": "credits", "kind": "exact", "detail": detail}}


def stability_credits(reply: dict) -> tuple[float, str]:
    """GET /v1/user/balance -> (credits, a detail line). A credit is one US cent."""
    credits = float(reply.get("credits") or 0)
    return credits, f"about {money(credits / 100)}; a credit is $0.01"


def stability(local: Path, billing: dict, today: dt.date) -> dict:
    key = simple_key(local, "stability")
    if not key:
        raise NotSetUp("Needs Local/stability_key.json")
    credits, detail = stability_credits(get_json("https://api.stability.ai/v1/user/balance",
                                                 {"Authorization": f"Bearer {key}"}))
    return {"balance": {"amount": credits, "unit": "credits", "kind": "exact", "detail": detail}}


CHECKS = {"anthropic": anthropic, "openai": openai, "xai": xai, "meta": meta, "leonardo": leonardo, "meshy": meshy,
          "stability": stability}


def check_all(local: Path, today: dt.date) -> list[dict]:
    try:
        billing, billing_error = read_json(local / "billing.json"), ""
    except ServiceError as e:
        billing, billing_error = {}, str(e)
    rows = []
    for sid, check in CHECKS.items():
        name, used_for, console = SERVICES[sid]
        row = {"id": sid, "name": name, "for": used_for, "console": console,
               "state": "ok", "balance": None, "spend": None, "message": ""}
        try:
            if billing_error and sid in ("anthropic", "openai", "xai"):
                raise ServiceError(billing_error)
            row.update(check(local, billing, today))
        except NotSetUp as e:
            row["state"], row["message"] = "needs", str(e)
        except ServiceError as e:
            row["state"], row["message"] = "error", str(e)
        rows.append(row)
    return rows


# ---------------------------------------------------------------- the table

def money(x: float) -> str:
    return f"-${-x:,.2f}" if x < 0 else f"${x:,.2f}"


def credit_text(x: float) -> str:
    """Whole credits with commas, or two places for a fractional count."""
    return f"{x:,.0f}" if x == int(x) else f"{x:,.2f}"


def balance_text(b: dict | None) -> str:
    if not b:
        return "-"
    return money(b["amount"]) if b["unit"] == "USD" else f"{credit_text(b['amount'])} credits"


def kind_text(b: dict | None) -> str:
    return b["kind"] if b else ""


def print_table(rows: list[dict]) -> None:
    head = ["Service", "Balance", "", "Today", "7 days", "This month"]
    body = []
    for r in rows:
        s = r["spend"]
        body.append([r["name"], balance_text(r["balance"]), kind_text(r["balance"]),
                     money(s["today"]) if s else "", money(s["week"]) if s else "", money(s["month"]) if s else ""])
    widths = [max(len(x[i]) for x in [head] + body) for i in range(len(head))]
    right = {1, 3, 4, 5}
    fmt = lambda cells: "  ".join(c.rjust(w) if i in right else c.ljust(w) for i, (c, w) in enumerate(zip(cells, widths)))
    print(fmt(head).rstrip())
    print("  ".join("-" * w for w in widths))
    for r, cells in zip(rows, body):
        print(fmt(cells).rstrip())
        note = r["message"] if r["state"] != "ok" or not r["balance"] else r["balance"]["detail"]
        if r["state"] == "error":
            note = "ERROR " + note
        if note:
            print(" " * (widths[0] + 2) + note)


# ---------------------------------------------------------------- the page

def axis_money(v: float, step: float) -> str:
    """Whole dollars for a whole-dollar step, else cents, or as many places as the step needs."""
    if step == int(step):
        return f"${v:,.0f}"
    places = max(2, len(f"{step:.6f}".rstrip("0").split(".")[1]))
    return f"${v:,.{places}f}"


def chart_html(spend: dict, name: str) -> str:
    return column_chart(spend["daily"], caption=f"Spend per day, last {CHART_DAYS} days (UTC)", name=name,
                        empty=f"No spend in the last {CHART_DAYS} days.", value_text=money, axis_text=axis_money,
                        head=("Day", "Spend"))


def card_html(r: dict) -> str:
    b, s = r["balance"], r["spend"]
    parts = [f'<article class="card"><header><h2>{esc(r["name"])}</h2><p class="for">Pays for {esc(r["for"])}</p></header>']
    if b:
        amount = esc(money(b["amount"])) if b["unit"] == "USD" else f'{esc(credit_text(b["amount"]))}<span class="unit"> credits</span>'
        parts.append(f'<p class="value">{amount}</p>'
                     f'<p class="kind"><span class="chip">{esc(kind_text(b).capitalize())}</span> {esc(b["detail"])}</p>')
    if r["state"] == "error":
        parts.append(f'<p class="status error"><span class="icon" aria-hidden="true">!</span><strong>Error</strong> {esc(r["message"])}</p>')
    elif r["message"]:
        parts.append(f'<p class="status"><span class="icon muted" aria-hidden="true">i</span>{esc(r["message"])}</p>')
    if s:
        parts.append('<dl class="spend">' + "".join(
            f'<div><dt>{label}</dt><dd>{esc(money(s[k]))}</dd></div>'
            for k, label in (("today", "Today"), ("week", "Last 7 days"), ("month", "This month"))) + "</dl>")
        parts.append(chart_html(s, r["name"]))
    parts.append(f'<p class="console"><a href="{esc(r["console"])}" target="_blank" rel="noopener">Open the console</a></p></article>')
    return "".join(parts)


def page_html(rows: list[dict], when: dt.datetime) -> str:
    return page("API balances",
                f"Checked {esc(f'{when:%b %d, %Y at %H:%M} UTC')} by <code>Tools/balances.py</code>. Run it again for fresh numbers.",
                '<div class="cards">' + "\n".join(card_html(r) for r in rows) + "</div>",
                "Estimates take the provider's reported spend away from the balance you noted in <code>Local/billing.json</code>, "
                "from the start of that UTC day, so they err low. Spend reports can lag a few hours.")


# ---------------------------------------------------------------- self-test

def self_test() -> int:
    """The parsers on replies shaped like each provider's docs, and the page on fake rows. No call."""
    today = dt.date(2026, 11, 26)
    a = anthropic_daily([{"data": [
        {"starting_at": "2026-11-25T00:00:00Z", "ending_at": "2026-11-26T00:00:00Z",
         "results": [{"currency": "USD", "amount": "123.45"}, {"currency": "USD", "amount": "100"}]},
        {"starting_at": "2026-11-26T00:00:00Z", "ending_at": "2026-11-27T00:00:00Z", "results": []}],
        "has_more": False, "next_page": None}])
    assert abs(a[dt.date(2026, 11, 25)] - 2.2345) < 1e-9, a
    o = openai_daily([{"object": "page", "data": [
        {"object": "bucket", "start_time": 1764115200, "end_time": 1764201600,
         "results": [{"object": "organization.costs.result", "amount": {"value": 0.06, "currency": "usd"}}]}]}])
    assert o == {dt.date(2025, 11, 26): 0.06}, o
    conf = {"balance_on": {"date": "2026-11-20", "usd": 50}, "top_ups": [{"date": "2026-11-22", "usd": 10},
                                                                        {"date": "2026-11-01", "usd": 99}]}
    row = spend_row(conf, {dt.date(2026, 11, 19): 5.0, dt.date(2026, 11, 20): 1.0, today: 2.0}, today)
    assert row["balance"]["amount"] == 57.0 and row["spend"]["today"] == 2.0 and row["spend"]["week"] == 3.0, row
    plan = {"balance_on": {"date": "2026-12-01", "usd": 100.0},
            "expiring": [{"date": "2026-12-17", "usd": 60.0}, {"date": "2026-12-09", "usd": 35.5}]}
    r = anthropic(Path("."), {"anthropic": plan}, dt.date(2026, 12, 1))
    assert r["balance"]["amount"] == 100.0 and r["balance"]["kind"] == "noted" and "message" not in r, r
    assert r["balance"]["detail"].endswith("$35.50 expires Dec 09; $60.00 expires Dec 17"), r
    r = anthropic(Path("."), {"anthropic": plan}, dt.date(2026, 12, 10))
    assert "Dec 09" in r["message"] and "Dec 09" not in r["balance"]["detail"], r
    try:
        anthropic(Path("."), {}, today)
        raise AssertionError("no key and no noted balance should say what it needs")
    except NotSetUp:
        pass
    assert xai_credits({"coreInvoice": {"prepaidCredits": {"val": "-380"}, "prepaidCreditsUsed": {"val": "0"}}})[0] == 3.8
    assert xai_credits({"coreInvoice": {"prepaidCredits": {"val": "-380"}, "prepaidCreditsUsed": {"val": "-120"}}})[0] == 2.6
    assert leonardo_credits({"user_details": [{"apiPaidTokens": 2310, "apiSubscriptionTokens": None}]})[0] == 2310
    assert meshy_credits({"balance": 60, "monthly_credits": 60, "permanent_credits": 0})[0] == 60
    assert stability_credits({"credits": -103}) == (-103.0, "about -$1.03; a credit is $0.01")
    assert [credit_text(x) for x in (2310, -103.0, 12.5)] == ["2,310", "-103", "12.50"]
    for top, step in ((3.2, 2), (3, 1), (0.31, 0.2), (47, 20), (0.004, 0.002), (1200, 500), (7, 2.5)):
        assert nice_step(top) == step, (top, nice_step(top))
    assert [axis_money(v, s) for v, s in ((40, 20), (5, 2.5), (0.4, 0.2), (0.004, 0.002))] == \
        ["$40", "$5.00", "$0.40", "$0.004"]
    rows = [{"id": "x", "name": "<b>X</b>", "for": "a test", "console": "https://example.com", "state": "ok",
             "message": "", **row}]
    page = page_html(rows, dt.datetime(2026, 11, 26, 12, tzinfo=dt.timezone.utc))
    assert "<b>X</b>" not in page and "&lt;b&gt;X&lt;/b&gt;" in page
    print("Self-test passed.")
    return 0


# ---------------------------------------------------------------- main

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    ap.add_argument("--local", help="the Local/ folder with the keys (default: Local/ in this repo); the page goes there too")
    ap.add_argument("--open", action="store_true", help="open the page in the browser when it is written")
    ap.add_argument("--self-test", action="store_true", help="check the parsers on sample replies, with no call")
    args = ap.parse_args()
    if args.self_test:
        return self_test()
    local = Path(args.local).resolve() if args.local else ROOT / "Local"
    if not local.is_dir():
        print(f"No Local/ folder at {local}. In a git worktree, pass --local <repo folder>/Local.")
        return 2
    now = dt.datetime.now(dt.timezone.utc)
    rows = check_all(local, now.date())
    print_table(rows)
    out = local / "balances.html"
    out.write_text(page_html(rows, now), encoding="utf-8")
    print(f"\nPage: {out}")
    if args.open:
        webbrowser.open(out.as_uri())
    return 1 if any(r["state"] == "error" for r in rows) else 0


if __name__ == "__main__":
    sys.exit(main())
