"""The look our local report pages share: Tools/balances.py and Tools/analytics_report.py.

Each page is one HTML file with everything inline (no outside script, font or style), in light and
dark mode, readable at phone width. Charts follow one set of rules: thin marks in one blue on
hairline gridlines, a value that leads the tooltip, and a table view for every chart. Standard
library only. Every piece of text that goes into a page passes through esc().
"""

from __future__ import annotations

import datetime as dt
import html
import math
from typing import Callable, Sequence


def esc(s) -> str:
    return html.escape(str(s), quote=True)


def nice_step(top: float, whole: bool = False) -> float:
    """A clean gridline step that gives two or three gridlines under top: 1, 2, 2.5 or 5 times a power
    of ten, or, for counts (whole=True), 1, 2 or 5 times a power of ten and never under 1."""
    raw = top / 3
    if whole and raw <= 1:
        return 1
    mag = 10 ** math.floor(math.log10(raw))
    steps = (1, 2, 5, 10) if whole else (1, 2, 2.5, 5, 10)
    return next(round(m * mag, 12) for m in steps if m * mag >= raw * (1 - 1e-9))


def count_text(v: float) -> str:
    return f"{v:,.0f}"


def column_chart(points: Sequence[tuple[dt.date, float]], *, caption: str, name: str, empty: str,
                 value_text: Callable[[float], str] = count_text,
                 axis_text: Callable[[float, float], str] = lambda v, step: count_text(v),
                 head: tuple[str, str] = ("Day", "Count"), whole: bool = False) -> str:
    """A column per day (points: [(date, value)], oldest first) on hairline gridlines, with a tooltip
    on each column and the same numbers in a table under "Show as a table"."""
    peak_day, peak = max(points, key=lambda p: p[1])
    if peak <= 0:
        return f'<p class="empty">{esc(empty)}</p>'
    step = nice_step(peak, whole)
    top = step * math.ceil(peak / step - 1e-9)
    lines, v = [], 0.0
    while v <= top + 1e-9:
        lines.append(f'<div class="grid" style="bottom:{v / top * 100:.2f}%"><span>{esc(axis_text(v, step))}</span></div>')
        v += step
    cols = "".join(
        f'<div class="col" tabindex="0" aria-label="{esc(f"{d:%b %d}: {value_text(val)}")}" '
        f'data-d="{d:%a %b %d}" data-v="{esc(value_text(val))}"><div class="bar" style="height:{val / top * 100:.2f}%"></div></div>'
        for d, val in points)
    rows = "".join(f'<tr><td>{d:%a %b %d}</td><td class="num">{esc(value_text(val))}</td></tr>' for d, val in reversed(points))
    summary = f"{name}: {caption.lower()}, highest {value_text(peak)} on {peak_day:%b %d}"
    return (f'<figure class="chart"><figcaption>{esc(caption)}</figcaption>'
            f'<div class="plot" role="group" aria-label="{esc(summary)}">{"".join(lines)}<div class="bars">{cols}</div></div>'
            f'<div class="xaxis"><span>{points[0][0]:%b %d}</span><span>{points[-1][0]:%b %d}</span></div>'
            f'<details><summary>Show as a table</summary><table class="data"><thead><tr><th>{esc(head[0])}</th>'
            f'<th class="num">{esc(head[1])}</th></tr></thead><tbody>{rows}</tbody></table></details></figure>')


def hbars(rows: Sequence[tuple[str, float]], *, name: str, empty: str = "None.",
          value_text: Callable[[float], str] = count_text) -> str:
    """A thin horizontal bar per row (rows: [(label, value)]), its value printed at the end."""
    if not rows:
        return f'<p class="empty">{esc(empty)}</p>'
    peak = max(v for _, v in rows) or 1
    items = "".join(
        f'<div class="hrow" role="listitem"><span class="hlabel">{esc(label)}</span>'
        f'<span class="htrack"><span class="hfill" style="width:{v / peak * 100:.2f}%"></span></span>'
        f'<span class="hval">{esc(value_text(v))}</span></div>'
        for label, v in rows)
    return f'<div class="hbars" role="list" aria-label="{esc(name)}">{items}</div>'


def table(header: Sequence[str], rows: Sequence[Sequence], *, empty: str = "None.",
          numeric: Sequence[bool] | None = None) -> str:
    """A table; a column of numbers lines up on the right (numeric says which, when some are text
    such as "4.0%"). Wide tables scroll inside their card."""
    if not rows:
        return f'<p class="empty">{esc(empty)}</p>'
    num = list(numeric) if numeric else [all(isinstance(r[i], (int, float)) for r in rows) for i in range(len(header))]
    cls = lambda i: ' class="num"' if num[i] else ""
    cell = lambda c: f"{c:,}" if isinstance(c, int) else esc(c)
    head = "".join(f"<th{cls(i)}>{esc(h)}</th>" for i, h in enumerate(header))
    body = "".join("<tr>" + "".join(f"<td{cls(i)}>{cell(c)}</td>" for i, c in enumerate(r)) + "</tr>" for r in rows)
    return f'<div class="scroll"><table class="data"><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


def tiles(items: Sequence[tuple[str, str, str]]) -> str:
    """Stat tiles: (label, value, a line under it) each."""
    return '<div class="tiles">' + "".join(
        f'<div class="tile"><div class="tlabel">{esc(label)}</div><div class="tvalue">{esc(value)}</div>'
        + (f'<div class="tsub">{esc(sub)}</div>' if sub else "") + "</div>"
        for label, value, sub in items) + "</div>"


def card(title: str, body: str, *, sub: str = "", wide: bool = False) -> str:
    """A card with a title, an optional line under it, and its body (HTML)."""
    return (f'<article class="card{" wide" if wide else ""}"><header><h2>{esc(title)}</h2>'
            + (f'<p class="for">{esc(sub)}</p>' if sub else "") + f"</header>{body}</article>")


def page(title: str, sub_html: str, body_html: str, footer_html: str = "") -> str:
    """The whole page. sub_html, body_html and footer_html are HTML, already escaped."""
    return (PAGE.replace("__TITLE__", esc(title)).replace("__SUB__", sub_html)
                .replace("__FOOTER__", f"<footer>{footer_html}</footer>" if footer_html else "")
                .replace("__BODY__", body_html))


PAGE = """<!doctype html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<meta http-equiv="Content-Security-Policy" content="default-src 'none'; style-src 'unsafe-inline'; script-src 'unsafe-inline'">
<title>__TITLE__</title>
<style>
:root {
  color-scheme: light;
  --page: #f9f9f7; --surface: #fcfcfb; --ink: #0b0b0b; --ink-2: #52514e; --muted: #898781;
  --grid: #e1e0d9; --base: #c3c2b7; --border: rgba(11,11,11,0.10); --series: #2a78d6;
  --critical: #d03b3b; --link: #1c5cab;
}
@media (prefers-color-scheme: dark) {
  :root:not([data-theme="light"]) {
    color-scheme: dark;
    --page: #0d0d0d; --surface: #1a1a19; --ink: #f0efec; --ink-2: #c3c2b7; --muted: #898781;
    --grid: #2c2c2a; --base: #383835; --border: rgba(255,255,255,0.10); --series: #3987e5;
    --critical: #d03b3b; --link: #86b6ef;
  }
}
:root[data-theme="dark"] {
  color-scheme: dark;
  --page: #0d0d0d; --surface: #1a1a19; --ink: #f0efec; --ink-2: #c3c2b7; --muted: #898781;
  --grid: #2c2c2a; --base: #383835; --border: rgba(255,255,255,0.10); --series: #3987e5;
  --critical: #d03b3b; --link: #86b6ef;
}
* { box-sizing: border-box; }
body { margin: 0; background: var(--page); color: var(--ink); font: 15px/1.45 system-ui, -apple-system, "Segoe UI", sans-serif; }
main { max-width: 1120px; margin: 0 auto; padding: 32px 16px 48px; }
h1 { font-size: 24px; margin: 0 0 4px; font-weight: 600; }
.sub { color: var(--ink-2); margin: 0 0 24px; }
.cards { display: grid; gap: 16px; grid-template-columns: repeat(auto-fill, minmax(min(100%, 340px), 1fr)); align-items: start; }
.cards { grid-auto-flow: row dense; }
.cards .wide { grid-column: 1 / -1; }
.card { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 20px; min-width: 0; }
.card header { margin-bottom: 12px; }
h2 { font-size: 17px; margin: 0; font-weight: 600; }
h3 { font-size: 13px; margin: 18px 0 6px; font-weight: 600; color: var(--ink-2); }
.for { margin: 2px 0 0; color: var(--ink-2); font-size: 13px; }
.value { font-size: 34px; font-weight: 600; margin: 0; line-height: 1.15; letter-spacing: -0.01em; }
.unit { font-size: 16px; font-weight: 500; color: var(--ink-2); letter-spacing: 0; }
.kind { margin: 6px 0 0; color: var(--ink-2); font-size: 13px; }
.chip { display: inline-block; border: 1px solid var(--base); border-radius: 999px; padding: 0 8px; margin-right: 4px; color: var(--ink); font-size: 12px; }
.status { display: flex; gap: 8px; align-items: baseline; margin: 10px 0 0; color: var(--ink-2); font-size: 13px; }
.status strong { color: var(--ink); font-weight: 600; }
.icon { flex: none; display: inline-grid; place-items: center; width: 16px; height: 16px; border-radius: 50%; font-size: 11px; font-weight: 700; color: #fff; background: var(--critical); transform: translateY(2px); }
.icon.muted { background: none; color: var(--muted); border: 1.5px solid var(--muted); }
.spend { display: grid; grid-template-columns: repeat(3, 1fr); gap: 8px; margin: 16px 0 0; }
.spend div { min-width: 0; }
.spend dt { color: var(--muted); font-size: 12px; }
.spend dd { margin: 0; font-size: 16px; font-weight: 600; }
.tiles { display: grid; gap: 16px; grid-template-columns: repeat(auto-fit, minmax(min(100%, 150px), 1fr)); margin: 0 0 16px; }
.tile { background: var(--surface); border: 1px solid var(--border); border-radius: 12px; padding: 16px 20px; min-width: 0; }
.tlabel { color: var(--ink-2); font-size: 13px; }
.tvalue { font-size: 34px; font-weight: 600; line-height: 1.15; letter-spacing: -0.01em; }
.tsub { color: var(--muted); font-size: 12px; margin-top: 2px; }
.chart { margin: 16px 0 0; }
.card header + .chart { margin-top: 0; }
.chart figcaption { color: var(--muted); font-size: 12px; margin-bottom: 8px; }
.plot { position: relative; height: 120px; margin-left: 44px; }
.grid { position: absolute; left: 0; right: 0; border-top: 1px solid var(--grid); }
.grid:first-child { border-top-color: var(--base); }
.grid span { position: absolute; right: calc(100% + 6px); top: -8px; font-size: 11px; color: var(--muted); font-variant-numeric: tabular-nums; white-space: nowrap; }
.bars { position: absolute; inset: 0; display: flex; align-items: flex-end; }
.col { flex: 1; height: 100%; display: flex; align-items: flex-end; justify-content: center; outline: none; cursor: default; }
.bar { width: min(24px, calc(100% - 2px)); background: var(--series); border-radius: 4px 4px 0 0; }
.col:hover .bar, .col:focus-visible .bar { filter: brightness(1.15); }
.col:focus-visible { box-shadow: inset 0 0 0 2px var(--link); border-radius: 4px; }
.xaxis { display: flex; justify-content: space-between; margin: 4px 0 0 44px; font-size: 11px; color: var(--muted); }
.hbars { display: grid; grid-template-columns: max-content 1fr auto; gap: 6px 10px; align-items: center; font-size: 13px; }
.hrow { display: contents; }
.hlabel { color: var(--ink-2); white-space: nowrap; }
.htrack { height: 12px; min-width: 40px; }
.hfill { display: block; height: 100%; background: var(--series); border-radius: 0 4px 4px 0; }
.hval { font-variant-numeric: tabular-nums; text-align: right; }
details { margin-top: 8px; font-size: 13px; color: var(--ink-2); }
summary { cursor: pointer; }
.scroll { overflow-x: auto; }
table.data { width: auto; border-collapse: collapse; font-size: 13px; font-variant-numeric: tabular-nums; }
details table.data { margin-top: 6px; }
table.data th, table.data td { padding: 5px 24px 5px 0; border-bottom: 1px solid var(--grid); text-align: left; white-space: nowrap; }
table.data th:last-child, table.data td:last-child { padding-right: 0; }
table.data tr:last-child td { border-bottom: none; }
table.data th { color: var(--muted); font-weight: 500; }
table.data .num { text-align: right; }
.empty { color: var(--muted); font-size: 13px; margin: 12px 0 0; }
.card header + .empty { margin-top: 0; }
.note { color: var(--muted); font-size: 12px; margin: 8px 0 0; }
.console { margin: 14px 0 0; font-size: 13px; }
a { color: var(--link); }
.tip { position: fixed; pointer-events: none; background: var(--surface); color: var(--ink-2); border: 1px solid var(--border); border-radius: 8px; padding: 6px 10px; font-size: 12px; box-shadow: 0 4px 16px rgba(0,0,0,0.12); display: none; white-space: nowrap; }
.tip strong { display: block; color: var(--ink); font-size: 14px; }
footer { margin-top: 24px; color: var(--muted); font-size: 12px; }
</style>
</head>
<body>
<main>
<h1>__TITLE__</h1>
<p class="sub">__SUB__</p>
__BODY__
__FOOTER__
</main>
<div class="tip" role="status"><strong></strong><span></span></div>
<script>
(() => {
  const tip = document.querySelector(".tip"), v = tip.firstChild, d = tip.lastChild;
  const show = (col, x, y) => {
    v.textContent = col.dataset.v; d.textContent = col.dataset.d;
    tip.style.display = "block";
    const w = tip.offsetWidth, h = tip.offsetHeight;
    tip.style.left = Math.max(8, Math.min(innerWidth - w - 8, x - w / 2)) + "px";
    tip.style.top = Math.max(8, y - h - 12) + "px";
  };
  const hide = () => { tip.style.display = "none"; };
  document.addEventListener("pointermove", e => {
    const col = e.target.closest && e.target.closest(".col");
    col ? show(col, e.clientX, e.clientY) : hide();
  });
  document.addEventListener("focusin", e => {
    const col = e.target.closest && e.target.closest(".col");
    if (!col) return hide();
    const r = col.getBoundingClientRect();
    show(col, r.left + r.width / 2, r.top);
  });
  document.addEventListener("focusout", hide);
})();
</script>
</body>
</html>
"""
