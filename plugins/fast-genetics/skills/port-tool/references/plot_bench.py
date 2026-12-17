#!/usr/bin/env python3
# SPDX-License-Identifier: GPL-3.0-or-later
"""The benchmark charts of a fast-genetics tool, in the organisation's one style.

    python3 plot_bench.py charts.json [--png DIR]     draw every chart the config lists
    python3 plot_bench.py --example DIR               write an example config and its tables to DIR

Copy this file to the tool's `validation/bench/` and leave it as it is: what differs between
tools is in the config and in the tables. It runs no benchmark. Every chart is written as
`<file>-light.svg` and `<file>-dark.svg`, 760 units wide; a second run writes the same bytes.
Needs matplotlib. `--png DIR` also writes PNGs for a quick look (drawn with whatever font
matplotlib finds, so judge the SVG in a browser); they are not committed.

The config (JSON; paths are relative to the config file):

    {"tool": "x_fast",                          the tool's name
     "out": "../../docs/img",                   where the SVG files go
     "programs": {                              every value of the tables' column `program`
        "orig":    {"name": "X 1.2.3",           "role": "original"},
        "other":   {"name": "Y 0.4.1",           "role": "other"},
        "exact":   {"name": "x_fast --exact",    "role": "exact"},
        "default": {"name": "x_fast",            "role": "default"}},
     "charts": [ ... ]}

Roles: `original` (grey), `other` (another program, amber), `exact` (the tool with its exact
mode, light blue) and `default` (the tool's default mode, the blue of the README's badges). A
tool with one mode has no `exact`; `other` is there only when another program is compared.
The name of a program is what the chart writes: give the version ("X 1.2.3").

Three types of chart.

1. "headline": ONE comparison, for the top of the README.

    {"file": "headline", "type": "headline", "table": "headline.tsv",
     "title": "One analysis of 10 regions",
     "subtitle": "10 regions against 60 genes each; LD reference of 50,000 people"}

   One horizontal bar per program, in the order original, other, exact, default; the name at
   the left in monospace, the time at the right of the bars (s, min or h), and at the far
   right "N x faster", where N = original / default is computed here, never typed. Optional
   key `cut`: true or false. A cut bar draws the original at full width with a break mark,
   and the other bars on a scale of their own; without the key, the bar is cut when the
   original is more than CUT (10) times the longest of the other bars.
   Table columns: `program` (one row per program; exactly one original and one default),
   `value` (seconds), and optionally `estimate`, which must be 0: a headline is measured.

2. "lines": time or memory against the size of the problem, in panels, two per row.

    {"file": "scaling", "type": "lines",
     "panels": [
        {"table": "people.tsv", "title": "More people",
         "subtitle": "500,000 variants, 1,000 to 50,000 people", "xlabel": "people"},
        {"table": "memory.tsv", "title": "Memory", "subtitle": "The same runs",
         "xlabel": "people", "unit": "GB"}]}

   Every panel has its own bold title and grey subtitle; ONE legend row is drawn under all
   panels. x is spaced by logarithm, with a label at every measured size (1k, 5k, 1M) where
   there is room. y is linear, its unit (s, min, h) chosen from the data, and the axis ends
   above the highest point. Keys of a panel (a key of the chart, except its title, serves
   every panel that does not set it; so does its subtitle if the chart has no title): `table`, `title`, `subtitle`, `xlabel`, `select` (only the rows whose column
   `panel` has this value), `unit` ("s" by default; "GB" or "MB" make a memory panel; any
   other word is written after the number), `kind` ("memory" makes a memory panel too),
   `yscale` ("steps": a logarithmic time axis with lines at 1 s, 10 s, 1 min, 10 min, 1 h,
   10 h, 100 h, for lines that would otherwise lie flat), `names` (program -> a name for this
   chart only). Keys of the chart: `columns` (panels per row: 2 by default, 1 for one panel),
   `plot_height` (pixels, 170 by default), and optionally `title` and `subtitle` over all the
   panels. A chart without `panels` takes its `table` and makes a panel of every value of the
   column `panel` (one panel without the column).
   A memory panel has a light grey plot, square points and the word MEMORY in its corner.
   Table columns: `program`, `x` (the size: people, variants, regions), `value` (seconds,
   or the unit), and optionally `panel`, `source` (`public` or `simulated`) and `estimate`
   (1: the original or another program was not run at this size and the value is
   extrapolated; its line is dotted, its point hollow, its end value starts with "≈", and the
   legend says "extrapolated, not run"). The tool's own rows are never extrapolated.

3. "bars" (the earlier headline): groups of bars, each bar a share of its group's original.
   Table columns: `group`, `program`, `value`, and optionally `note`, `source`, `estimate`.
   Optional keys: `unit`, `humanize` (true: seconds as s, min and h), `names`.

Simulated data are said in words, not by a marker: a table with a row whose `source` is
`simulated` needs the word "simulated" in the title or subtitle of its chart or panel, and the
script stops otherwise. Title and subtitle are the tool's to write, in plain words: what was
run and on which data (regions, people, the LD reference); the caption under the chart says
that times are computing time on one processor core.
"""
import json, logging, math, os, sys, textwrap

# ---- the style: defined once, here ----------------------------------------------------------
# Colours by role, for GitHub's light and dark page. Text is in the ink of the theme; only the
# headline's "N x" is in the blue of the tool's default mode.
THEMES = {
    "light": dict(bg="#ffffff", text="#1f2328", sub="#59636e", grid="#e7e7e4", membg="#f2f4f6", memgrid="#dadee3",
                  original="#898781", estimate="#c4c2bc", exact="#7fb2ee", default="#2a78d6", other="#c98a2b"),
    "dark": dict(bg="#0d1117", text="#f0f6fc", sub="#9198a1", grid="#30363d", membg="#171c24", memgrid="#30363d",
                 original="#898781", estimate="#55534e", exact="#1f4f8f", default="#3987e5", other="#b9802b"),
}
# Text stays text in the SVG and is drawn with the reader's own interface font.
FONT = ["-apple-system", "BlinkMacSystemFont", "Segoe UI", "Noto Sans", "Helvetica", "Arial", "sans-serif"]
MONO = ["ui-monospace", "SFMono-Regular", "SF Mono", "Menlo", "Consolas", "Liberation Mono", "monospace"]
W = 760                       # every chart is 760 units wide, the width the README shows it at
TITLE, SUB, HEAD, LABEL, TICK = 15, 13, 14, 12, 11.5      # font sizes
BAR, BAR_STEP, BAR_MAX = 18, 24, 470          # "bars": height of a bar, distance between bars, longest bar
CHAR = 6.7                    # the width allowed for a character of a 12 px label (no font is measured;
                              # the lines charts allow more, for the widest fonts of the stack)
CHAR_MONO = 7.3               # the same for 12 px monospace
CUT = 10                      # headline: cut the original's bar when it is CUT times the longest other bar
ORDER = {"original": 0, "other": 1, "exact": 2, "default": 3}
DRAW = {"original": 0, "other": 1, "default": 2, "exact": 3}    # lines: exact is drawn over default
LEGEND = {"original": 0, "other": 1, "default": 2, "exact": 3}
DOTTED = (0, (2, 4))          # an extrapolated line
DASHED = (0, (5, 5))          # the exact mode, over the default


def die(msg):
    sys.exit("plot_bench.py: " + msg)


def read_table(path):
    with open(path) as f:
        lines = [l.rstrip("\n") for l in f if l.strip() and not l.startswith("#")]
    head = lines[0].split("\t")
    rows = []
    for l in lines[1:]:
        c = l.split("\t")
        if len(c) != len(head):
            die("%s: a row with %d columns under a header of %d: %s" % (path, len(c), len(head), l))
        rows.append(dict(zip(head, c)))
    for col in ("program", "value"):
        if col not in head:
            die("%s has no column '%s'" % (path, col))
    return head, rows


def number(v):
    """Three significant digits, with thousands separated: 8,239  82.9  1.34  0.061."""
    if v >= 100 or v == int(v):
        return f"{v:,.0f}"
    if v >= 10:
        return f"{v:.1f}"
    if v >= 1:
        return f"{v:.2f}"
    return "%.2g" % v


def tick(v):
    return f"{v:,.0f}" if v >= 1000 else "%g" % v


def short(v):
    """A size on the x axis: 500, 5k, 25k, 1M, 1.5M."""
    if v >= 1e6:
        return "%gM" % (v / 1e6)
    if v >= 1e3:
        return "%gk" % (v / 1e3)
    return "%g" % v


def duration(s):
    """A time as a reader says it: 0.4 s, 91 s, 14 min, 2.5 h, 21 h."""
    if s < 10:
        return "%s s" % number(s)
    if s < 120:
        return "%.0f s" % s
    if s < 5400:
        return "%.0f min" % (s / 60)
    h = s / 3600
    return ("%.1f h" if h < 10 else "%s h") % (h if h < 10 else f"{h:,.0f}")


def amount(v, ch, short=False):
    unit = ch.get("unit", "s")
    if ch.get("humanize") and unit == "s":
        if short:                      # an axis: 10 s, 1 min, 10 min, 1 h
            return "%g h" % (v / 3600) if v >= 3600 else "%g min" % (v / 60) if v >= 60 else "%g s" % v
        return duration(v)
    return "%s %s" % (tick(v) if short else number(v), unit)


def ratio(orig, v):
    r = orig / v
    if abs(r - 1) < 0.005:
        return "the same"
    if r > 1:
        return ("%.0f times less" if r >= 9.95 else "%.1f times less") % r
    return ("%.0f times more" if 1 / r >= 9.95 else "%.2f times more") % (1 / r)


def wrap(s, width, size):
    """Lines of at most `width` pixels for text of `size` px (a character is taken as 0.56 em)."""
    return textwrap.wrap(s, max(10, int(width / (0.56 * size)))) if s else []


class Canvas:
    """A figure of W x H pixels with the origin at the top left, as an SVG is written by hand."""

    def __init__(self, height, theme, title, tool):
        import matplotlib
        matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        logging.getLogger("matplotlib.font_manager").setLevel(logging.ERROR)
        plt.rcParams.update({"svg.fonttype": "none", "svg.hashsalt": tool, "font.family": FONT, "font.sans-serif": [],
                             "font.monospace": [], "path.simplify": False, "lines.scale_dashes": False})
        self.plt, self.t, self.h, self.title = plt, THEMES[theme], height, title
        self.fig = plt.figure(figsize=(W / 72, height / 72), dpi=72, facecolor=self.t["bg"])
        self.ax = self.fig.add_axes([0, 0, 1, 1])
        self.ax.set_xlim(0, W)
        self.ax.set_ylim(height, 0)
        self.ax.axis("off")

    def text(self, x, y, s, size=LABEL, color="text", weight=400, anchor="left", mono=False):
        # anchored at the baseline, so that no position depends on a font's measures
        self.ax.text(x, y, s, fontsize=size, color=self.t[color], fontweight=weight, ha=anchor, va="baseline",
                     fontfamily=MONO if mono else FONT)

    def rect(self, x, y, w, h, color, r=3):
        from matplotlib.patches import FancyBboxPatch
        r = min(r, w / 2, h / 2)
        self.ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0,rounding_size=%g" % r, linewidth=0, facecolor=self.t[color]))

    def poly(self, pts, color):
        from matplotlib.patches import Polygon
        self.ax.add_patch(Polygon(pts, closed=True, linewidth=0, facecolor=self.t[color]))

    def line(self, xs, ys, color, width=2, style="-", cap="butt"):
        self.ax.plot(xs, ys, color=self.t[color], linewidth=width, linestyle=style, solid_capstyle="butt",
                     dash_capstyle=cap, solid_joinstyle="round")

    def dot(self, x, y, color, hollow=False, square=False):
        from matplotlib.patches import Circle, Rectangle
        if hollow:                     # an extrapolated point: hollow, with a dotted border
            kw = dict(facecolor=self.t["bg"], edgecolor=self.t[color], linewidth=1.5, linestyle=(0, (1.6, 1.6)))
            self.ax.add_patch(Rectangle((x - 4, y - 4), 8, 8, **kw) if square else Circle((x, y), 4.2, **kw))
        elif square:
            self.ax.add_patch(Rectangle((x - 3.5, y - 3.5), 7, 7, linewidth=0, facecolor=self.t[color]))
        else:
            self.ax.add_patch(Circle((x, y), 3.2, linewidth=0, facecolor=self.t[color]))

    def save(self, out, name, theme, png):
        os.makedirs(out, exist_ok=True)
        path = os.path.join(out, "%s-%s.svg" % (name, theme))
        self.fig.savefig(path, facecolor=self.t["bg"], metadata={"Date": None, "Creator": None, "Title": self.title})
        with open(path) as f:          # the keywords for the system's fonts are not names: unquote them
            svg = f.read().replace("'-apple-system', 'BlinkMacSystemFont'", "-apple-system, BlinkMacSystemFont")
            svg = svg.replace("'ui-monospace'", "ui-monospace").replace("'sans-serif'", "sans-serif").replace("'monospace'", "monospace")
        with open(path, "w") as f:
            f.write(svg)
        if png:
            os.makedirs(png, exist_ok=True)
            self.fig.savefig(os.path.join(png, "%s-%s.png" % (name, theme)), dpi=144, facecolor=self.t["bg"])
        self.plt.close(self.fig)


def head(c, ch):
    c.text(0, 22, ch["title"], 17, weight=600)
    c.text(0, 44, ch["subtitle"], SUB, "sub")


def program(cfg, ch, key, table):
    if key not in cfg["programs"]:
        die("%s: the program '%s' is not in the config's \"programs\"" % (table, key))
    p = cfg["programs"][key]
    if p.get("role") not in ORDER:
        die("the role of '%s' must be one of %s" % (key, ", ".join(ORDER)))
    return ch.get("names", {}).get(key, p["name"]), p["role"]


def flag(row, col):
    return row.get(col, "") in ("1", "true", "TRUE", "yes")


def check_words(said, rows, table, where):
    for r in rows:
        if r.get("source", "") not in ("", "public", "simulated"):
            die("%s: source must be public or simulated, not '%s'" % (table, r["source"]))
    if any(r.get("source") == "simulated" for r in rows) and "simulated" not in said.lower():
        die("%s has simulated rows: the title or the subtitle of %s must say \"simulated\"" % (table, where))


# ---- the headline: one comparison, the original's bar cut when it is very long ----------------

def headline(cfg, ch, base, out, png):
    table = os.path.join(base, ch["table"])
    _, rows = read_table(table)
    check_words(ch["title"] + " " + ch["subtitle"], rows, table, "'%s'" % ch["file"])
    bars_ = []
    for r in rows:
        if flag(r, "estimate"):
            die("%s: a headline shows measurements only, and the row of '%s' is an estimate" % (table, r["program"]))
        name, role = program(cfg, ch, r["program"], table)
        if any(b["role"] == role for b in bars_):
            die("%s: two rows of the role '%s'; a headline is one comparison" % (table, role))
        v = float(r["value"])
        if not v > 0:
            die("%s: the value of '%s' must be above 0" % (table, r["program"]))
        bars_.append(dict(name=name, role=role, value=v))
    roles = {b["role"]: b for b in bars_}
    if "original" not in roles or "default" not in roles:
        die("%s: a headline needs a row of the original and one of the default mode" % table)
    bars_.sort(key=lambda b: ORDER[b["role"]])
    orig, rest = roles["original"]["value"], [b["value"] for b in bars_ if b["role"] != "original"]
    cut = ch.get("cut", orig > CUT * max(rest))
    if cut and orig <= max(rest):
        die("%s: the original's bar is not the longest, it cannot be cut" % table)
    n = orig / roles["default"]["value"]
    big, word = (f"{n:,.0f}" if n >= 9.95 else "%.1f" % n, "faster") if n >= 1 else ("%.1f" % (1 / n), "slower")
    big += "×"
    tit, sub = wrap(ch["title"], W, TITLE * 1.04), wrap(ch["subtitle"], W, SUB)
    labw = max(len(b["name"]) for b in bars_) * CHAR_MONO
    valw = max(len(duration(b["value"])) for b in bars_) * 8.2
    bigw = max(len(big) * 22, 70)
    x0, x1 = labw + 12, W - bigw - 28 - valw          # the track of the bars
    if x1 - x0 < 200:
        die("%s: the names of the programs are too long for the chart" % table)
    top = 20 * len(tit) + 20 + 18 * len(sub)
    full = x1 - x0
    scale = full / orig if not cut else 0.75 * full / max(rest)
    yc = top + (len(bars_) * BAR_STEP + 2) / 2         # the middle of the bars
    height = int(max(top + len(bars_) * BAR_STEP + 2, yc + 30) + 8)
    for theme in THEMES:
        c = Canvas(height, theme, ch["title"], cfg["tool"])
        for i, s in enumerate(tit):
            c.text(0, 18 + 20 * i, s, TITLE, weight=600)
        for i, s in enumerate(sub):
            c.text(0, 18 + 20 * len(tit) + 18 * i, s, SUB, "sub")
        for k, b in enumerate(bars_):
            y = top + 4 + k * BAR_STEP + 2
            w = full if (cut and b["role"] == "original") else max(3, scale * b["value"])
            c.rect(x0, y, w, 16, b["role"], r=2)
            if cut and b["role"] == "original":        # the break mark: a slanted gap in the bar
                bx = x0 + 0.88 * full
                c.poly([(bx, y + 19), (bx + 7, y + 19), (bx + 13, y - 3), (bx + 6, y - 3)], "bg")
            c.text(labw, y + 12, b["name"], LABEL, "sub", anchor="right", mono=True)
            c.text(x1 + 10, y + 12.5, duration(b["value"]), 13, weight=600 if b["role"] == "default" else 400)
        c.text(W - 2, yc + 6, big, 34, "default", weight=600, anchor="right")
        c.text(W - 2, yc + 26, word, SUB, "sub", anchor="right")
        c.save(out, ch["file"], theme, png)


# ---- "bars": groups of horizontal bars, each a share of the original's ------------------------

def bars(cfg, ch, base, out, png):
    table = os.path.join(base, ch["table"])
    _, rows = read_table(table)
    for r in rows:
        if r.get("source", "") not in ("", "public", "simulated"):
            die("%s: source must be public or simulated, not '%s'" % (table, r["source"]))
    groups = []
    for r in rows:
        if not groups or groups[-1]["name"] != r["group"]:
            groups.append(dict(name=r["group"], note=r.get("note", ""), simulated=r.get("source") == "simulated", bars=[]))
        name, role = program(cfg, ch, r["program"], table)
        groups[-1]["bars"].append(dict(name=name, role=role, value=float(r["value"]), estimate=flag(r, "estimate")))
    scale = BAR_MAX
    for g in groups:
        orig = [b for b in g["bars"] if b["role"] == "original"]
        if len(orig) != 1:
            die("%s: the group '%s' needs exactly one row of an original" % (table, g["name"]))
        g["bars"].sort(key=lambda b: ORDER[b["role"]])
        if g["simulated"] and "simulated" not in g["name"].lower():
            g["name"] += " (simulated)"
        for b in g["bars"]:
            b["share"] = b["value"] / orig[0]["value"]
            b["label"] = "%s %s" % (b["name"], amount(b["value"], ch)) + (" (estimate)" if b["estimate"] else "")
            if b["role"] != "original":
                b["label"] += " (%s)" % ratio(orig[0]["value"], b["value"])
            # one scale for the whole chart: the longest bar with its label still fits
            scale = min(scale, (W - 12 - CHAR * 1.06 * len(b["label"])) / b["share"])
    top = 64
    height = top + sum(32 + BAR_STEP * len(g["bars"]) for g in groups) - 14
    for theme in THEMES:
        c = Canvas(height, theme, ch["title"], cfg["tool"])
        head(c, ch)
        y = top
        for g in groups:
            c.text(0, y + 12, g["name"], HEAD, weight=600)
            if g["note"]:
                c.text(W, y + 12, g["note"], LABEL, "sub", anchor="right")
            for k, b in enumerate(g["bars"]):
                w = max(3, scale * b["share"])
                yy = y + 20 + k * BAR_STEP
                c.rect(0, yy, w, BAR, "estimate" if b["estimate"] and b["role"] == "original" else b["role"])
                c.text(w + 8, yy + 13, b["label"], LABEL, weight=600 if b["role"] == "default" else 400)
            y += 32 + BAR_STEP * len(g["bars"])
        c.save(out, ch["file"], theme, png)


# ---- "lines": panels of time or memory against the size of the problem ------------------------

STEPS = [(0.1, "0.1 s"), (1, "1 s"), (10, "10 s"), (60, "1 min"), (600, "10 min"), (3600, "1 h"),
         (36000, "10 h"), (360000, "100 h"), (3600000, "1,000 h")]


def y_axis(hi, lo, pan):
    """(ticks as (value, label), value -> 0..1 from the bottom). A linear axis from 0 to a round
    number above the highest point; or, with yscale "steps", a logarithmic axis on STEPS."""
    if pan["yscale"] == "steps":
        if pan["unit"] != "s":
            die("yscale \"steps\" is for times, not for %s" % pan["unit"])
        a = max([i for i, (v, _) in enumerate(STEPS) if v <= lo * 1.0000001] or [0])
        b = min([i for i, (v, _) in enumerate(STEPS) if v >= hi * 1.4] or [len(STEPS) - 1])
        b = max(b, a + 1)
        la, lb = math.log10(STEPS[a][0]), math.log10(STEPS[b][0])
        return STEPS[a:b + 1], lambda v: (math.log10(v) - la) / (lb - la)
    if pan["unit"] == "s":
        u, name = (3600, "h") if hi >= 7200 else (60, "min") if hi >= 120 else (1, "s")
    else:
        u, name = 1, pan["unit"]
    m = hi / u
    steps = [k * 10.0 ** e for e in range(-4, 10) for k in (1, 2, 5)]
    step = next(q for q in steps if m / q <= 5)
    top = math.ceil(m * 1.1 / step) * step               # ends above the highest point, never at it
    ticks = [(i * step * u, "%s %s" % (tick(round(i * step, 6)), name)) for i in range(int(round(top / step)) + 1)]
    return ticks, lambda v: v / (top * u)


def spread(ys, gap, lo, hi):
    """Label positions: each at its point, pushed apart to `gap` pixels, kept within lo..hi."""
    order = sorted(range(len(ys)), key=lambda i: (ys[i], i))
    pos = [ys[i] for i in order]
    for _ in range(200):
        for a in range(len(pos) - 1):
            d = pos[a + 1] - pos[a]
            if d < gap:
                pos[a] -= (gap - d) / 2
                pos[a + 1] += (gap - d) / 2
        shift = max(0, lo - pos[0]) - max(0, pos[-1] - hi)
        pos = [p + shift for p in pos]
    out = [0.0] * len(ys)
    for k, i in enumerate(order):
        out[i] = pos[k]
    return out


def panels_of(cfg, ch, base):
    """The panels of a line chart, each with its series read and checked."""
    keys = ("table", "title", "subtitle", "xlabel", "unit", "kind", "yscale", "names", "select")
    if "panels" in ch:
        own = ("title", "subtitle") if ch.get("title") else ("title",)      # what the chart says above all panels
        specs = [dict({k: ch[k] for k in keys if k in ch and k not in own}, **p) for p in ch["panels"]]
    else:
        if "table" not in ch:
            die("the chart '%s' has neither \"panels\" nor \"table\"" % ch["file"])
        head_, rows = read_table(os.path.join(base, ch["table"]))
        names = []
        for r in rows:
            if r.get("panel", "") not in names:
                names.append(r.get("panel", ""))
        specs = [dict({k: ch[k] for k in keys if k in ch and k not in ("title", "subtitle")},
                      title=n, subtitle="", select=n if "panel" in head_ else None) for n in names]
    panels = []
    for p in specs:
        if "table" not in p:
            die("a panel of '%s' has no \"table\"" % ch["file"])
        table = os.path.join(base, p["table"])
        _, rows = read_table(table)
        if p.get("select") is not None:
            rows = [r for r in rows if r.get("panel", "") == p["select"]]
            if not rows:
                die("%s: no row has panel = '%s'" % (table, p["select"]))
        check_words(" ".join([ch.get("title", ""), ch.get("subtitle", ""), p.get("title", ""), p.get("subtitle", "")]),
                    rows, table, "the chart '%s' or of its panel" % ch["file"])
        unit = p.get("unit", "s")
        memory = p.get("kind") == "memory" or unit in ("GB", "MB")
        if p.get("kind") == "memory" and unit == "s":
            die("the memory panel '%s' needs a \"unit\" (GB or MB)" % p.get("title", ""))
        series = {}
        for r in rows:
            name, role = program(cfg, p, r["program"], table)
            v = float(r["value"])
            if not v > 0:
                die("%s: a value must be above 0, not %s" % (table, r["value"]))
            est = flag(r, "estimate")
            if est and role not in ("original", "other"):
                die("%s: a row of '%s' is marked as an estimate; the tool's own times are measured, never extrapolated"
                    % (table, r["program"]))
            series.setdefault(r["program"], dict(name=name, role=role, pts=[]))["pts"].append((float(r["x"]), v, est))
        for s in series.values():
            s["pts"].sort()
            seen = False
            for x, v, e in s["pts"]:
                if seen and not e:
                    die("%s: '%s' has a measured point after an extrapolated one" % (table, s["name"]))
                seen = seen or e
            if s["pts"][0][2]:
                die("%s: '%s' has no measured point before its extrapolated ones" % (table, s["name"]))
        panels.append(dict(title=p.get("title", ""), subtitle=p.get("subtitle", ""), xlabel=p.get("xlabel", ""),
                           unit=unit, memory=memory, yscale=p.get("yscale", "linear"), series=series))
    return panels


def end_text(v, pan):
    return duration(v) if pan["unit"] == "s" else "%s %s" % (number(v), pan["unit"])


def lines(cfg, ch, base, out, png):
    panels = panels_of(cfg, ch, base)
    ncol = int(ch.get("columns", 2 if len(panels) > 1 else 1))
    gap = 28
    cell_w = (W - gap * (ncol - 1)) / ncol
    plot_h = int(ch.get("plot_height", 170))
    # the chart's own title, if any, then rows of panels, then one legend
    top = 0
    ctit, csub = wrap(ch.get("title", ""), W, TITLE * 1.04), wrap(ch.get("subtitle", ""), W, SUB)
    if ctit:
        top = 20 * len(ctit) + 10 + 18 * len(csub) + 10
    for pan in panels:
        pan["tlines"] = wrap(pan["title"], cell_w, TITLE * 1.04)
        pan["slines"] = wrap(pan["subtitle"], cell_w, SUB)
    rows_ = [panels[i:i + ncol] for i in range(0, len(panels), ncol)]
    y = top
    for row in rows_:
        hh = max(20 * len(p["tlines"]) + 18 * len(p["slines"]) for p in row)
        for p in row:
            p["y"], p["y1"] = y, y + hh + 12
        y += hh + 12 + plot_h + 46 + 14
    # the legend, under all panels
    seen = {}
    for pan in panels:
        for s in pan["series"].values():
            seen.setdefault(s["role"], s["name"])
    extrap = any(p[2] for pan in panels for s in pan["series"].values() for p in s["pts"])
    entries = [(seen[r], r) for r in sorted(seen, key=LEGEND.get)] + ([("extrapolated, not run", "extrap")] if extrap else [])
    items, lx, lrow = [], 0, 0
    for name, role in entries:
        w = 24 + 7.6 * len(name) + 20
        if lx + w - 22 > W and lx > 0:
            lx, lrow = 0, lrow + 1
        items.append((lx, lrow, name, role))
        lx += w
    ly = y + 4
    height = int(ly + 20 * lrow + 10)
    for theme in THEMES:
        c = Canvas(height, theme, ch.get("title") or " / ".join(p["title"] for p in panels), cfg["tool"])
        for i, s in enumerate(ctit):
            c.text(0, 18 + 20 * i, s, TITLE, weight=600)
        for i, s in enumerate(csub if ctit else []):
            c.text(0, 18 + 20 * len(ctit) + 18 * i, s, SUB, "sub")
        for i, pan in enumerate(panels):
            panel(c, pan, (i % ncol) * (cell_w + gap), cell_w, plot_h)
        for x, row, name, role in items:
            yy = ly + 20 * row
            if role == "extrap":
                c.line([x, x + 18], [yy - 4, yy - 4], "original", width=2.2, style=DOTTED)
            else:
                c.line([x, x + 18], [yy - 4, yy - 4], "default" if role == "exact" else role, width=3)
                if role == "exact":
                    c.line([x, x + 18], [yy - 4, yy - 4], "exact", width=3, style=DASHED)
            c.text(x + 24, yy, name, SUB, "sub")
        c.save(out, ch["file"], theme, png)


def panel(c, pan, px, cw, plot_h):
    ser = sorted(pan["series"].values(), key=lambda s: DRAW[s["role"]])
    y = pan["y"]
    for i, s in enumerate(pan["tlines"]):
        c.text(px, y + 14 + 20 * i, s, TITLE, weight=600)
    for i, s in enumerate(pan["slines"]):
        c.text(px, y + 14 + 20 * len(pan["tlines"]) + 18 * i, s, SUB, "sub")
    vals = [p[1] for s in ser for p in s["pts"]]
    ticks, fy0 = y_axis(max(vals), min(vals), pan)
    ends = [("≈ " if s["pts"][-1][2] else "") + end_text(s["pts"][-1][1], pan) for s in ser]
    x0 = px + 14 + 7.0 * max(len(t[1]) for t in ticks)
    x1 = px + cw - 26 - 7.8 * max(len(e) for e in ends)
    y0, y1 = pan["y1"] + plot_h, pan["y1"]             # bottom and top of the plot
    xs = sorted({p[0] for s in ser for p in s["pts"]})
    lx = (math.log10(xs[0]), math.log10(xs[-1])) if len(xs) > 1 else (math.log10(xs[0]) - 0.5, math.log10(xs[0]) + 0.5)
    fx = lambda v: x0 + (math.log10(v) - lx[0]) / (lx[1] - lx[0]) * (x1 - x0)
    fy = lambda v: y0 - fy0(v) * (y0 - y1)
    grid = "memgrid" if pan["memory"] else "grid"
    if pan["memory"]:
        c.rect(x0 - 6, y1 - 6, x1 - x0 + 12, y0 - y1 + 6, "membg", r=0)
        c.text(x0 + 2, y1 + 10, "MEMORY", 10.5, "sub", weight=600)
    for v, lab in ticks:
        c.line([x0 - 6, x1 + 6], [fy(v), fy(v)], grid, width=1)
        c.text(x0 - 12, fy(v) + 4, lab, TICK, "sub", anchor="right")
    # a label at every measured size, from the right, left out where it would run into the next
    last = 1e9
    for v in reversed(xs):
        lab, x = short(v), fx(v)
        half = CHAR * len(lab) / 2
        if x + half < last - 8:
            c.text(x, y0 + 18, lab, TICK, "sub", anchor="center")
            last = x - half
    if pan["xlabel"]:
        c.text((x0 + x1) / 2, y0 + 38, pan["xlabel"], LABEL, "sub", anchor="center")
    for s in ser:
        meas = [p for p in s["pts"] if not p[2]]
        est = [p for p in s["pts"] if p[2]]
        if s["role"] == "exact":
            c.line([fx(p[0]) for p in meas], [fy(p[1]) for p in meas], "exact", width=2.2, style=DASHED)
        else:
            c.line([fx(p[0]) for p in meas], [fy(p[1]) for p in meas], s["role"], width=2.2)
        if est:
            e = meas[-1:] + est
            c.line([fx(p[0]) for p in e], [fy(p[1]) for p in e], s["role"], width=2.2, style=DOTTED, cap="round")
    for s in sorted(ser, key=lambda s: ORDER[s["role"]]):     # points: the default's over the exact's
        for p in s["pts"]:
            c.dot(fx(p[0]), fy(p[1]), s["role"], hollow=p[2], square=pan["memory"])
    # the last value of every line, in the margin at the right, with a square in the line's colour
    at = spread([fy(s["pts"][-1][1]) for s in ser], 15, y1 + 4, y0)
    for s, e, yy in zip(ser, ends, at):
        c.rect(x1 + 12, yy - 4, 8, 8, s["role"], r=2)
        c.text(x1 + 24, yy + 4.5, e, LABEL, weight=600 if s["role"] == "default" else 400)


# ---- an example, for a new tool to start from -------------------------------------------------

def _rows(cols, data):
    return "\t".join(cols) + "\n" + "".join("\t".join(str(v) for v in r) + "\n" for r in data)


def _ladder(sizes, series):
    """Rows program, x, value, estimate from {program: [values]}; a value in a list is extrapolated."""
    out = []
    for p, vs in series.items():
        for n, v in zip(sizes, vs):
            out.append((p, n, v[0] if isinstance(v, list) else v, 1 if isinstance(v, list) else 0))
    return out


EXAMPLE = {
    "charts.json": json.dumps({
        "tool": "x_fast", "out": "img",
        "programs": {"orig": {"name": "X 1.2.3", "role": "original"}, "other": {"name": "Y 0.4.1", "role": "other"},
                     "exact": {"name": "x_fast --exact", "role": "exact"}, "default": {"name": "x_fast", "role": "default"}},
        "charts": [
            {"file": "headline", "type": "headline", "table": "headline.tsv",
             "title": "One GWAS against every gene of 10 data sets (numbers made up for the example)",
             "subtitle": "10 regions, each against every gene in 10 data sets; simulated LD reference of 50,000 people"},
            {"file": "scaling-time", "type": "lines", "panels": [
                {"table": "traits.tsv", "title": "More traits (made-up numbers)", "yscale": "steps",
                 "subtitle": "One region against 1 to 500 genes, LD reference of 50,000 people",
                 "xlabel": "traits compared with the region"},
                {"table": "reference.tsv", "title": "Larger LD reference (made-up numbers)",
                 "subtitle": "One region against 60 genes, 1,000 to 200,000 people in the reference",
                 "xlabel": "people in the LD reference"}]},
            {"file": "scaling-people", "type": "lines", "xlabel": "people", "table": "people.tsv",
             "subtitle": "500,000 simulated variants, 1,000 to 50,000 people",
             "panels": [{"title": "More people (made-up numbers)", "select": "time", "yscale": "steps"},
                        {"title": "Memory (made-up numbers)", "select": "memory", "unit": "GB"}]}]}, indent=1) + "\n",
    "headline.tsv": _rows(("program", "value"), [("orig", 74880), ("other", 2100), ("exact", 346), ("default", 91)]),
    "traits.tsv": _rows(("program", "x", "value", "estimate"), _ladder(
        (1, 5, 20, 60, 200, 500),
        {"orig": [220, 1320, 6000, 18300, [60000], [146880]], "exact": [8, 25, 90, 260, 850, 2100],
         "default": [3, 6, 15, 36, 110, 260]})),
    "reference.tsv": _rows(("program", "x", "value", "estimate"), _ladder(
        (1000, 5000, 10000, 25000, 50000, 100000, 200000),
        {"orig": [60, 300, 640, 1700, 3660, 7600, 16000], "exact": [20, 90, 190, 500, 1100, 2300, 4800],
         "default": [8, 40, 85, 220, 480, 1000, 2100]})),
    "people.tsv": _rows(("panel", "program", "x", "value", "estimate", "source"), [
        (pn, p, n, v, e, "simulated") for pn, data in (
            ("time", _ladder((1000, 5000, 10000, 20000, 50000),
                             {"orig": [295, 6600, 27300, [120000], [750000]], "other": [12, 270, 1100, 4300, 27000],
                              "exact": [2.6, 52, 208, 816, 5100], "default": [2.5, 50, 200, 785, 4900]})),
            ("memory", _ladder((1000, 5000, 10000, 20000, 50000),
                               {"orig": [0.1, 1.5, 6, [24], [150]], "other": [0.1, 1.8, 7.2, 29, 180],
                                "exact": [0.024, 0.24, 0.96, 3.8, 24], "default": [0.02, 0.2, 0.8, 3.2, 20]})))
        for p, n, v, e in data]),
}


def main():
    a = sys.argv[1:]
    if len(a) == 2 and a[0] == "--example":
        os.makedirs(a[1], exist_ok=True)
        for name, text in EXAMPLE.items():
            with open(os.path.join(a[1], name), "w") as f:
                f.write(text)
        print("wrote %s; draw it with: python3 %s %s" % (", ".join(EXAMPLE), sys.argv[0], os.path.join(a[1], "charts.json")))
        return
    png = None
    if "--png" in a:
        i = a.index("--png")
        if i + 1 >= len(a):
            die("--png needs a directory")
        png = a[i + 1]
        del a[i:i + 2]
    if len(a) != 1 or a[0].startswith("-"):
        die("usage: plot_bench.py charts.json [--png DIR]   or   plot_bench.py --example DIR")
    with open(a[0]) as f:
        cfg = json.load(f)
    base = os.path.dirname(os.path.abspath(a[0]))
    out = os.path.join(base, cfg.get("out", "."))
    kinds = {"headline": headline, "bars": bars, "lines": lines}
    for ch in cfg["charts"]:
        for key in ("file", "type"):
            if key not in ch:
                die("a chart of the config has no \"%s\"" % key)
        if ch["type"] not in kinds:
            die("the type of a chart is headline, lines or bars, not '%s'" % ch["type"])
        if ch["type"] != "lines":
            for key in ("table", "title", "subtitle"):
                if key not in ch:
                    die("the chart '%s' has no \"%s\"" % (ch["file"], key))
        kinds[ch["type"]](cfg, ch, base, out, png)
        print("%s-light.svg, %s-dark.svg" % (ch["file"], ch["file"]))


if __name__ == "__main__":
    main()
