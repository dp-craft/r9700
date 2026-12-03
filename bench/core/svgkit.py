#!/usr/bin/env python3
"""svgkit.py — shared SVG primitives for ARTICLE figures (K2 of docs/analysis/2026-11-24-1300-article-figure-tooling-plan.md).

Used by bench/core/figures.py (and by any later article-figure form). The campaign renderers (report.py,
make_charts*.py, kld_charts.py) are NOT ported onto this module (plan §4.3: their committed outputs stay
byte-stable). Stdlib only.

What it gives a form:
  - theme tokens: the report.py/make_charts.py CSS variables (--surface --ink --ink2 --muted --grid --axis
    --s1..--s8, plus --grey for a baseline series). Article output carries a dark block under
    `prefers-color-scheme: dark`; FEED output is light only (no dark block at all, plan §5.3, C13).
  - presets (plan §5.3, owner O6/O8 2026-11-24):
        article    640 px wide, height grows, theme-aware, every text >= 14 px
        feed-1x1   540x540 logical (1080x1080 at scale 2), light only, "Noto Sans"
        feed-4x5   540x675 logical (1080x1350 at scale 2), light only, "Noto Sans"
    with per-role font sizes and ENFORCED minimums (title 28, subtitle 16, ticks 16, labels/values 17,
    footer 15 on feed), stroke, dot radius, bar height and safe margin.
  - Canvas: the frame (title wrapped to <= 2 lines, subtitle, provenance footer, alt text as the SVG's
    <title>/<desc> with aria-labelledby, and returned as text), text that refuses a font below the
    preset minimum and refuses to run outside the safe margin (LayoutError, never silent overflow).
  - text_w / gutter / wrap: the headless-Chrome-calibrated width estimate from bench/quality/make_charts.py
    (same glyph classes and constants; test_svgkit.py pins parity).
  - ticks: nice linear ticks (1/2/2.5/5 x 10^n) and log ticks (decades, plus 2 and 5 inside <= 2 decades).
  - marks: bar, reference line (vertical, thin solid --ink2, labelled; ref_hline: the horizontal one for a
    vertical value axis), reference tick (short thin solid --ink2
    mark with label), rep dots (one circle per measured repetition, each with a <title> tooltip), dot (solid or
    hollow state marker), polyline (dashed for a model line), vline (crossing / marker line), mean tick (always
    solid), y axis, legend (swatch / dash / hollow / solid + direct text). ONE INFERRED convention: derived
    marks are drawn lighter with a dashed outline (bars, segments), dashed (lines) or hollow (dots) and carry
    data-provenance="INFERRED". Reference marks are written values, not data: they never use that style (their
    label carries their provenance), so the INFERRED key never describes them.
  - fmt_tick prints a true minus (U+2212) for a negative tick, as the articles print it.
  - an overlap check at render(): two text boxes drawn on top of each other are a LayoutError.

Every data mark gets a <title> (tooltip) and a data-kind attribute so tests can find it.
"""
import math

# validated categorical slots (light / dark) — identical to report.py / make_charts.py
SLOT_L = ["#2a78d6", "#1baf7a", "#eda100", "#008300", "#4a3aa7", "#e34948", "#e87ba4", "#eb6834"]
SLOT_D = ["#3987e5", "#199e70", "#c98500", "#008300", "#9085e9", "#e66767", "#d55181", "#d95926"]
THEME_L = {"surface": "#fcfcfb", "ink": "#0b0b0b", "ink2": "#52514e", "muted": "#898781", "grid": "#e1e0d9",
           "axis": "#c3c2b7", "grey": "#a3a29b"}
THEME_D = {"surface": "#1a1a19", "ink": "#fff", "ink2": "#c3c2b7", "muted": "#898781", "grid": "#2c2c2a",
           "axis": "#383835", "grey": "#6e6d67"}

FONT_ARTICLE = "'Noto Sans',system-ui,-apple-system,'Segoe UI',sans-serif"
FONT_FEED = "'Noto Sans',sans-serif"          # pinned (O6); svg2png refuses a box without it

ROLES = ("title", "subtitle", "label", "value", "tick", "axis", "note", "footer")
ROLE_CLASS = {"title": "t", "subtitle": "lab", "label": "lab", "value": "val", "tick": "lab", "axis": "lab",
              "note": "lab", "footer": "lab"}


def _feed(height):
    sizes = {"title": 28, "subtitle": 16, "label": 17, "value": 18, "tick": 16, "axis": 16, "note": 17, "footer": 15}
    mins = {"title": 28, "subtitle": 16, "label": 17, "value": 17, "tick": 16, "axis": 16, "note": 17, "footer": 15}
    return dict(width=540, height=height, dark=False, font=FONT_FEED, margin=24, sizes=sizes, mins=mins,
                title_lines=2, subtitle_lines=2, footer_lines=3, stroke=2.0, dot_r=6.0, bar_h=34, bar_min=28,
                row_gap=10, group_gap=14, min_plot=150, min_panel_plot=110, max_series=3)


PRESETS = {
    "article": dict(width=640, height=None, dark=True, font=FONT_ARTICLE, margin=16,
                    sizes={"title": 18, "subtitle": 14, "label": 14, "value": 14, "tick": 14, "axis": 14,
                           "note": 14, "footer": 14},
                    mins={r: 14 for r in ROLES},
                    title_lines=2, subtitle_lines=3, footer_lines=4, stroke=1.5, dot_r=4.5, bar_h=22, bar_min=18,
                    row_gap=6, group_gap=12, min_plot=180, min_panel_plot=120, max_series=8),
    "feed-1x1": _feed(540),
    "feed-4x5": _feed(675),
}
for _n, _p in PRESETS.items():
    _p["name"] = _n


INFERRED_OPACITY = 0.45        # derived (INFERRED) bars: lighter fill + dashed outline


class LayoutError(Exception):
    """A label, font or block does not fit the preset. Callers report it and exit non-zero; never draw it anyway."""


# ============================================================ text
def esc(s):
    return (str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
            .replace('"', "&quot;"))


_W_NARROW = set("iljtfrI.-_ '()[]|!;:,")
_W_WIDE = set("MWmw@%")


def text_w(s, fs):
    """Approximate rendered width of `s` at font-size `fs` (px). Per-glyph-class advances calibrated against
    headless-Chrome renders (Noto Sans via system-ui on this box) in bench/quality/make_charts.py; the 1.08
    factor is slack: over-reserving costs a few px, under-reserving clips a label. Bold text: pass bold=True
    to text_wb."""
    s = str(s)
    w = sum(0.31 if c in _W_NARROW else 0.95 if c in _W_WIDE
            else 0.70 if c.isupper() else 0.60 for c in s)
    return fs * w * 1.08


def text_wb(s, fs):
    """Bold (font-weight 600) width: ~6% wider than regular in Noto Sans; reserve that."""
    return text_w(s, fs) * 1.06


def gutter(labels, fs, pad=8, lo=0):
    """Label column wide enough for the LONGEST label — never a fixed guess, never truncation."""
    return max(lo, int(math.ceil(max([text_w(l, fs) for l in labels] + [0]) + pad)))


def wrap(s, max_w, fs, max_lines=None, what="text", bold=False):
    """Greedy word wrap to `max_w` px at `fs`. A word wider than the box, or more than `max_lines` lines,
    is a LayoutError (the caller shortens the text in the spec)."""
    meas = text_wb if bold else text_w
    words = str(s).split()
    lines, cur = [], ""
    for w in words:
        if meas(w, fs) > max_w:
            raise LayoutError(f"{what}: the word {w!r} ({meas(w, fs):.0f} px at {fs}px) is wider than its "
                              f"{max_w:.0f} px box; shorten it in the spec (short_labels / a shorter text)")
        cand = f"{cur} {w}" if cur else w
        if meas(cand, fs) <= max_w:
            cur = cand
        else:
            lines.append(cur)
            cur = w
    if cur:
        lines.append(cur)
    if max_lines is not None and len(lines) > max_lines:
        raise LayoutError(f"{what}: needs {len(lines)} lines at {fs}px in {max_w:.0f} px, the preset allows "
                          f"{max_lines}; shorten it in the spec: {s!r}")
    return lines


# ============================================================ ticks and scales
def nice_step(span, n=5):
    """A 1/2/2.5/5 x 10^k step giving about `n` intervals over `span`."""
    if span <= 0:
        return 1.0
    raw = span / n
    mag = 10 ** math.floor(math.log10(raw))
    for m in (1, 2, 2.5, 5, 10):
        if raw <= m * mag * 1.0001:
            return m * mag
    return 10 * mag


def linear_ticks(lo, hi, n=5):
    """Tick values covering [lo, hi] (the last tick is >= hi, the first <= lo)."""
    if hi <= lo:
        hi = lo + 1.0
    step = nice_step(hi - lo, n)
    start = math.floor(lo / step + 1e-9) * step
    end = math.ceil(hi / step - 1e-9) * step
    k = int(round((end - start) / step))
    return [round(start + i * step, 12) for i in range(k + 1)]


def log_ticks(lo, hi):
    """Decade ticks covering [lo, hi] (lo > 0); within <= 2 decades also the 2x and 5x ticks."""
    if lo <= 0 or hi <= 0:
        raise ValueError("log_ticks needs positive bounds")
    a = math.floor(math.log10(lo) + 1e-12)
    b = math.ceil(math.log10(hi) - 1e-12)
    if b == a:
        b = a + 1
    mults = (1, 2, 5) if b - a <= 2 else (1,)
    out = []
    for e in range(a, b + 1):
        for m in mults:
            v = m * 10.0 ** e
            if v <= 10.0 ** b * 1.0001:
                out.append(round(v, 12))
    return out


def fmt_tick(v):
    """Original-unit tick text: integers with thousands separators, else the shortest float; a negative tick
    gets a true minus (U+2212)."""
    if abs(v - round(v)) < 1e-9 and abs(v) < 1e15:
        t = f"{int(round(v)):,}"
    else:
        t = f"{v:g}"
    return "\u2212" + t[1:] if t.startswith("-") else t


class Linear:
    def __init__(self, d0, d1, r0, r1):
        self.d0, self.d1, self.r0, self.r1 = d0, d1, r0, r1

    def __call__(self, v):
        return self.r0 + (self.r1 - self.r0) * (v - self.d0) / (self.d1 - self.d0)


class Log:
    def __init__(self, d0, d1, r0, r1):
        if d0 <= 0 or d1 <= 0:
            raise ValueError("Log scale needs positive bounds")
        self.l0, self.l1, self.r0, self.r1 = math.log10(d0), math.log10(d1), r0, r1

    def __call__(self, v):
        return self.r0 + (self.r1 - self.r0) * (math.log10(max(v, 1e-300)) - self.l0) / (self.l1 - self.l0)


# ============================================================ theme
def color(name):
    """Spec colour name -> CSS value: grey | accent1..accent8 | ink | ink2 | muted."""
    if name in ("grey", "gray"):
        return "var(--grey)"
    if name in ("ink", "ink2", "muted"):
        return f"var(--{name})"
    if isinstance(name, str) and name.startswith("accent") and name[6:].isdigit() and 1 <= int(name[6:]) <= 8:
        return f"var(--s{int(name[6:])})"
    raise ValueError(f"unknown colour {name!r}: use grey, accent1..accent8, ink, ink2 or muted")


def check_palette(preset, names):
    """C9: at most `max_series` accent colours (+ grey) per figure on the preset."""
    p = PRESETS[preset] if isinstance(preset, str) else preset
    accents = sorted({n for n in names if str(n).startswith("accent")})
    if len(accents) > p["max_series"]:
        raise LayoutError(f"{len(accents)} accent colours ({', '.join(accents)}) on preset {p['name']}: "
                          f"at most {p['max_series']} plus grey")


def style(preset):
    """The <style> block: light tokens, a dark block only for a theme-aware preset, the font, text classes."""
    p = PRESETS[preset] if isinstance(preset, str) else preset

    def vars_(theme, slots):
        return ";".join([f"--{k}:{v}" for k, v in theme.items()] +
                        [f"--s{i + 1}:{c}" for i, c in enumerate(slots)])
    css = f":root{{{vars_(THEME_L, SLOT_L)}}}"
    if p["dark"]:
        css += f"@media (prefers-color-scheme:dark){{:root{{{vars_(THEME_D, SLOT_D)}}}}}"
    css += (f"text{{font-family:{p['font']}}}"
            ".t{fill:var(--ink);font-weight:600}.lab{fill:var(--ink2)}.mut{fill:var(--muted)}"
            ".val{fill:var(--ink);font-variant-numeric:tabular-nums}")
    return f"<style>{css}</style>"


# ============================================================ canvas (the frame)
def _attrs(d):
    return " ".join(f'{k.replace("_", "-")}="{esc(v)}"' for k, v in d.items() if v is not None)


class Canvas:
    """One SVG figure on a preset. Draw with the methods below, then render(alt).

    Text is checked as it is placed: a font below the preset minimum, or a text box outside the safe margin,
    raises LayoutError naming the text. `texts` collects every printed string (tests and values.md use it)."""

    def __init__(self, preset, uid="fig", width=None, height=None):
        if preset not in PRESETS:
            raise ValueError(f"unknown preset {preset!r}; known: {sorted(PRESETS)}")
        self.p = PRESETS[preset]
        self.preset = preset
        self.uid = uid
        self.W = width or self.p["width"]
        self.H = height or self.p["height"]          # None = grows (article)
        self.m = self.p["margin"]
        self.parts = []
        self.texts = []
        self.boxes = []                              # (x0, x1, y_top, y_bottom, text, what) of every text
        self.rules = []                              # (x, y0, y1, what) of every vertical marker no text may sit on
        self.haloed = set()                          # indexes into boxes of texts drawn with a halo
        self.title = ""
        self.bottom = 0.0                            # lowest y drawn so far

    # ---- sizes
    def size(self, role):
        return self.p["sizes"][role]

    def check_size(self, role, size):
        lo = self.p["mins"][role]
        if size < lo:
            raise LayoutError(f"{role} text at {size}px is below the {self.preset} minimum of {lo}px")

    # ---- primitives
    def el(self, tag, attrs, title=None):
        a = _attrs(attrs)
        self.parts.append(f"<{tag} {a}/>" if title is None else f"<{tag} {a}><title>{esc(title)}</title></{tag}>")

    def text(self, x, y, s, role="label", anchor="start", size=None, bold=False, cls=None, check_bounds=True,
             what=None, halo=False):
        """halo=True paints a surface-coloured outline under the glyphs, so a marker line drawn EARLIER that runs
        through the text is interrupted around it; such a text is exempt from the rule-crossing check."""
        size = size or self.size(role)
        self.check_size(role, size)
        s = str(s)
        w = (text_wb if bold or role == "title" else text_w)(s, size)
        x0 = x - (w if anchor == "end" else w / 2 if anchor == "middle" else 0)
        if check_bounds:
            lo, hi = self.m - 0.5, self.W - self.m + 0.5
            if x0 < lo or x0 + w > hi:
                raise LayoutError(f"{what or role} {s!r} ({w:.0f} px at {size}px, x {x0:.0f}..{x0 + w:.0f}) runs "
                                  f"outside the {self.m}px safe margin of the {self.W}px {self.preset} canvas; "
                                  f"shorten it in the spec (short_labels, or a shorter text)")
            if self.H is not None and (y - size * 0.8 < self.m - 0.5 or y + size * 0.25 > self.H - self.m + 0.5):
                raise LayoutError(f"{what or role} {s!r} at y {y:.0f} runs outside the {self.m}px safe margin of "
                                  f"the {self.H}px-high {self.preset} canvas")
        wt = ' font-weight="600"' if bold else ""
        if halo:
            wt += (' stroke="var(--surface)" stroke-width="5" stroke-linejoin="round" paint-order="stroke"')
            self.haloed.add(len(self.boxes))
        self.parts.append(f'<text x="{x:.1f}" y="{y:.1f}" class="{cls or ROLE_CLASS[role]}" font-size="{size}" '
                          f'text-anchor="{anchor}"{wt}>{esc(s)}</text>')
        self.texts.append(s)
        self.boxes.append((x0, x0 + w, y - size * 0.8, y + size * 0.25, s, what or role))
        self.bottom = max(self.bottom, y + size * 0.25)
        return w

    def check_overlaps(self, tol=1.0):
        """Two text boxes that overlap by more than `tol` px in both directions are a LayoutError (labels drawn
        on top of each other are unreadable on a phone and invisible to the margin and font checks)."""
        b = sorted(self.boxes, key=lambda t: t[2])
        for i, (ax0, ax1, ay0, ay1, a, aw) in enumerate(b):
            for bx0, bx1, by0, by1, s, bw in b[i + 1:]:
                if by0 >= ay1 - tol:
                    break
                if min(ax1, bx1) - max(ax0, bx0) > tol and min(ay1, by1) - max(ay0, by0) > tol:
                    raise LayoutError(f"{bw} {s!r} overlaps {aw} {a!r} on the {self.preset} canvas "
                                      f"(x {bx0:.0f}..{bx1:.0f} vs {ax0:.0f}..{ax1:.0f}, y {by0:.0f}..{by1:.0f} vs "
                                      f"{ay0:.0f}..{ay1:.0f}); shorten a label in the spec or show fewer rows")
        for i, (x0, x1, y0, y1, s, what) in enumerate(self.boxes):
            if i in self.haloed:
                continue
            for rx, r0, r1, rw in self.rules:
                if x0 + tol < rx < x1 - tol and min(y1, r1) - max(y0, r0) > tol:
                    raise LayoutError(f"{what} {s!r} is crossed by the {rw} at x {rx:.0f} on the {self.preset} "
                                      f"canvas (text x {x0:.0f}..{x1:.0f}); place it with clear_x or shorten it")

    def clear_x(self, x, w, y0, y1, gap=4):
        """Left edge for a text of width w that would start at x in the band y0..y1: moved right past every
        vertical marker (reference line or tick, marker line) that would cross it."""
        moved = True
        while moved:
            moved = False
            for rx, r0, r1, _ in self.rules:
                if x - 1 < rx < x + w + 1 and min(y1, r1) - max(y0, r0) > 1:
                    x, moved = rx + gap, True
        return x

    def block(self, y, s, role, max_lines, what, bold=False):
        """Wrapped left-aligned paragraph starting with its first baseline at y + size; returns the y below it."""
        size = self.size(role)
        lines = wrap(s, self.W - 2 * self.m, size, max_lines, what, bold=bold or role == "title")
        lh = round(size * 1.25, 1)
        for i, ln in enumerate(lines):
            self.text(self.m, y + size + i * lh, ln, role, what=what, bold=bold)
        return y + size + (len(lines) - 1) * lh + size * 0.35

    # ---- frame
    def header(self, title, subtitle=""):
        """Title (<= title_lines) and subtitle; returns the y where the plot may start."""
        if not title:
            raise LayoutError("a figure needs a title")
        self.title = title
        y = self.block(self.m - self.size("title") * 0.2, title, "title", self.p["title_lines"], "title")
        if subtitle:
            y = self.block(y + 4, subtitle, "subtitle", self.p["subtitle_lines"], "subtitle")
        return y + self.size("label") * 0.9

    def footer_height(self, footer):
        if not footer:
            return 0.0
        size = self.size("footer")
        n = len(wrap(footer, self.W - 2 * self.m, size, self.p["footer_lines"], "footer"))
        return 10 + size + (n - 1) * round(size * 1.25, 1) + size * 0.35

    def footer(self, y, footer):
        if footer:
            y = self.block(y + 10, footer, "footer", self.p["footer_lines"], "footer")
        return y

    def render(self, alt, content_bottom=None):
        """The SVG document. A fixed-height preset whose content runs past its bottom margin is a LayoutError.
        Returns (svg_text, alt)."""
        if not alt:
            raise LayoutError("a figure needs alt text")
        self.check_overlaps()
        # never below anything drawn: a text placed under content_bottom would be cropped by the SVG itself (review #13)
        need = max(self.bottom, content_bottom if content_bottom is not None else 0.0) + self.m
        if self.H is None:
            H = int(math.ceil(need))
        else:
            if need > self.H + 0.5:
                raise LayoutError(f"content needs {need:.0f} px of the {self.H} px {self.preset} canvas; show fewer "
                                  f"rows (feed.x / feed.series) or shorten the title, subtitle or footer")
            H = self.H
        tid, did = f"{self.uid}-title", f"{self.uid}-desc"
        head = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {self.W} {H}" width="{self.W}" height="{H}" '
                f'role="img" aria-labelledby="{tid} {did}" data-preset="{self.preset}">'
                f'<title id="{tid}">{esc(self.title)}</title><desc id="{did}">{esc(alt)}</desc>'
                f'{style(self.p)}<rect width="{self.W}" height="{H}" fill="var(--surface)"/>')
        return head + "".join(self.parts) + "</svg>\n", alt

    # ---- marks
    def bar(self, x, y, w, h, fill, tip, kind="bar", data=None, inferred=False):
        """A data bar (rect) with its tooltip; `data` = extra data-* attributes. An INFERRED (derived) bar is drawn
        lighter with a dashed outline and carries data-provenance="INFERRED"."""
        extra = {}
        if inferred:
            extra = dict(fill_opacity=INFERRED_OPACITY, stroke=fill, stroke_width=self.p["stroke"],
                         stroke_dasharray="4 3", data_provenance="INFERRED")
        self.el("rect", dict(x=f"{x:.1f}", y=f"{y:.1f}", width=f"{max(w, 1.5):.1f}", height=f"{h:.1f}",
                             rx=f"{min(4, h / 4):.1f}", fill=fill, data_kind=kind, **extra,
                             **{f"data_{k}": v for k, v in (data or {}).items()}), tip)
        self.bottom = max(self.bottom, y + h)

    def dot(self, x, y, fill, tip, kind="point", hollow=False, r=None, data=None):
        """One marker: solid (fill) or hollow (surface fill, coloured ring) — states told apart by shape, not only
        by colour (C10)."""
        r = r or self.p["dot_r"] * 1.3
        a = dict(cx=f"{x:.1f}", cy=f"{y:.1f}", r=f"{r:.1f}", data_kind=kind,
                 **{f"data_{k}": v for k, v in (data or {}).items()})
        if hollow:
            a.update(fill="var(--surface)", stroke=fill, stroke_width=self.p["stroke"] + 0.5)
        else:
            a.update(fill=fill, stroke="var(--surface)", stroke_width=self.p["stroke"])
        self.el("circle", a, tip)

    def polyline(self, pts, color, tip, kind="model-line", dashed=False, data=None):
        """A data line through `pts` [(x, y), ...]; dashed for an INFERRED/model line."""
        a = dict(points=" ".join(f"{x:.1f},{y:.1f}" for x, y in pts), fill="none", stroke=color,
                 stroke_width=self.p["stroke"] + 0.5, data_kind=kind,
                 **{f"data_{k}": v for k, v in (data or {}).items()})
        if dashed:
            a.update(stroke_dasharray="7 5", data_provenance="INFERRED")
        self.el("polyline", a, tip)

    def vline(self, x, y0, y1, tip, kind="marker-line", dash="2 3", color="var(--ink2)"):
        """A vertical dotted/dashed marker line (no label: the caller places the text)."""
        self.rules.append((x, min(y0, y1), max(y0, y1), kind))
        self.el("line", dict(x1=f"{x:.1f}", y1=f"{y0:.1f}", x2=f"{x:.1f}", y2=f"{y1:.1f}", stroke=color,
                             stroke_width=self.p["stroke"], stroke_dasharray=dash, data_kind=kind), tip)

    def mean_tick(self, x, cy, half, tip, kind="mean-tick", data=None, inferred=False):
        """A short vertical bar marking a mean among rep dots. Always solid: the hollow rep dots alone carry
        INFERRED (a dashed tick read like a reference line); inferred=True only tags data-provenance."""
        a = dict(x1=f"{x:.1f}", y1=f"{cy - half:.1f}", x2=f"{x:.1f}", y2=f"{cy + half:.1f}", stroke="var(--ink)",
                 stroke_width=self.p["stroke"] + 1.5, data_kind=kind,
                 **{f"data_{k}": v for k, v in (data or {}).items()})
        if inferred:
            a.update(data_provenance="INFERRED")
        self.el("line", a, tip)

    def y_axis(self, scale, ticks, x_left, x_right, label=None, fmt=fmt_tick):
        """Horizontal grid lines at each tick from x_left to x_right, tick labels right-aligned left of x_left,
        an optional axis title above the top tick (left-aligned at the margin)."""
        ts = self.size("tick")
        for v in ticks:
            y = scale(v)
            self.el("line", dict(x1=f"{x_left:.1f}", y1=f"{y:.1f}", x2=f"{x_right:.1f}", y2=f"{y:.1f}",
                                 stroke="var(--grid)", stroke_width=1))
            self.text(x_left - 6, y + ts * 0.35, fmt(v), "tick", "end", what="tick label")
        y0 = scale(ticks[0])
        self.el("line", dict(x1=f"{x_left:.1f}", y1=f"{y0:.1f}", x2=f"{x_right:.1f}", y2=f"{y0:.1f}",
                             stroke="var(--axis)", stroke_width=self.p["stroke"]))
        if label:
            self.text(self.m, scale(ticks[-1]) - ts * 0.9, label, "axis", what="axis title")

    def legend(self, y, items):
        """Direct-labelled legend row(s) starting at y: items (kind, colour, text) with kind swatch | swatch-inferred
        (lighter, dashed outline, as an INFERRED bar) | dash | hollow | solid. Wraps to the next line at the right margin; returns the y below the last row."""
        ls = self.size("label")
        lh = round(ls * 1.35, 1)
        x, row = self.m, 0
        for kind, col, txt in items:
            w = 26 + text_w(txt, ls)
            if x > self.m and x + w > self.W - self.m:
                x, row = self.m, row + 1
            cy = y + row * lh + ls * 0.6
            if kind in ("swatch", "swatch-inferred"):
                inf = (f' fill-opacity="{INFERRED_OPACITY}" stroke="{col}" stroke-width="{self.p["stroke"]}" '
                       f'stroke-dasharray="4 3"') if kind == "swatch-inferred" else ""
                self.parts.append(f'<rect x="{x:.1f}" y="{cy - ls * 0.4:.1f}" width="18" height="{ls * 0.8:.1f}" '
                                  f'rx="2" fill="{col}"{inf}/>')
            elif kind == "dash":
                self.parts.append(f'<line x1="{x:.1f}" y1="{cy:.1f}" x2="{x + 18:.1f}" y2="{cy:.1f}" stroke="{col}" '
                                  f'stroke-width="{self.p["stroke"] + 0.5}" stroke-dasharray="5 3"/>')
            else:
                r = self.p["dot_r"]
                fill, stroke = ("var(--surface)", col) if kind == "hollow" else (col, "var(--surface)")
                self.parts.append(f'<circle cx="{x + 9:.1f}" cy="{cy:.1f}" r="{r}" fill="{fill}" stroke="{stroke}" '
                                  f'stroke-width="{self.p["stroke"] + (0.5 if kind == "hollow" else 0)}"/>')
            self.text(x + 24, cy + ls * 0.35, txt, "label", what="legend")
            x += w + 14
        return y + (row + 1) * lh

    def x_axis(self, scale, ticks, y_top, y_bot, label=None, fmt=fmt_tick):
        """Grid lines at each tick from y_top to y_bot, tick labels below, an optional axis title; returns
        the y below it."""
        ts = self.size("tick")
        for v in ticks:
            x = scale(v)
            self.el("line", dict(x1=f"{x:.1f}", y1=f"{y_top:.1f}", x2=f"{x:.1f}", y2=f"{y_bot:.1f}",
                                 stroke="var(--grid)", stroke_width=1))
            self.text(x, y_bot + ts + 4, fmt(v), "tick", "middle", what="tick label")
        x0 = scale(ticks[0])
        self.el("line", dict(x1=f"{x0:.1f}", y1=f"{y_top:.1f}", x2=f"{x0:.1f}", y2=f"{y_bot:.1f}",
                             stroke="var(--axis)", stroke_width=self.p["stroke"]))
        y = y_bot + ts + 4 + ts * 0.3
        if label:
            asz = self.size("axis")
            mid = (scale(ticks[0]) + scale(ticks[-1])) / 2
            half = text_w(label, asz) / 2
            mid = min(max(mid, self.m + half), self.W - self.m - half)
            self.text(mid, y + asz + 4, label, "axis", "middle", what="axis title")
            y += asz + 4 + asz * 0.3
        return y

    def ref_line(self, x, y0, y1, label, tip=None, anchor="middle"):
        """Vertical thin solid --ink2 reference line with its label above the top end (never dashed: dashed is the
        INFERRED data style; the label names the reference's provenance)."""
        self.rules.append((x, min(y0, y1), max(y0, y1), "reference line"))
        self.el("line", dict(x1=f"{x:.1f}", y1=f"{y0:.1f}", x2=f"{x:.1f}", y2=f"{y1:.1f}", stroke="var(--ink2)",
                             stroke_width=self.p["stroke"] - 0.5, data_kind="ref-line"),
                tip or label)
        ns = self.size("note")
        w = text_w(label, ns)
        tx = min(max(x, self.m + (w / 2 if anchor == "middle" else 0)), self.W - self.m - (w / 2 if anchor == "middle" else w))
        self.text(tx, y0 - 4, label, "note", anchor, what="reference label")

    def ref_hline(self, y, x0, x1, label, tip=None, place=True):
        """Horizontal thin solid --ink2 reference line across a plot whose value axis is vertical (the `lines` form),
        with its label right-aligned just above the line's right end (haloed, so a data line under it is
        interrupted). Same style rule as ref_line: never dashed, the label names the provenance. place=False draws
        the line only (the caller places the label once the data marks are known)."""
        self.el("line", dict(x1=f"{x0:.1f}", y1=f"{y:.1f}", x2=f"{x1:.1f}", y2=f"{y:.1f}", stroke="var(--ink2)",
                             stroke_width=self.p["stroke"] - 0.5, data_kind="ref-hline"), tip or label)
        if place:
            self.text(x1 - 2, y - 5, label, "note", "end", what="reference label", halo=True)

    def overlaps_text(self, x0, x1, y0, y1, tol=1.0):
        """True when the box overlaps a text already drawn (the check_overlaps test, before drawing)."""
        return any(min(x1, bx1) - max(x0, bx0) > tol and min(y1, by1) - max(y0, by0) > tol
                   for bx0, bx1, by0, by1, _, _ in self.boxes)

    def ref_tick(self, x, cy, half, label, tip=None, left_if_overlap=False):
        """Short thin solid --ink2 vertical mark across a bar at x, label to its right (or left if no room). With
        left_if_overlap the label also goes left when its right-hand box would overlap a text already drawn (a
        value column: the label sits in the row gap, beside the previous row's value)."""
        self.rules.append((x, cy - half, cy + half, "reference tick"))
        self.el("line", dict(x1=f"{x:.1f}", y1=f"{cy - half:.1f}", x2=f"{x:.1f}", y2=f"{cy + half:.1f}",
                             stroke="var(--ink2)", stroke_width=self.p["stroke"], data_kind="ref-tick"), tip or label)
        ns = self.size("note")
        w, y = text_w(label, ns), cy - half - 3
        right = x + 6 + w <= self.W - self.m
        if right and left_if_overlap and self.overlaps_text(x + 6, x + 6 + w, y - ns * 0.8, y + ns * 0.25):
            right = False
        if right:
            self.text(x + 6, cy - half - 3, label, "note", "start", what="reference label")
        else:
            self.text(x - 6, cy - half - 3, label, "note", "end", what="reference label")

    def rep_dots(self, xs, cy, spread, tips, kind="rep-dot", data=None, hollow=False, color="var(--ink)"):
        """One dot per repetition at the given x pixels, spread vertically over +-spread/2 so equal values stay
        countable. Each dot carries its own tooltip. hollow=True (INFERRED per-rep values) draws rings."""
        n = len(xs)
        r = self.p["dot_r"]
        for i, (x, tip) in enumerate(zip(xs, tips)):
            dy = 0.0 if n == 1 else spread * (i / (n - 1) - 0.5)
            a = dict(cx=f"{x:.1f}", cy=f"{cy + dy:.1f}", r=r, data_kind=kind,
                     **{f"data_{k}": v for k, v in (data or {}).items()})
            if hollow:
                a.update(fill="var(--surface)", stroke=color, stroke_width=self.p["stroke"], data_provenance="INFERRED")
            else:
                a.update(fill=color, stroke="var(--surface)", stroke_width=self.p["stroke"])
            self.el("circle", a, tip)
