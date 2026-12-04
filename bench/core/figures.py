#!/usr/bin/env python3
"""figures.py — article figures from a spec over COMMITTED campaign rows (K3–K6 of the figure tooling plan,
docs/analysis/2026-11-24-1300-article-figure-tooling-plan.md §4; the kld_charts.py pattern, generalised).

    figures.py check  --spec docs/articles/<id>-<slug>/figures.json [--only F1,F2] [--draft] [--repo DIR]
    figures.py render --spec docs/articles/<id>-<slug>/figures.json [--only …] [--draft] [--out DIR] [--png]

`check` validates the spec, refuses non-committed inputs, computes every printed value with its named
statistic (and every derived value with its formula), compares the spec's `expect` values at the printed
precision, and lays out every SVG in memory. It writes nothing. `render` does the same and then writes, into the
article folder's `img/` (or `--out`):

    <id>.svg            the figure on its preset (article: 640 px, theme-aware light/dark)
    <id>-feed.svg       the phone variant when the spec has `feed` (540x540 / 540x675, light only)
    <id>-table.md       the table twin (x rows × series columns, printed values; derived items), to embed; it
                        prints the plain provenance words (PROVENANCE WORDS below)
    values.md           every printed value: text, unit, raw value, statistic or formula, n, per-row values, row
                        labels, source file, provenance, expect result; plus each figure's alt text (strict:
                        the upper-case tags, as the spec writes them)
    sources.json        sha256 of the spec and of every input, the input's git state, the tool's git rev,
                        the outputs' sha256, preset and font; `png`: one svg2png record per PNG
    with --png:         <id>-feed-1080x1080.png / <id>-feed-1080x1350.png (each feed variant at its preset
                        target) and <id>-2x.png (the article SVG at scale 2, only when the figure sets
                        "article_png": true). Light theme, opaque, size/margin-checked by bench/core/svg2png.py.

Exit codes: 0 ok · 1 an I/O error while writing (staged: out dir untouched unless the final move failed, which the
message says) · 2 spec error or refused input · 3 --png: a rasteriser prerequisite is missing (checked before
anything is computed or written; svg2png's one-line message) · 4 --png: a rasterisation or PNG check failed ·
5 an `expect` value does not match the computed value at the printed precision · 6 layout error: a label,
title or block does not fit its preset, two labels overlap, or a text sits on a reference/marker line (the
message names the text; value texts are moved off such lines, annotations get a surface-coloured halo). On every non-zero
exit nothing is written: every output (and with --png every PNG) is staged under bench/core/tmp/ and moved only on
success. Outputs of an earlier render that this one does not write (listed in the old sources.json, or named after
a figure id: <id>.svg, <id>-feed.svg, <id>-feed-WxH.png, <id>-2x.png, <id>-table.md) are removed and named.
`render --only` needs `--out` (values.md and sources.json describe the rendered figures only).

NOTHING IS DROPPED SILENTLY: an annotation or reference the form does not draw, an annotation or reference tick at an
x the figure does not have (or a tick on a series without a value there), a form-specific panel key the form does
not use (reps, domain, color, at, values, fit, y_scale), `x_scale` outside lines, `missing_text` outside
dumbbell_pair, `x.labels` on a numeric x, a series that matches no row, two x values printing the same text, a
negative value in a bar form, a cell pooling rows of more than one `kind`, and a wrong JSON type are all spec errors
(exit 2). A feed variant may hide an x, panel or series.

INPUTS (decision O5): repo-relative paths. Refused: a `tmp/` or `var/` path segment, a `..` escape, a symlink
that resolves outside the repo or into a tmp/ or var/ dir, and a file that is not committed (untracked, or
tracked with uncommitted changes). `--draft` admits uncommitted files with one warning each and marks the
outputs as a draft (values.md header, sources.json "draft": true). The repo is `--repo`, else the git
top-level of the spec's directory. A source given as a path string is JSONL (one JSON object per line; other lines
are skipped, as in `docs/articles.py stat`). A source given as an object (owner-approved 2026-12-04) names:
    "path": one file, or "glob": a repo-relative pattern (every match passes the same refusals, is hashed on its own
        in sources.json "files", and a cell names the file(s) its rows came from; no match is exit 2; a match
        committed at HEAD but deleted in the working tree is exit 2, a warning under --draft); "pool_files": true
        (glob only) lets one cell average rows of several matched files, else such a cell is exit 2;
    "format": "jsonl" (default) | "json" (a whole-file object = one row, an array of objects = rows; nested values
        are also reachable by dotted keys, "ci95_nats.0", "kl_per_position.median") | "md_table" (a table in a
        committed report: "provenance" (REQUIRED) = MEASURED | INFERRED | CLAIMED, stamped on every cell it gives;
        "heading" = the heading text without #s, exactly once in the file; "table" = 0-based index of the tables
        under it, up to the next # heading of the same or a higher level, fenced code (``` or ~~~) and <!-- -->
        skipped, a pipe-less table is exit 2; one row per table line keyed by the header cells; a plain ASCII number
        becomes a number (true minus, thousands commas, ** _ * ` around the whole cell), anything else stays text,
        so "~476" is never 476; "melt": {"columns": [...], "name", "value"} turns each listed column into its own
        row: name = the header, value = the cell, empty cells give no row; a cell is one row, its statistic "as
        printed in the report table", its source "<path> § <heading>, table <index> (0-based)");
    "keys": {"<new field>": {"field": "<row field>" | "file": "name"|"path", "regex": "…"}}: derived row fields,
        the value as a string cut by regex group 1 (or the whole match); no value or no match = no field; a row that
        already has the field is exit 2 (a key never overwrites). E.g. pair rows of two files by "arm" minus its
        suffix, or set "label" from a field so from_label / label_prefix work on rows that have none.
A categorical x refuses selected rows that lack the x.group field (they would pool under an x printed "None").

FORMAT (figures.json) — every key below is implemented; unknown forms/stats/derived names/colours are spec errors:

{
  "article": "S5.4",                                   # free text, printed in values.md
  "sources": {"k7": "campaigns/…/dflash-k7/results.jsonl", "unf": "…",    # id -> repo-relative JSONL, or an
              "kld": {"glob": "campaigns/…/kldf2-*.json", "format": "json",     #   object (INPUTS above)
                      "keys": {"run": {"file": "name", "regex": "^kldf2-(.+)\\.json$"}}}},
  "rounding": "half_even",                             # half_even (default: Python's format, an exact binary tie
                                                       # goes to even: 3678.5 -> 3,678) | half_up (the row's decimal
                                                       # value rounded half up: 3678.5 -> 3,679); '.Nf' formats only
  "figures": [{
    "id": "F1",                                        # [A-Za-z0-9_-]+, used as the file name
    "form": "paired_bars",                             # FORMS below
    "preset": "article",                               # article | feed-1x1 | feed-4x5 (bench/core/svgkit.py)
    "title": "…", "subtitle": "…", "footer": "…",      # footer = provenance line; title <= 2 lines on the preset
    "alt": "…",                                        # required; the SVG's <desc>, repeated in values.md
    "where":  {"kind": "request"},                     # exact match, str(row[k]) == str(v)  (articles.py --where)
    "prefix": {"label": "dflash-"},                    # optional, str(row[k]).startswith(v) (articles.py --prefix)
    "x": {"from_label": "-(\\d+)$",                    # x per label: regex group 1 of the label, or
          "field": "prompt_tokens",                    #   a numeric field constant within the label, or
          "group": "config",                           #   CATEGORICAL: rows grouped by this field, x = its value
          "name": "context (tokens)", "fmt": "{:,.0f}k", "scale": 0.001,   # printed x = fmt(x * scale)
          "labels": {"cfg-a": "a"},                    # categorical only: display text per x
          "values": [10000, 50000, 100000]},           # optional: which x, in this order (default: all)
    "x_scale": "log",                                  # lines only, REQUIRED there: log | linear (no default)
    "series": [{"name": "default (EMULATION)", "source": "k7", "label_prefix": "dflash-k7-", "color": "grey"},
               {"name": "warm", "source": "w", "labels": ["warm-cr32000"], "color": "accent1"},
               {"name": "Haiku", "source": "h", "where": {"effort": "max"}, "metric": "duration_ms", "scale": 0.001}],
                                                       # label_prefix (optional) or labels (exact list) select
                                                       # the series' rows; colour: grey | accent1..8 | ink | ink2 | muted;
                                                       # where: exact match over the figure's and panel's where;
                                                       # metric / scale (one-panel figure, measured panel): this
                                                       # series reads its own field, x scale (ms -> s); values.md
                                                       # names the field and the scale; not with a panel scale
    "panels": [{"metric": "decode_tok_s",              # the row field (and the key of `expect`, unless "id")
                "derived": "client_decode",            # instead of metric: a cell series of DERIVED (below)
                "stat": "mean",                        # REQUIRED, never defaulted (STATISTICS below)
                "fmt": "{:.1f}", "unit": "tok/s",      # printed value = fmt(value) [+ " " + unit]
                "label": "decode",                     # axis title (default: metric), unit appended
                "reps": "dots",                        # dots: one dot per row (or per rep for rep_mean)
                "scale": 100, "domain": [0, 100],      # multiply values (0-1 score -> 0-100); the axis range (rounded
                                                       # out to nice ticks; bar forms: domain[0] <= 0)
                "field": "…",                          # aggregate_field only: the aggregate row's column
                "rep_field": "rep",                    # rep_mean only (default "rep")
                "where": {}, "prefix": {},             # merged over the figure's where/prefix
                "color": "grey",                       # stacked_split: the segment colour
                "y_title": "request time (s)",         # crossing, panel 0 only: y-axis title (default "<label> (<unit>)"),
                "n_title": "generated tokens n",       #   x-axis title (default "generated tokens n"; no formula added),
                "line_label": "estimate",              #   legend "<series> (<line_label>, derived)" (default "estimate")
                "interval": {"lo": "ci95_nats.0", "hi": "ci95_nats.1", "text": "{value} ({lo}–{hi})"},
                                                       # dot_strip: a stored interval of a ONE-row cell, drawn as a
                                                       # whisker and printed with the value (text needs {value} {lo}
                                                       # {hi}; the cell's expect checks the whole text)
                "values": "ends",                      # lines: printed values ends (default) | all | none
                "y_scale": "log",                      # lines: log | linear (default linear, zero-based)
                "fit": {"fn": "power_law", "series": ["…"], "project_to": 163840,   # lines: see FORMS
                        "exponent_fmt": "{:.2f}", "r2_fmt": "{:.2f}", "fmt": "{:.1f}",
                        "text": "{series}: exponent {exponent} · R² {r2}",
                        "expect": {"<series>": {"exponent": "−0.25", "r2": "0.96", "projected": "33.0"}}},
                "id": "decode"}],                      # optional expect key
    "expect": {"decode_tok_s": {"triton_unfused": {"10000": "110.2", "50000": "92.9"}}},
                                                       # panel key -> series -> x (raw value) -> printed text (a
                                                       # lines fit: panels[].fit.expect, series -> role); a
                                                       # minus may be written "-" or "−" (both match the printed "−";
                                                       # only the expect side is folded)
    "annotations": [{"panel": 0, "series": "triton_unfused", "x": 10000,
                     "derive": {"fn": "ratio", "of": ["triton_unfused", "default (EMULATION)"]},
                     "fmt": "{:.1f}×", "text": "{value} (INFERRED: {a} / {b})", "expect": "6.6×"},
                    {"panel": 0, "series": "…", "x": 10000, "text": "…", "provenance": "CLAIMED"},
                    {"panel": 0, "derive": {"fn": "line_crossing", "of": ["A", "B"]}, "fmt": "{:.0f}k",
                     "text": "lines cross ~{value}", "expect": "38k"}],   # lines: no x, the crossing x is computed
                                                       # derive: the value is COMPUTED (pair series of DERIVED),
                                                       # {value} {a} {b} are filled in, the tag INFERRED is added
                                                       # if the text names it in neither spelling (the figure
                                                       # prints "(derived)"), `expect` is checked (exit 5).
                                                       # Without derive the text is printed as written (tags as
                                                       # their plain words) and needs a provenance (key, or a tag
                                                       # or its plain word in the text); a number in it draws a
                                                       # warning.
    "refs": [{"panel": 0, "value": 200, "label": "~200 tok/s target", "provenance": "CLAIMED"},
             {"panel": 0, "series": "…", "x": 10000, "value": 150, "label": "floor (CLAIMED)"},
             {"panel": 0, "x": 32768, "label": "32k window", "provenance": "CLAIMED"}],
                                                       # without series/x: a reference line across the plot at
                                                       # the value (vertical in the bar forms, horizontal in lines);
                                                       # with series + x: a short tick across that bar; lines: x
                                                       # without series or value = a vertical x marker. All
                                                       # thin solid --ink2 (never the INFERRED style); the label
                                                       # gets " (<plain word>)" unless it names its tag already
                                                       # (either spelling). A tag or plain word counts as a whole
                                                       # word; a text naming a tag other than the key, or two
                                                       # tags without a key (either spelling): exit 2.
                                                       # Allowed keys (else exit 2): ITEM_KEYS — written annotation
                                                       # panel series x text provenance; derived + derive fmt
                                                       # expect; line crossing annotation panel derive fmt text
                                                       # expect provenance (no x, no series); derive fn of panel;
                                                       # ref panel value label provenance source series x; x
                                                       # marker panel x label provenance source; fit fn series
                                                       # project_to exponent_fmt r2_fmt fmt text expect
    "delta": {"fn": "ratio", "of": ["cold", "warm"], "fmt": "{:.1f}×", "text": "{value} (INFERRED)",
              "expect": {"32000": "13.7×"}},          # dumbbell_pair: a computed label per row
    "missing_text": "cold only",                       # dumbbell_pair: shown when the second state has no rows
    "total": {"metric": "total_s", "stat": "mean", "fmt": "{:.1f}", "unit": "s",
              "expect": {"<series>": {"<x>": "17.1"}}},   # stacked_split: measured total; must equal the
                                                       # segment sum (else exit 2). Omitted: the sum, INFERRED.
    "article_png": true,                               # --png also rasterises the article SVG at scale 2
    "short_labels": {"default (EMULATION)": "default"},  # display names of series and x texts (all variants)
    "feed": {"preset": "feed-1x1", "x": [10000], "panels": [0], "series": ["…"],
             "title": "…", "subtitle": "…", "footer": "…", "alt": "…", "short_labels": {…}}
  }]
}

FORMS (K4, lines K6; every form honours the presets' minimum sizes, raises a layout error instead of drawing outside the
margin or on top of another label, and lists every value it prints for values.md):
  paired_bars    1–2 panels. Rows = x groups, one bar per series, zero-based (values >= 0, domain[0] <= 0), printed
                 value at each bar end or in the panel's VALUE COLUMN (below), rep dots, ref lines and ref ticks,
                 annotations (written, derived) on their own line. A second panel sits beside the first and shares
                 its rows (the cost panel). `bars` is the one-panel alias (K3). Panel keys: reps, domain.
  dumbbell_pair  1 panel, exactly 2 series (from -> to). One row per x, hollow "from" and solid "to" marker on
                 one shared axis (zero-based unless the panel sets a domain), "from → to" printed, optional `delta`
                 label, `missing_text` for a lone state. No annotations or refs. Panel keys: reps, domain.
  dot_strip      1 panel. Rep dots per row with a solid mean tick and the printed mean (always in the VALUE
                 COLUMN), labelled reference lines (no ticks, no annotations). Panel keys: reps ("dots" only), domain,
                 interval (a stored interval per one-row cell: a whisker with end caps, printed with the value).
  stacked_split  2–4 panels = segments (same unit) stacked per bar; legend; the total printed at the bar end;
                 annotations (written, or derived from one segment's cells, e.g. "difference" of two series' prompt
                 times) on their own line under their series' bar, checked like any annotation (unknown series,
                 panel or x: exit 2; `expect`: exit 5). Zero-based (segments >= 0). No refs. Panel keys: color,
                 domain (panel 0 only).
  crossing       1–2 panels: panel 0 a `rate_model` (derived) panel, panel 1 an optional measured panel drawn as
                 solid dots at n = its "at" (default the model's last n). One small plot per x (own y range,
                 stated in its label), dashed estimate lines, the crossing marked by a `crossing` annotation (one
                 per x; no other annotations, no refs). The y-axis title (once, above the first plot), the x-axis
                 title and the legend wording come from panel 0's y_title / n_title / line_label (defaults above;
                 the formula is no longer printed on the axis: put it in a title or the footer). Panel keys: at
                 (panel 1); y_title, n_title, line_label (panel 0).
  lines          1–2 panels stacked on one shared numeric x (x.from_label or x.field; never x.group) on the axis
                 the figure names, "x_scale": "log" (ticks at the measured x, plus a projection's x) or "linear"
                 (nice ticks); no default. Each panel: one metric or one derived panel series, its stat, fmt, unit,
                 label, optional domain, "y_scale": "log" (else linear, zero-based); one line per series with a
                 solid marker at every measured x, optional rep dots. Direct labels in a right gutter at each line's
                 end, "<series> <value at the end>", moved apart when they collide (a muted leader joins them to the
                 line end); short_labels apply. "values": ends (first and last point, default) | all | none: the
                 last value is in the end label, the others sit above, below or beside their marker (moved off
                 other texts, markers, reference lines and x markers; exit 6 when no spot is free). "fit":
                 {"fn": "power_law"}: y = a·x^b by least squares on (ln x, ln y) over the per-x values of each
                 fitted series ("series", default all), drawn thin and dashed over the fit range only, with a
                 caption under the panel "<series>: exponent … · R² … (derived)" (template "text" with {series}
                 {exponent} {r2} {n} {range}); fewer than 4 x values is exit 2 (iron rule 16). "project_to": x
                 extends the fit line past the data (dashed, hollow end marker, the projected value in the end
                 label with "(derived)") and the footer gets "power-law fit over <lo>–<hi>, projected to <x>"
                 unless it names the range "<lo>–<hi>" already. A fit (a crossing) is drawn in a variant only when
                 the variant shows every x of its range (the two x around it). A line_crossing annotation draws a
                 dotted vertical line, a ring at the crossing and its label at the top of the plot. refs: horizontal
                 value lines and vertical x markers (labels placed off the data marks). Fits and crossings add the
                 INFERRED footer key. Panel keys: reps, domain, values, fit, y_scale.
VALUE COLUMN (paired_bars, dot_strip): a panel that draws rep dots (dot_strip always), or whose bar-end value would
be crossed by a reference line or tick (from the bar end on, so a mark in the gap before the text counts), prints its
values right-aligned in one column right of the plot, past the axis maximum and so past every dot, bar, tick and
reference line of the panel: an outlying dot never sits between a value and its bar end or mean tick, and no value
is pushed across a reference line. Other panels print each value at its bar end. In a column panel a reference
tick's label goes left of its tick when the previous row's value in the column is in its way. The overlap and
rule-crossing checks still run on every text.
PROVENANCE WORDS (owner 2026-12-03): one mapping, PLAIN: MEASURED -> measured, INFERRED -> derived, CLAIMED -> claimed.
What a reader sees prints the plain word: every text drawn into the SVG/PNG (title, subtitle, labels, values,
annotations, legend, axis titles, reference labels, footer and its key, tooltips) and <id>-table.md. A spec text
that carries an upper-case tag as a whole word is printed with the plain word in its place. The strict tags stay
where the fact-checker reads them: values.md, sources.json, data-provenance attributes, error messages and the
check listing, and the spec vocabulary ("provenance": "CLAIMED"). The alt text (<desc>) is printed as written.
Wherever a text counts as naming its tag (a label that names its tag gets no second one; one mark, one provenance:
exit 2), either spelling counts, as a whole lower-case word for the plain one ("unmeasured" names none). An
`expect` is compared as the reader sees it, so one written with the upper-case tag still matches.
ONE INFERRED CONVENTION (every form): INFERRED (derived) values are drawn lighter with a dashed outline (bars,
segments), dashed (lines) or hollow (dots); mean ticks are always solid, and measured rep dots are always solid.
Their axis title carries "· derived", and the footer gets the one key "dashed or hollow marks = derived (computed,
not measured)" when a derived panel is drawn, unless the footer already names the upper-case tag INFERRED (the
author's own key; the plain word alone does not count, "derived" is ordinary prose in a footer). Reference lines and
ticks are written values, drawn thin and solid in --ink2, so the key never describes them; their label prints their
provenance. Two documented exceptions (open design questions): (1) dumbbell_pair's hollow "from" / solid "to"
markers encode the state, not the provenance: on a derived panel both stay hollow / solid although both are
INFERRED (tagged data-provenance="INFERRED"; connector dashed, rep dots hollow, axis title "· derived"), so the
automatic key does not cover the solid "to" marker; a derived dumbbell needs a footer that names INFERRED (printed
"derived") and says every marker is computed. (2) crossing's y-axis title carries "· derived" only when no
measured panel is drawn; with measured dots the axis is shared and the legend tags each estimate line
"(…, derived)".
NEGATIVE VALUES print a true minus "−" (U+2212), as the articles print them: every computed value, x text and tick.
A literal "+" before a negative value goes ("+{:.2f}" prints "−0.50"; "{:+.2f}" is the fmt that signs both ways);
a short_labels key may write the minus either way.

STATISTICS (a figure always names its statistic; values.md and the tooltips repeat it):
  mean | median | min | max | n   over the panel's metric in the selected rows of one label (numeric values;
                                  booleans and non-finite values are skipped). Dots = the per-row values.
  rep_mean                        mean of per-rep means (rows grouped by rep_field) — quality scores over tasks.
                                  Dots = the per-rep means. Every row needs a rep_field value.
  aggregate_field                 the value of `field` in the ONE row of the label that matches the merged where
                                  (default kind=aggregate). An explicit opt-in: the footer gets "<field> of
                                  aggregate rows (not a mean of requests)" appended. No dots.
The rows of one cell must share one `kind` (set where.kind), so request and aggregate rows are never pooled.
The row engine is importable (select_rows, group_rows, compute_stat) and follows `docs/articles.py stat`
semantics, so a ledger's "how checked" value and the chart compute the same number — except that figures.py skips
booleans and non-finite values, which articles.py stat counts (true as 1, NaN into the mean).

DERIVED (K5; a named registry, not an expression evaluator; every derived value is tagged INFERRED and its
formula goes to values.md):
  cell series (a panel's "derived"; the panel's stat applies to the per-row values)
    client_decode   (gen_tokens − 1) / (total_s − ttft_s) per row — the client-clock decode rate
    gen_time        total_s − ttft_s per row — the generation time
    step_ms         1000 × constant / stat(of) — time per decode step; "of" = a row field (default decode_tok_s)
                    or client_decode; "constant": {"value", "provenance", "source"}, or one such per series name
    rate_model      T(n) = TTFT + (n − 1) / decode, TTFT = stat(ttft, default ttft_s), decode = stat(of, default
                    client_decode), over "n": [n0, n1]; the cell value is T(n1)
  pair series (an annotation's "derive", a dumbbell "delta"; "of": [A, B] at the annotation's x and panel)
    ratio           A / B
    difference      A − B
    pct_change      (A − B) / B × 100 (a drop prints "−13.8%", true minus)
    crossing        n where the rate_model lines of A and B cross: 1 + (TTFT_B − TTFT_A) / (1/decode_A − 1/decode_B)
    line_crossing   lines only, an annotation without x: the x where the measured lines A and B cross, by linear
                    interpolation in the drawn x and y scales between the two neighbouring x where A − B changes
                    sign; no crossing, or more than one, inside the measured range is exit 2. Printed like the x
                    axis: fmt(x × x.scale), fmt defaults to x.fmt
  fit (a lines panel's "fit", not a series): power_law — exponent b and R² of the log-log least-squares fit (the
    report.loglog_fit math, unrounded), each an INFERRED item with its own expect; project_to adds a third.

Stdlib only for SVG; --png needs bench/core/svg2png.py's prerequisites (google-chrome, Noto Sans, python3-pil).
Guide: docs/guides/figures.md.
"""
import argparse
import glob
import hashlib
import json
import math
import os
import posixpath
import re
import shutil
import statistics
import subprocess
import sys
import time
from decimal import ROUND_HALF_UP, Decimal

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import svgkit as SK  # noqa: E402
import svg2png  # noqa: E402  (stdlib at import time; PIL only when rasterising)

PROVENANCE = ("MEASURED", "INFERRED", "CLAIMED")
# THE one mapping: the strict tag (spec keys, values.md, sources.json, data-provenance, errors) -> the plain word a
# reader sees on the figure and in the table twin (owner 2026-12-03: upper-case tags read as written for a machine)
PLAIN = {"MEASURED": "measured", "INFERRED": "derived", "CLAIMED": "claimed"}
TAG_RE = re.compile(r"\b(MEASURED|INFERRED|CLAIMED)\b")   # a provenance tag in a text counts as a whole word
PLAIN_RE = re.compile(r"\b(" + "|".join(PLAIN.values()) + r")\b")   # its plain word (lower case, whole word)
TAG_OF = {w: t for t, w in PLAIN.items()}
ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")
NUM_RE = re.compile(r"\d[\d,]*(?:\.\d+)?")
INFERRED_NOTE = f"dashed or hollow marks = {PLAIN['INFERRED']} (computed, not measured)"   # one key, every form
MINUS = "\u2212"                                     # a printed negative number gets a true minus
_SIGN_RE = re.compile(r"(?<![0-9A-Za-z.])-(?=[0-9.])")   # a sign hyphen, not the one in an exponent (1e-05)


class SpecError(Exception):
    """Bad spec or refused input: exit 2, nothing written."""


class ExpectError(Exception):
    """An `expect` value differs from the computed value at the printed precision: exit 5, nothing written."""

    def __init__(self, mismatches):
        self.mismatches = mismatches
        super().__init__("\n".join(m["message"] for m in mismatches))


# ============================================================ row engine (importable)
def _num(v):
    return isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v)


def select_rows(rows, where=None, prefix=None):
    """articles.py stat semantics: where = exact match on str(value); prefix = str(value).startswith(v)."""
    for k, v in (where or {}).items():
        rows = [r for r in rows if str(r.get(k)) == str(v)]
    for k, v in (prefix or {}).items():
        rows = [r for r in rows if str(r.get(k, "")).startswith(str(v))]
    return rows


def group_rows(rows, key="label"):
    """{str(row[key]): [rows]} in first-seen order."""
    out = {}
    for r in rows:
        out.setdefault(str(r.get(key)), []).append(r)
    return out


STATS = {
    "mean": statistics.fmean,
    "median": statistics.median,
    "min": min,
    "max": max,
    "n": len,
}
SPECIAL_STATS = ("rep_mean", "aggregate_field")


def stat_of_values(vals, stat, what, rep_field="rep"):
    """The statistic over [(row, value)] pairs: {"value", "n", "dots", "stat_text"}."""
    if not vals:
        raise SpecError(f"no numeric {what} in the selected rows")
    if stat == "rep_mean":
        bad = [r for r, _ in vals if isinstance(r.get(rep_field), bool) or not isinstance(r.get(rep_field), (str, int, float))]
        if bad:                                        # review #7: one pooled group would print the plain mean
            raise SpecError(f"rep_mean: {len(bad)} of {len(vals)} rows have no '{rep_field}' (a number or a string) "
                            f"to group the reps by; set rep_field to the rows' rep column")
        reps = {}
        for r, v in vals:
            reps.setdefault(str(r.get(rep_field)), []).append(v)
        means = [(k, statistics.fmean(vs)) for k, vs in sorted(reps.items())]
        return {"value": statistics.fmean([m for _, m in means]), "n": len(means),
                "dots": [(f"{rep_field} {k}", m) for k, m in means],
                "stat_text": f"mean of {len(means)} per-{rep_field} means ({len(vals)} rows)"}
    if stat not in STATS:
        raise SpecError(f"unknown stat {stat!r}; known: {sorted(STATS) + list(SPECIAL_STATS)}")
    nums = [v for _, v in vals]
    value = float(STATS[stat](nums))
    text = f"n of rows with {what}" if stat == "n" else f"{stat} of {len(nums)} rows"
    return {"value": value, "n": len(nums),
            "dots": [(f"rep {r.get('rep', i)}", v) for i, (r, v) in enumerate(vals)], "stat_text": text}


def compute_stat(rows, metric, stat, field=None, rep_field="rep"):
    """One cell: {"value", "n", "dots" [(tag, value)], "stat_text"} from the rows of ONE label.
    Raises SpecError when the rows cannot give the statistic."""
    if stat == "aggregate_field":
        hits = [r for r in rows if _num(r.get(field))]
        if len(hits) != 1:
            raise SpecError(f"aggregate_field {field!r}: expected exactly 1 row with a numeric value, got {len(hits)}")
        return {"value": float(hits[0][field]), "n": 1, "dots": [],
                "stat_text": f"`{field}` of the aggregate row (not a statistic of request rows)"}
    return stat_of_values([(r, r.get(metric)) for r in rows if _num(r.get(metric))], stat, f"`{metric}`", rep_field)


ROUNDINGS = ("half_even", "half_up")
_PREC_RE = re.compile(r"\.(\d+)f")


def fmt_value(fmt, v, rounding="half_even"):
    """fmt.format(v). Python rounds an exact tie in the binary value to even (3678.5 -> "3,678"); with
    rounding="half_up" the decimal repr of the value is rounded half up first (3678.5 -> "3,679"), the way a
    reader rounds the number written in the row. Only fixed-point ('.Nf') formats are affected. A negative
    value prints a true minus (U+2212)."""
    if rounding == "half_up" and _num(v):
        m = _PREC_RE.search(fmt)
        if m:
            v = float(Decimal(repr(float(v))).quantize(Decimal(1).scaleb(-int(m.group(1))), rounding=ROUND_HALF_UP))
    return true_minus(fmt.format(v))


def true_minus(text):
    """A negative number's sign hyphen becomes a true minus (U+2212), as the articles print it; the hyphen of an
    exponent (1e-05) stays. A literal "+" written in the fmt before a negative value goes ("+{:.2f}" of −0.5 prints
    "−0.50", not "+−0.50"); "{:+.2f}" is the fmt that signs both ways."""
    return _SIGN_RE.sub(MINUS, text).replace("+" + MINUS, MINUS)


def same_printed(want, got):
    """`expect` comparison: either minus sign (hyphen-minus or U+2212) is accepted in the spec. Only the spec side is
    folded (by the printer's own rule, or every hyphen to a minus), so a hyphen still in the printed text never
    matches a true minus in the expect. A provenance tag is compared as its plain word on both sides (reader()), so
    an expect written with the upper-case tag matches what the figure prints."""
    if want is None or got is None:
        return False
    want, got = reader(want), reader(got)
    return true_minus(want) == got or want.replace("-", MINUS) == got


# ============================================================ K5: derived series registry
class Derived:
    """kind "cell": fn(rows, panel, series_name) -> stat dict (+ "model" for rate_model).
    kind "pair": fn(F, panel_index, [series_a, series_b], x) -> {"value", "formula", "operands"}."""

    def __init__(self, name, kind, fn, formula):
        self.name, self.kind, self.fn, self.formula = name, kind, fn, formula


DERIVED = {}


def derived(name, kind, formula):
    def deco(fn):
        DERIVED[name] = Derived(name, kind, fn, formula)
        return fn
    return deco


def _client_decode_vals(rows):
    out = []
    for r in rows:
        g, t, f = r.get("gen_tokens"), r.get("total_s"), r.get("ttft_s")
        if _num(g) and _num(t) and _num(f) and t - f > 0:
            out.append((r, (g - 1) / (t - f)))
    return out


def _base_vals(rows, of):
    """Per-row values of a row field or of client_decode (the `of` of step_ms / rate_model)."""
    if of == "client_decode":
        return _client_decode_vals(rows), "client-clock decode (gen_tokens − 1) / (total_s − ttft_s)"
    return [(r, r.get(of)) for r in rows if _num(r.get(of))], f"`{of}`"


@derived("client_decode", "cell", "(gen_tokens − 1) / (total_s − ttft_s) per row")
def d_client_decode(rows, pan, series):
    c = stat_of_values(_client_decode_vals(rows), pan["stat"], "gen_tokens/total_s/ttft_s", pan.get("rep_field", "rep"))
    c["stat_text"] = f"INFERRED: (gen_tokens − 1) / (total_s − ttft_s) per row; {c['stat_text']}"
    return c


@derived("gen_time", "cell", "total_s − ttft_s per row")
def d_gen_time(rows, pan, series):
    vals = [(r, r["total_s"] - r["ttft_s"]) for r in rows if _num(r.get("total_s")) and _num(r.get("ttft_s"))]
    c = stat_of_values(vals, pan["stat"], "total_s/ttft_s", pan.get("rep_field", "rep"))
    c["stat_text"] = f"INFERRED: total_s − ttft_s per row; {c['stat_text']}"
    return c


def constant_for(pan, series, where="panel"):
    """The cited constant of step_ms: {"value", "provenance", "source"}, or one per series name."""
    k = pan.get("constant")
    if not isinstance(k, dict):
        raise SpecError(f"{where}: step_ms needs a 'constant' {{value, provenance, source}} (or one per series)")
    c = k if "value" in k else k.get(series)
    if not isinstance(c, dict):
        raise SpecError(f"{where}: step_ms has no constant for series {series!r}")
    if not _num(c.get("value")) or c["value"] <= 0:
        raise SpecError(f"{where}: step_ms constant for {series!r} needs a positive numeric 'value'")
    if c.get("provenance") not in PROVENANCE:
        raise SpecError(f"{where}: step_ms constant for {series!r} needs a provenance (MEASURED|INFERRED|CLAIMED)")
    if not str(c.get("source", "")).strip():
        raise SpecError(f"{where}: step_ms constant for {series!r} needs a 'source' (where the number comes from)")
    return c


@derived("step_ms", "cell", "1000 × constant / stat(decode)")
def d_step_ms(rows, pan, series):
    c = constant_for(pan, series)
    vals, what = _base_vals(rows, pan.get("of", "decode_tok_s"))
    base = stat_of_values(vals, pan["stat"], what, pan.get("rep_field", "rep"))
    if base["value"] <= 0:
        raise SpecError(f"step_ms: {pan['stat']} of {what} is {base['value']}, not positive")
    k = c["value"]
    return {"value": 1000 * k / base["value"], "n": base["n"],
            "dots": [(t, 1000 * k / v) for t, v in base["dots"] if v > 0],
            "stat_text": f"INFERRED: 1000 × {k:g} ({c['provenance']}, {c['source']}) / {base['stat_text']} of {what} "
                         f"({base['value']:.6g})"}


@derived("rate_model", "cell", "T(n) = TTFT + (n − 1) / decode")
def d_rate_model(rows, pan, series):
    n0, n1 = pan["n"]
    tt = pan.get("ttft", "ttft_s")
    a = stat_of_values([(r, r.get(tt)) for r in rows if _num(r.get(tt))], pan["stat"], f"`{tt}`")
    vals, what = _base_vals(rows, pan.get("of", "client_decode"))
    b = stat_of_values(vals, pan["stat"], what)
    if b["value"] <= 0:
        raise SpecError(f"rate_model: decode {b['value']} is not positive")
    return {"value": a["value"] + (n1 - 1) / b["value"], "n": a["n"], "dots": [],
            "model": {"a": a["value"], "b": b["value"], "n": [n0, n1]},
            "stat_text": f"INFERRED: T(n) = TTFT + (n − 1) / decode with TTFT = {pan['stat']} `{tt}` "
                         f"({a['value']:.6g}, {a['n']} rows), decode = {pan['stat']} {what} ({b['value']:.6g}); "
                         f"value at n = {n1}"}


def _pair_cells(F, pi, of, x, fn):
    out = []
    for s in of:
        c = F["cells"].get((pi, s, x))
        if c is None:
            raise SpecError(f"figure {F['fig']['id']} {fn}: no value for series {s!r} at x {x} "
                            f"(panel {panel_key(F['fig']['panels'][pi])})")
        out.append(c)
    return out


def _pair(F, pi, of, x, fn, op, sym):
    a, b = _pair_cells(F, pi, of, x, fn)
    v = op(a["value"], b["value"])
    pan = F["fig"]["panels"][pi]
    names = sym.format(a=of[0], b=of[1])
    nums = sym.format(a=f"{a['value']:.6g}", b=f"{b['value']:.6g}")
    return {"value": v, "operands": [a, b],
            "formula": f"{fn} = {names} = {nums} ({panel_key(pan)}: {a['stat_text']})"}


@derived("ratio", "pair", "A / B")
def d_ratio(F, pi, of, x):
    a, b = _pair_cells(F, pi, of, x, "ratio")
    if b["value"] == 0:
        raise SpecError(f"figure {F['fig']['id']} ratio: {of[1]!r} is 0 at x {x}")
    return _pair(F, pi, of, x, "ratio", lambda p, q: p / q, "{a} / {b}")


@derived("difference", "pair", "A − B")
def d_difference(F, pi, of, x):
    return _pair(F, pi, of, x, "difference", lambda p, q: p - q, "{a} − {b}")


@derived("pct_change", "pair", "(A − B) / B × 100")
def d_pct_change(F, pi, of, x):
    a, b = _pair_cells(F, pi, of, x, "pct_change")
    if b["value"] == 0:
        raise SpecError(f"figure {F['fig']['id']} pct_change: {of[1]!r} is 0 at x {x}")
    return _pair(F, pi, of, x, "pct_change", lambda p, q: (p - q) / q * 100, "({a} − {b}) / {b} × 100")


@derived("crossing", "pair", "1 + (TTFT_B − TTFT_A) / (1/decode_A − 1/decode_B)")
def d_crossing(F, pi, of, x):
    pan = F["fig"]["panels"][pi]
    if pan.get("derived") != "rate_model":
        raise SpecError(f"figure {F['fig']['id']} crossing: panel {panel_key(pan)} is not a rate_model panel")
    ca, cb = _pair_cells(F, pi, of, x, "crossing")
    A, B = ca["model"], cb["model"]
    den = 1 / A["b"] - 1 / B["b"]
    if den == 0:
        raise SpecError(f"figure {F['fig']['id']} crossing: the {of[0]!r} and {of[1]!r} lines are parallel at x {x}")
    v = 1 + (B["a"] - A["a"]) / den
    return {"value": v, "operands": [ca, cb], "in_range": A["n"][0] <= v <= A["n"][1],
            "formula": f"crossing n = 1 + (TTFT {of[1]} − TTFT {of[0]}) / (1/decode {of[0]} − 1/decode {of[1]}) = "
                       f"1 + ({B['a']:.6g} − {A['a']:.6g}) / (1/{A['b']:.6g} − 1/{B['b']:.6g}) "
                       f"(rate_model, {pan['stat']} of the rows; T(n) = TTFT + (n − 1) / decode)"}


def _tr(scale):
    """(forward, inverse) of a drawn axis scale: log10 for "log", identity for "linear"."""
    if scale == "log":
        return math.log10, lambda v: 10 ** v
    return (lambda v: v), (lambda v: v)


@derived("line_crossing", "pair", "x where the measured lines A and B cross: A − B changes sign between two "
                                  "neighbouring x; linear interpolation in the drawn x and y scales")
def d_line_crossing(F, pi, of, x=None):
    fig = F["fig"]
    w = f"figure {fig['id']} line_crossing"
    if fig["form"] != "lines":
        raise SpecError(f"{w}: belongs to the lines form")
    pan = fig["panels"][pi]
    xsc, ysc = fig["x_scale"], pan.get("y_scale", "linear")
    fx, ix = _tr(xsc)
    fy, iy = _tr(ysc)
    pts = [(xv, F["cells"][(pi, of[0], xv)], F["cells"][(pi, of[1], xv)]) for xv in sorted(F["xs"])
           if (pi, of[0], xv) in F["cells"] and (pi, of[1], xv) in F["cells"]]
    if len(pts) < 2:
        raise SpecError(f"{w}: {of[0]!r} and {of[1]!r} share {len(pts)} x value(s) in panel {panel_key(pan)}; "
                        f"a crossing needs two lines over at least 2 common x")
    diff = [fy(a["value"]) - fy(b["value"]) for _, a, b in pts]
    found = []
    for i in range(len(pts)):
        if diff[i] == 0:
            found.append((i, i, 0.0))
        elif i + 1 < len(pts) and diff[i] * diff[i + 1] < 0:
            found.append((i, i + 1, diff[i] / (diff[i] - diff[i + 1])))
    rng = f"{x_text(fig, pts[0][0])}–{x_text(fig, pts[-1][0])}"
    if not found:
        raise SpecError(f"{w}: {of[0]!r} and {of[1]!r} do not cross inside the measured range x {rng} (panel "
                        f"{panel_key(pan)}: {of[0]} − {of[1]} keeps its sign); drop the annotation")
    if len(found) > 1:
        at = ", ".join(f"{x_text(fig, pts[i][0])}–{x_text(fig, pts[k][0])}" for i, k, _ in found)
        raise SpecError(f"{w}: {of[0]!r} and {of[1]!r} cross {len(found)} times inside x {rng} (between {at}); "
                        f"line_crossing marks exactly one crossing (restrict x.values to the range you mean)")
    i, k, t = found[0]
    (x0, a0, b0), (x1, a1, b1) = pts[i], pts[k]
    xv = ix(fx(x0) + t * (fx(x1) - fx(x0)))
    yv = iy(fy(a0["value"]) + t * (fy(a1["value"]) - fy(a0["value"])))
    return {"value": xv, "operands": [], "of": list(of), "bracket": (x0, x1), "y": yv,
            "source": ", ".join(sorted({c["source"] for _, a, b in (pts[i], pts[k]) for c in (a, b)})),
            "formula": f"line_crossing = x where {of[0]} − {of[1]} changes sign between x {x0:g} and {x1:g}: "
                       f"{of[0]} {a0['value']:.6g} → {a1['value']:.6g}, {of[1]} {b0['value']:.6g} → {b1['value']:.6g}; "
                       f"t = {t:.6g} by linear interpolation in {xsc} x and {ysc} y ({panel_key(pan)}: "
                       f"{a0['stat_text']})"}


def power_law_fit(pts):
    """Least squares on (ln x, ln y): y = a·x^b. Returns (a, b, R²) with R² of the log-log regression (the
    report.loglog_fit math, unrounded)."""
    lx = [math.log(x) for x, _ in pts]
    ly = [math.log(y) for _, y in pts]
    mx, my = statistics.fmean(lx), statistics.fmean(ly)
    sxx = sum((v - mx) ** 2 for v in lx)
    b = sum((u - mx) * (v - my) for u, v in zip(lx, ly)) / sxx
    ss_tot = sum((v - my) ** 2 for v in ly)
    if ss_tot == 0:
        raise SpecError("power-law fit: every value is the same, so R² is undefined (exponent 0); drop the fit")
    ss_res = sum((v - (my + b * (u - mx))) ** 2 for u, v in zip(lx, ly))
    return math.exp(my - b * mx), b, 1 - ss_res / ss_tot


def compute_fits(F, D):
    """lines: refuse values a log axis cannot draw, then each panel's power-law fit per series: exponent, R² and the
    optional projection, as INFERRED items (expect-checked like any derived label)."""
    fig, w = F["fig"], f"figure {F['fig']['id']}"
    xs = sorted(F["xs"])
    if fig["x_scale"] == "log" and xs[0] <= 0:
        raise SpecError(f"{w}: x {xs[0]:g} cannot be drawn on a log x axis (x must be > 0); use \"x_scale\": \"linear\"")
    for (pi, sn, x), c in F["cells"].items():
        if fig["panels"][pi].get("y_scale") == "log" and (c["value"] <= 0 or any(v <= 0 for _, v in c["dots"])):
            raise SpecError(f"{w}: {sn!r} at x {x:g} ({panel_key(fig['panels'][pi])}) has a value <= 0, which a log "
                            f"y axis cannot draw")
    for pi, pan in enumerate(fig["panels"]):
        fit = pan.get("fit")
        if not fit:
            continue
        fw = f"{w} panels[{pi}].fit"
        exp = fit.get("expect") or {}
        for sn in fit.get("series") or [s["name"] for s in fig["series"]]:
            pts = [(x, F["cells"][(pi, sn, x)]) for x in xs if (pi, sn, x) in F["cells"]]
            if len(pts) < 4:
                raise SpecError(f"{fw}: {sn!r} has {len(pts)} x value(s) with rows; a power-law fit needs at least 4 "
                                f"(iron rule 16: take >= 4 depths, fit log-log, quote exponent and R²)")
            bad = [x for x, c in pts if x <= 0 or c["value"] <= 0]
            if bad:
                raise SpecError(f"{fw}: {sn!r} has x or a value <= 0 at x {bad[0]:g}; a power law fits positive pairs")
            try:
                a, b, r2 = power_law_fit([(x, c["value"]) for x, c in pts])
            except SpecError as e:
                raise SpecError(f"{fw}: {sn!r}: {e}")
            lo, hi = pts[0][0], pts[-1][0]
            rng = f"{x_text(fig, lo)}–{x_text(fig, hi)}"
            src = pts[0][1]["source"]
            base = (f"power-law fit y = a·x^b, least squares on (ln x, ln y) over the {len(pts)} per-x values "
                    f"({pts[0][1]['stat_text']}) at x {', '.join(f'{x:g}' for x, _ in pts)} (fit range {rng}); "
                    f"a = {a:.6g}, b = {b:.6g}, R² = {r2:.6g} (of the log-log regression)")
            model = {"a": a, "b": b, "r2": r2, "lo": lo, "hi": hi, "xs": [x for x, _ in pts], "n": len(pts),
                     "range": rng}
            want = exp.get(sn) or {}
            common = {"kind": "fit", "panel": pi, "series": sn, "provenance": "INFERRED", "source": src,
                      "model": model, "must_draw": True, "id": f"panels[{pi}].fit"}
            ev = fmt_value(fit.get("exponent_fmt", "{:.2f}"), b, D["rounding"])
            F["items"].append({**common, "fn": "power_law exponent", "role": "exponent", "x": hi, "value": b,
                               "printed": ev, "text": ev, "formula": f"exponent b: {base}", "expect": want.get("exponent")})
            rv = fmt_value(fit.get("r2_fmt", "{:.2f}"), r2, D["rounding"])
            F["items"].append({**common, "fn": "power_law R²", "role": "r2", "x": hi, "value": r2, "printed": rv,
                               "text": rv, "formula": f"R²: {base}", "expect": want.get("r2")})
            if "project_to" in fit:
                P = fit["project_to"]
                if P <= hi:
                    raise SpecError(f"{fw}: project_to {P:g} must lie beyond the fit range of {sn!r} ({rng}); inside "
                                    f"the range the fit line is drawn already")
                pv = a * P ** b
                pt = fmt_value(fit.get("fmt", pan.get("fmt", "{:g}")), pv, D["rounding"])
                F["items"].append({**common, "fn": "power_law projection", "role": "projected", "x": P, "value": pv,
                                   "printed": pt, "text": f"{pt} (INFERRED)", "expect": want.get("projected"),
                                   "formula": f"projection a·x^b at x {P:g} ({x_text(fig, P)}), "
                                              f"{P / hi:.2g}× past the deepest fitted x {hi:g}; INFERRED beyond the "
                                              f"fit range {rng}: {base}"})


# ============================================================ paths, git, hashing
def _parts(p):
    return [s for s in p.replace("\\", "/").split("/") if s not in ("", ".")]


def git(repo, *args):
    try:
        r = subprocess.run(["git", "-C", repo, *args], capture_output=True, text=True)
    except FileNotFoundError:
        return 127, ""
    return r.returncode, r.stdout.strip()


def git_toplevel(path):
    rc, out = git(path, "rev-parse", "--show-toplevel")
    return out if rc == 0 and out else None


def git_state(repo, rel):
    """tracked (committed, unchanged) | modified | untracked | no-git."""
    rc, _ = git(repo, "rev-parse", "--git-dir")
    if rc != 0:
        return "no-git"
    rc, _ = git(repo, "ls-files", "--error-unmatch", "--", rel)
    if rc != 0:
        return "untracked"
    rc, _ = git(repo, "diff", "--quiet", "HEAD", "--", rel)
    return "tracked" if rc == 0 else "modified"


def resolve(repo, rel, what="input"):
    """Absolute path of a repo-relative input. Refuses tmp/ and var/ segments, `..` escapes, and symlinks
    that resolve outside the repo or into tmp/ or var/."""
    root = os.path.abspath(repo)
    if not isinstance(rel, str) or not rel:
        raise SpecError(f"{what}: path must be a non-empty string")
    if os.path.isabs(rel):
        rel = os.path.relpath(rel, root)
    norm = os.path.normpath(rel)
    parts = _parts(norm)
    if parts and parts[0] == "..":
        raise SpecError(f"REFUSED {what} {rel!r}: it escapes the repo (paths are repo-relative)")
    bad = {"tmp", "var"} & set(parts)
    if bad:
        raise SpecError(f"REFUSED {what} {rel!r}: it has a {sorted(bad)[0]}/ segment. Figures read committed "
                        f"results only (raw data lives in tmp/, machine state in var/).")
    full = os.path.join(root, norm)
    real_rel = os.path.relpath(os.path.realpath(full), os.path.realpath(root))
    rparts = _parts(real_rel)
    if rparts and rparts[0] == "..":
        raise SpecError(f"REFUSED {what} {rel!r}: it resolves (symlink) outside the repo, to {os.path.realpath(full)}")
    bad = {"tmp", "var"} & set(rparts)
    if bad:
        raise SpecError(f"REFUSED {what} {rel!r}: it resolves (symlink) into a {sorted(bad)[0]}/ dir ({real_rel})")
    if not os.path.isfile(full):
        raise SpecError(f"{what} {rel!r}: no such file")
    return full, norm.replace(os.sep, "/")


def read_bytes(path):
    try:
        with open(path, "rb") as f:
            return f.read()
    except OSError as e:
        raise SpecError(f"cannot read {path}: {e}")


def parse_jsonl(raw, rel):
    rows = []
    for i, line in enumerate(raw.decode("utf-8").splitlines(), 1):
        line = line.strip()
        if not line.startswith("{"):
            continue
        try:
            rows.append(json.loads(line))
        except ValueError as e:
            raise SpecError(f"{rel}:{i}: not valid JSON: {e}")
    return rows


# ---- source objects: "sources": {"id": "path.jsonl"} (a JSONL file, as always) or {"id": {...}} with the keys below
SOURCE_KEYS = frozenset({"path", "glob", "format", "keys", "heading", "table", "melt", "pool_files",
                         "provenance"})
SOURCE_FORMATS = ("jsonl", "json", "md_table")
KEY_KEYS = frozenset({"field", "file", "regex"})
MELT_KEYS = frozenset({"columns", "name", "value"})


def source_spec(sid, v):
    """A source as a dict: a string is {"path": v} (JSONL). Validates the object form."""
    w = f"source {sid!r}"
    if isinstance(v, str):
        return {"path": v}
    if not isinstance(v, dict):
        raise SpecError(f"{w}: a source is a repo-relative path string or an object with 'path' or 'glob'")
    unknown = sorted(set(v) - SOURCE_KEYS)
    if unknown:
        raise SpecError(f"{w}: unknown key(s) {unknown}; a source takes {sorted(SOURCE_KEYS)}")
    if ("path" in v) == ("glob" in v):
        raise SpecError(f"{w}: give exactly one of 'path' (one file) or 'glob' (files matching a pattern)")
    for k in ("path", "glob"):
        _typed(v, k, str, w, "a string")
    if "pool_files" in v and (v["pool_files"] is not True or "glob" not in v):
        raise SpecError(f"{w}: pool_files is true or absent, on a 'glob' source only (it lets one cell average "
                        f"rows of several matched files)")
    fmt = v.get("format", "jsonl")
    if fmt not in SOURCE_FORMATS:
        raise SpecError(f"{w}: format {fmt!r} must be one of {SOURCE_FORMATS}")
    md = ("heading", "table", "melt", "provenance")
    if fmt == "md_table":
        if "path" not in v:
            raise SpecError(f"{w}: an md_table source reads one committed report: give 'path', not 'glob'")
        if v.get("provenance") not in PROVENANCE:      # review 09 #3: a report table mixes provenance (iron rule 1)
            raise SpecError(f"{w}: md_table needs 'provenance', one of {PROVENANCE}: what the table's cells read here "
                            f"are (a measured column, a fit = INFERRED, a cited one = CLAIMED); got "
                            f"{v.get('provenance')!r}")
        if not isinstance(v.get("heading"), str) or not v["heading"].strip():
            raise SpecError(f"{w}: md_table needs 'heading', the text of the heading the table sits under "
                            f"(without the #s)")
        t = v.get("table", 0)
        if not isinstance(t, int) or isinstance(t, bool) or t < 0:
            raise SpecError(f"{w}: table must be an integer >= 0 (0 = the first table under the heading)")
        if "melt" in v:
            m = v["melt"]
            if not isinstance(m, dict) or sorted(set(m) - MELT_KEYS) or not (
                    isinstance(m.get("columns"), list) and m["columns"] and all(isinstance(c, str) for c in m["columns"])
                    and isinstance(m.get("name"), str) and isinstance(m.get("value"), str)):
                raise SpecError(f"{w}: melt must be {{\"columns\": [header, …], \"name\": <new field for the "
                                f"header>, \"value\": <new field for the cell>}}")
    elif any(k in v for k in md):
        raise SpecError(f"{w}: {[k for k in md if k in v]} belong to format md_table")
    keys = v.get("keys", {})
    _typed(v, "keys", dict, w, "an object {new field: {field|file, regex}}")
    for name, k in keys.items():
        kw = f"{w} keys[{name!r}]"
        if not isinstance(k, dict):
            raise SpecError(f"{kw}: must be an object {{\"field\": <row field>}} or {{\"file\": \"name\"|\"path\"}}, "
                            f"with an optional \"regex\"")
        if sorted(set(k) - KEY_KEYS):
            raise SpecError(f"{kw}: unknown key(s) {sorted(set(k) - KEY_KEYS)}; a key takes {sorted(KEY_KEYS)}")
        if ("field" in k) == ("file" in k):
            raise SpecError(f"{kw}: give exactly one of 'field' (a row field) or 'file' (\"name\": the file's "
                            f"basename, \"path\": its repo-relative path)")
        _typed(k, "field", str, kw, "a string")
        if "file" in k and k["file"] not in ("name", "path"):
            raise SpecError(f"{kw}: file must be \"name\" (the basename) or \"path\" (repo-relative)")
        if "regex" in k:
            _typed(k, "regex", str, kw, "a string")
            try:
                rx = re.compile(k["regex"])
            except re.error as e:
                raise SpecError(f"{kw}: regex is not valid: {e}")
            if rx.groups > 1:
                raise SpecError(f"{kw}: regex has {rx.groups} groups; the key is group 1 (or the whole match without one)")
    return v


def apply_keys(rows, keys, file_of, sid):
    """Derived row fields (source `keys`): each new field is a row field's value or the row's file name/path, cut
    by an optional regex (group 1, else the whole match), as a string. A row whose input is missing or does not
    match gets no field (select rows with a series `where` on another field). A row that already has the field is
    a spec error: a key never overwrites a stored value."""
    for name, k in keys.items():
        rx = re.compile(k["regex"]) if "regex" in k else None
        for r in rows:
            if name in r:
                raise SpecError(f"source {sid!r} keys[{name!r}]: a row already has the field {name!r} "
                                f"({r[name]!r}); a key never overwrites a stored value, pick another name")
            if "field" in k:
                v = r.get(k["field"])
                if v is None or isinstance(v, (dict, list)):
                    continue
                s = str(v)
            else:
                rel = file_of(r)
                s = rel if k["file"] == "path" else rel.rsplit("/", 1)[-1]
            if rx is not None:
                m = rx.search(s)
                if not m:
                    continue
                s = m.group(1) if rx.groups else m.group(0)
            r[name] = s
    return rows


def _committed(repo, sid, rel, draft, warnings):
    state = git_state(repo, rel)
    if state != "tracked":
        if not draft:
            raise SpecError(f"REFUSED source {sid!r} {rel}: not committed ({state}). Figures read committed "
                            f"inputs only; commit it, or pass --draft for a draft render.")
        warnings.append(f"DRAFT: source {sid!r} {rel} is not committed ({state})")
    return state


def read_source(repo, sid, spec, draft, warnings, row_file):
    """(input record for sources.json, rows) of one source. A string source is one JSONL file, read exactly as
    before (same record). An object source names its file(s) and format and may derive row fields (`keys`)."""
    src = source_spec(sid, spec)
    if isinstance(spec, str):
        full, rel = resolve(repo, spec, f"source {sid!r}")
        state = _committed(repo, sid, rel, draft, warnings)
        b = read_bytes(full)
        return {"id": sid, "path": rel, "sha256": hashlib.sha256(b).hexdigest(), "git": state}, parse_jsonl(b, rel)
    fmt = src.get("format", "jsonl")
    files = (expand_glob(repo, sid, src["glob"], draft, warnings) if "glob" in src
             else [resolve(repo, src["path"], f"source {sid!r}")])
    rows, recs = [], []
    for full, rel in files:
        state = _committed(repo, sid, rel, draft, warnings)
        b = read_bytes(full)
        recs.append({"path": rel, "sha256": hashlib.sha256(b).hexdigest(), "git": state})
        if fmt == "md_table":
            frows = parse_md_table(b, rel, src["heading"], src.get("table", 0), src.get("melt"))
            # review 09 #4: the index as the spec and sources.json give it; no backticks (values.md code span)
            where_in = f"{rel} § {src['heading'].replace('`', '')}, table {src.get('table', 0)} (0-based)"
            for r in frows:                           # a cell names the report section it was read from
                row_file[id(r)] = where_in
        else:
            frows = parse_json(b, rel) if fmt == "json" else parse_jsonl(b, rel)
        if src.get("keys"):
            apply_keys(frows, src["keys"], lambda r, rel=rel: rel, sid)
        if "glob" in src:                             # a cell names the files its rows came from
            for r in frows:
                row_file[id(r)] = rel
        rows += frows
    if "glob" in src:
        rec = {"id": sid, "glob": src["glob"], "format": fmt, "files": recs,
               **({"pool_files": True} if src.get("pool_files") else {})}
    else:
        rec = {"id": sid, **recs[0], "format": fmt}
    if fmt == "md_table":
        rec.update(heading=src["heading"], table=src.get("table", 0), provenance=src["provenance"],
                   **({"melt": src["melt"]} if "melt" in src else {}))
    if src.get("keys"):
        rec["keys"] = src["keys"]
    return rec, rows


def deleted_glob_matches(repo, pattern, hits):
    """Files committed at HEAD that the glob matches but that are missing from the working tree: a glob is
    expanded on disk, so a deleted file would silently drop out of the source (review 09 #1)."""
    pre = []
    for part in pattern.split("/")[:-1]:           # the non-magic leading directories bound the listing
        if glob.has_magic(part):
            break
        pre.append(part)
    rc, out = git(repo, "ls-tree", "-r", "--name-only", "-z", "HEAD", "--", "/".join(pre) or ".")
    if rc != 0:                                     # no git, or no commit yet: nothing is committed to miss
        return []
    rx = re.compile(glob.translate(posixpath.normpath(pattern), recursive=True, include_hidden=False, seps="/"))
    return sorted(p for p in out.split("\0") if p and rx.fullmatch(p) and p not in hits)


def expand_glob(repo, sid, pattern, draft=False, warnings=None):
    """[(full, rel)] of the files a repo-relative glob matches, sorted; each passes resolve() (no tmp/ or var/, no
    escape). A committed match deleted from the working tree is refused (a warning under --draft). No match is a
    spec error."""
    if os.path.isabs(pattern) or ".." in _parts(pattern):
        raise SpecError(f"REFUSED source {sid!r} glob {pattern!r}: a glob is repo-relative, without '..'")
    root = os.path.abspath(repo)
    hits = sorted(posixpath.normpath(p.replace(os.sep, "/"))     # root_dir: glob characters in the repo's own path
                  for p in glob.glob(pattern, root_dir=root, recursive=True)   # are not pattern syntax (review 09 #10)
                  if os.path.isfile(os.path.join(root, p)))
    for rel in deleted_glob_matches(repo, pattern, set(hits)):
        if not draft:
            raise SpecError(f"REFUSED source {sid!r} {rel}: committed and matched by glob {pattern!r}, but deleted "
                            f"in the working tree (uncommitted); restore it or commit the deletion, or pass --draft "
                            f"for a draft render.")
        warnings.append(f"DRAFT: source {sid!r} {rel} matches the glob but is deleted (uncommitted)")
    if not hits:
        raise SpecError(f"source {sid!r}: glob {pattern!r} matches no file")
    return [resolve(repo, h, f"source {sid!r} ({h})") for h in hits]


def parse_json(raw, rel):
    """A whole-file JSON input: an object is one row, an array of objects is one row each. Nested objects and
    lists are also reachable by dotted keys ("ci95_nats.0", "kl_per_position.median"); the top-level keys stay."""
    try:
        obj = json.loads(raw.decode("utf-8"))
    except ValueError as e:
        raise SpecError(f"{rel}: not valid JSON: {e}")
    items = obj if isinstance(obj, list) else [obj]
    if not isinstance(obj, (list, dict)) or not all(isinstance(i, dict) for i in items):
        raise SpecError(f"{rel}: a JSON source must be an object (one row) or an array of objects (rows)")
    return [flatten_row(i, rel) for i in items]


_HEAD_RE = re.compile(r"^(#{1,6})\s+(.*?)\s*#*\s*$")
_FENCES = ("```", "~~~")
_SEP_RE = re.compile(r"^\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")
_MD_NUM_RE = re.compile(r"[+-]?([0-9]+(\.[0-9]*)?|\.[0-9]+)")   # ASCII digits only ("１２" stays text)
_MD_WRAP_RE = re.compile(r"\*\*(.+)\*\*|__(.+)__|`(.+)`|\*(.+)\*|_(.+)_")


def md_cells(line):
    """The cells of one table line (outer pipes dropped, an escaped \\| kept as |)."""
    t = line.strip()
    t = t[1:] if t.startswith("|") else t
    t = t[:-1] if t.endswith("|") and not t.endswith("\\|") else t
    return [c.replace("\\|", "|").strip() for c in re.split(r"(?<!\\)\|", t)]


def md_value(cell):
    """A cell as a row value: emphasis and code marks dropped; a plain number (a true minus or thousands commas
    allowed) becomes a number, anything else stays text (so "~476", an approximation, is never read as 476)."""
    t = re.sub(r"\*\*|__|`", "", cell).strip()
    m = re.fullmatch(r"\*(.+)\*|_(.+)_", t)
    if m:
        t = (m.group(1) or m.group(2)).strip()
    n = cell.strip()                                  # review 09 #9: a number only when the marks wrap the whole
    while (m := _MD_WRAP_RE.fullmatch(n)):            # cell ("**2**10" stays text, "**−0.294**" is −0.294)
        n = next(g for g in m.groups() if g is not None).strip()
    n = n.replace(MINUS, "-")
    if re.fullmatch(r"[+-]?[0-9]{1,3}(,[0-9]{3})+(\.[0-9]+)?", n):  # thousands commas only ("1,2" stays text)
        n = n.replace(",", "")
    if _MD_NUM_RE.fullmatch(n):
        return float(n) if any(ch in n for ch in ".") else int(n)
    return t


def parse_md_table(raw, rel, heading, index, melt=None):
    """Rows of the index-th Markdown table under the heading (up to the next heading of the same or a higher
    level; fenced code (``` or ~~~) and <!-- comments --> are skipped; a table without leading pipes is refused,
    and an ATX heading (#) is the only kind that bounds a section): one row per table line, keyed by the header
    cells. With `melt`, each listed column of a row becomes its own row: the other cells, plus melt.name = the
    column header and melt.value = the cell (an empty cell gives no row)."""
    text = raw.decode("utf-8")                       # review 09 #8: a commented-out table or heading does not count
    text = re.sub(r"<!--.*?-->", lambda m: "\n" * m.group(0).count("\n"), text, flags=re.S)
    lines = text.splitlines()
    fence, heads = False, []
    for i, line in enumerate(lines):
        if line.lstrip().startswith(_FENCES):
            fence = not fence
            continue
        m = None if fence else _HEAD_RE.match(line)
        if m:
            heads.append((i, len(m.group(1)), m.group(2).strip()))
    hit = [h for h in heads if h[2] == heading.strip()]
    if len(hit) != 1:
        raise SpecError(f"{rel}: heading {heading!r} found {len(hit)} times (give the exact heading text, without "
                        f"the #s); headings: {[h[2] for h in heads][:40]}")
    start, level, _ = hit[0]
    end = next((i for i, lv, _ in heads if i > start and lv <= level), len(lines))
    tables, cur, fence = [], None, False
    for line in lines[start + 1:end] + [""]:
        if line.lstrip().startswith(_FENCES):
            fence = not fence
        if not fence and "|" in line and not line.lstrip().startswith("|") and _SEP_RE.match(line.strip()):
            raise SpecError(f"{rel} § {heading}: a table without leading pipes ({line.strip()!r}); table indexes "
                            f"count tables whose lines start with '|': rewrite it with leading pipes")
        if not fence and line.lstrip().startswith("|"):
            cur = (cur or []) + [line]
            continue
        if cur:
            tables.append(cur)
        cur = None
    tables = [t for t in tables if len(t) >= 2 and _SEP_RE.match(t[1].strip())]
    if index >= len(tables):
        raise SpecError(f"{rel} § {heading}: table {index} asked, the section has {len(tables)} table(s) (0-based)")
    t = tables[index]
    head = [md_value(c) for c in md_cells(t[0])]
    head = [str(h) for h in head]
    if len(set(head)) != len(head):
        raise SpecError(f"{rel} § {heading}: table {index} has duplicate header cells {head}")
    rows = []
    for k, line in enumerate(t[2:], 1):
        cells = md_cells(line)
        if len(cells) != len(head):
            raise SpecError(f"{rel} § {heading}: table {index} row {k} has {len(cells)} cells, the header {len(head)}")
        rows.append({h: md_value(c) for h, c in zip(head, cells)})
    if not melt:
        return rows
    miss = [c for c in melt["columns"] if c not in head]
    if miss:
        raise SpecError(f"{rel} § {heading}: melt columns {miss} are not header cells of table {index}: {head}")
    if {melt["name"], melt["value"]} & (set(head) - set(melt["columns"])) or melt["name"] == melt["value"]:
        raise SpecError(f"{rel} § {heading}: melt name/value {melt['name']!r}/{melt['value']!r} must be new fields")
    out = []
    for r in rows:
        base = {k: v for k, v in r.items() if k not in melt["columns"]}
        for c in melt["columns"]:
            if r[c] != "":
                out.append({**base, melt["name"]: c, melt["value"]: r[c]})
    return out


def flatten_row(d, rel):
    out = dict(d)

    def walk(prefix, v):
        for k, sub in (v.items() if isinstance(v, dict) else enumerate(v)):
            key = f"{prefix}.{k}"
            if isinstance(sub, (dict, list)):
                walk(key, sub)
            elif key in out and out[key] != sub:
                raise SpecError(f"{rel}: the dotted key {key!r} of a nested value collides with a stored field")
            else:
                out[key] = sub
    for k, v in d.items():
        if isinstance(v, (dict, list)):
            walk(k, v)
    return out


# ============================================================ spec validation
def _need(d, k, where):
    if not isinstance(d, dict) or k not in d:
        raise SpecError(f"{where}: missing '{k}'")
    return d[k]


def _fmt_ok(fmt, where):
    try:
        fmt.format(1234.5)
    except (ValueError, IndexError, KeyError, TypeError) as e:
        raise SpecError(f"{where}: bad format {fmt!r}: {e}")


def tags_in(s):
    """The provenance tags a text names, as whole words, in either spelling: the upper-case tag or its plain
    lower-case word (PLAIN); \"unCLAIMED\" and \"unmeasured\" name none."""
    s = str(s)
    return set(TAG_RE.findall(s)) | {TAG_OF[w] for w in PLAIN_RE.findall(s)}


def reader(s):
    """A text as a reader sees it: every upper-case provenance tag (a whole word) becomes its plain word (PLAIN)."""
    return TAG_RE.sub(lambda m: PLAIN[m.group(1)], str(s))


def _has_provenance(item, where):
    """The one provenance of a written annotation or a reference: the `provenance` key, else the one tag its text
    or label names. A text naming a tag other than the key, or two tags without a key, is a spec error: one mark
    has one provenance (iron rule 1, never blended)."""
    named = tags_in(item.get("text", "")) | tags_in(item.get("label", ""))
    p = item.get("provenance")
    if p is not None:
        if p not in PROVENANCE:
            raise SpecError(f"{where}: provenance {p!r} must be one of {PROVENANCE}")
        if named - {p}:
            raise SpecError(f"{where}: provenance {p!r}, but its text names {sorted(named - {p})}; a mark has one "
                            f"provenance (iron rule 1): drop the other tag (or its plain word "
                            f"{', '.join(PLAIN[t] for t in sorted(named - {p}))}) from the text or fix the key")
        return p
    if len(named) > 1:
        raise SpecError(f"{where}: its text names {sorted(named)}; a mark has one provenance (iron rule 1): give "
                        f"it as a `provenance` key and drop the other tags from the text (the plain words "
                        f"{', '.join(PLAIN.values())} count as tags too: rephrase a text that describes its inputs)")
    if named:
        return named.pop()
    raise SpecError(f"{where}: a printed annotation needs its provenance (MEASURED|INFERRED|CLAIMED), "
                    f"as a `provenance` key or a tag (or its plain word) in its text (iron rule 1)")


def parse_x_key(k):
    try:
        f = float(k)
    except (TypeError, ValueError):
        raise SpecError(f"x key {k!r} is not a number")
    return int(f) if f == int(f) else f


def is_cat(fig):
    return "group" in fig["x"]


def xk(fig, k):
    """An x key as used in cells: the string for a categorical x, else the number."""
    return str(k) if is_cat(fig) else parse_x_key(k)


def panel_key(pan):
    return pan.get("id") or pan.get("metric") or pan.get("derived")


def panel_index(fig, ref, where):
    if isinstance(ref, bool):
        raise SpecError(f"{where}: panel {ref!r} is not an index or a panel key")
    if isinstance(ref, int):
        if not 0 <= ref < len(fig["panels"]):
            raise SpecError(f"{where}: panel {ref} out of range")
        return ref
    for i, p in enumerate(fig["panels"]):
        if panel_key(p) == ref:
            return i
    raise SpecError(f"{where}: unknown panel {ref!r}; panels: {[panel_key(p) for p in fig['panels']]}")


ITEM_KINDS = ("written annotation", "derived annotation", "crossing annotation", "reference line", "reference tick")
LINES_ITEMS = ("line crossing annotation", "reference line", "x marker")   # what the lines form draws
LINES_PANEL_KEYS = ("values", "fit", "y_scale")                # lines only
FORM_PANEL_KEYS = ("reps", "domain", "color", "at", "y_title", "n_title", "line_label", "interval") + LINES_PANEL_KEYS
INTERVAL_KEYS = frozenset({"lo", "hi", "text"})                # dot_strip: a stored interval per one-row cell
INTERVAL_TEXT = "{value} ({lo}–{hi})"
CROSSING_TEXT_KEYS = ("y_title", "n_title", "line_label")     # crossing, panel 0 (the rate_model panel) only
# the keys an item may carry; anything else (a misspelt "expext") is a spec error, never silently ignored
ITEM_KEYS = {"written annotation": frozenset({"panel", "series", "x", "text", "provenance"}),
             "derived annotation": frozenset({"panel", "series", "x", "derive", "fmt", "text", "expect", "provenance"}),
             "line crossing annotation": frozenset({"panel", "derive", "fmt", "text", "expect", "provenance"}),
             "derive": frozenset({"fn", "of", "panel"}),
             "reference": frozenset({"panel", "value", "label", "provenance", "source", "series", "x"}),
             "x marker": frozenset({"panel", "x", "label", "provenance", "source"}),
             "fit": frozenset({"fn", "series", "project_to", "exponent_fmt", "r2_fmt", "fmt", "text", "expect"})}
FIT_ROLES = ("exponent", "r2", "projected")                    # the keys of a fit's expect, per series
INTERNAL_KEYS = frozenset({"_prov", "_label"})                 # set by validate_figure itself


def _known_keys(item, kind, where):
    bad = sorted(set(item) - ITEM_KEYS[kind] - INTERNAL_KEYS)
    if bad:
        raise SpecError(f"{where}: unknown key(s) {bad} for a {kind}; allowed: {sorted(ITEM_KEYS[kind])} "
                        f"(a misspelt key would be ignored, e.g. an `expect` that is never checked)")


class FormSpec:
    """fn draws a variant; panels = (min, max); check(fig, where) validates the form's shape; items = the spec item
    kinds (ITEM_KINDS) the form draws; keys = the FORM_PANEL_KEYS it uses; positive = zero-based bars (no value
    below 0). Anything else in a spec is refused, never dropped."""

    def __init__(self, fn, panels, check=None, items=(), keys=(), positive=False):
        self.fn, self.panels, self.check = fn, panels, check
        self.items, self.keys, self.positive = frozenset(items), frozenset(keys), positive


FORMS = {}


def form(name, panels=(1, 1), check=None, items=(), keys=(), positive=False):
    def deco(fn):
        FORMS[name] = FormSpec(fn, panels, check, items, keys, positive)
        return fn
    return deco


def _typed(d, k, typ, where, what):
    """d[k], when present, must be of `typ` (a wrong JSON type is a spec error, not a traceback)."""
    if k in d and (not isinstance(d[k], typ) or isinstance(d[k], bool)):
        raise SpecError(f"{where}: '{k}' must be {what}, got {type(d[k]).__name__} {d[k]!r}")


def _entries(lst, where, name):
    for j, e in enumerate(lst):
        if not isinstance(e, dict):
            raise SpecError(f"{where} {name}[{j}]: must be an object, got {type(e).__name__} {e!r}")


def _validate_value_text(item, where, need_value=True):
    _fmt_ok(item.get("fmt", "{:g}"), f"{where} fmt")
    t = item.get("text", "{value}")
    if need_value and "{value}" not in t:
        raise SpecError(f"{where}: a derived text must contain {{value}} (the computed number goes there), got {t!r}")
    if item.get("provenance", "INFERRED") != "INFERRED":
        raise SpecError(f"{where}: a derived value is INFERRED, not {item['provenance']!r}")
    if "expect" in item and not isinstance(item["expect"], (str, dict)):
        raise SpecError(f"{where}: expect must be the printed text as a string")


def _validate_pair(fig, d, names, where, allow_crossing=True):
    fn = _need(d, "fn", where)
    if fn not in DERIVED or DERIVED[fn].kind != "pair":
        raise SpecError(f"{where}: unknown pair series {fn!r}; known: "
                        f"{sorted(k for k, v in DERIVED.items() if v.kind == 'pair')}")
    if fn == "crossing" and not allow_crossing:
        raise SpecError(f"{where}: crossing belongs to an annotation on a rate_model panel")
    if fn == "line_crossing" and not allow_crossing:
        raise SpecError(f"{where}: line_crossing belongs to an annotation of a lines figure")
    of = _need(d, "of", where)
    if not (isinstance(of, list) and len(of) == 2 and all(s in names for s in of)):
        raise SpecError(f"{where}: 'of' must name two series of the figure, got {of!r}; series: {names}")


def validate_types(fig, w):
    """JSON types of every container the spec reads (review #11)."""
    for k in ("x", "where", "prefix", "feed", "delta", "total", "expect", "short_labels"):
        _typed(fig, k, dict, w, "an object")
    for k in ("series", "panels", "annotations", "refs"):
        _typed(fig, k, list, w, "a list")
    for k in ("series", "panels", "annotations", "refs"):
        _entries(fig.get(k) or [], w, k)
    for j, p in enumerate(fig.get("panels") or []):
        for k in ("where", "prefix"):
            _typed(p, k, dict, f"{w} panels[{j}]", "an object")
    x = fig.get("x") or {}
    _typed(x, "labels", dict, f"{w} x", "an object")
    _typed(x, "values", list, f"{w} x", "a list")
    for k in ("from_label", "field", "group", "fmt"):
        _typed(x, k, str, f"{w} x", "a string")
    for k, by_s in (fig.get("expect") or {}).items():
        if not isinstance(by_s, dict) or not all(isinstance(v, dict) for v in by_s.values()):
            raise SpecError(f"{w} expect[{k}]: must be {{series: {{x: printed text}}}}")
    feed = fig.get("feed") or {}
    for k in ("x", "panels", "series"):
        _typed(feed, k, list, f"{w} feed", "a list")
    _typed(feed, "short_labels", dict, f"{w} feed", "an object")
    for k in ("delta", "total"):
        _typed(fig.get(k) or {}, "expect", dict, f"{w} {k}", "an object")


def validate_figure(fig, i, sources):
    w = f"figures[{i}]"
    if not isinstance(fig, dict):
        raise SpecError(f"{w}: a figure must be an object, got {type(fig).__name__} {fig!r}")
    fid = _need(fig, "id", w)
    if not isinstance(fid, str) or not ID_RE.match(fid):
        raise SpecError(f"{w}: id {fid!r} must match [A-Za-z0-9_-]+ (it names the output files)")
    w = f"figure {fid}"
    validate_types(fig, w)
    fm = _need(fig, "form", w)
    if not isinstance(fm, str) or fm not in FORMS:
        raise SpecError(f"{w}: unknown form {fm!r}; implemented: {sorted(FORMS)} (heatmap, table are later work "
                        f"items K7–K8)")
    if "x_scale" in fig and fm != "lines":
        raise SpecError(f"{w}: 'x_scale' belongs to the lines form ({fm} would ignore it)")
    pre = fig.get("preset", "article")
    if pre not in SK.PRESETS:
        raise SpecError(f"{w}: unknown preset {pre!r}; known: {sorted(SK.PRESETS)}")
    for k in ("title", "alt"):
        if not str(_need(fig, k, w)).strip():
            raise SpecError(f"{w}: '{k}' is empty")
    x = _need(fig, "x", w)
    if sum(k in x for k in ("from_label", "field", "group")) != 1:
        raise SpecError(f"{w}: x needs exactly one of 'from_label' (regex, group 1), 'field' (numeric) or 'group' "
                        f"(categorical)")
    if "from_label" in x:
        try:
            rx = re.compile(x["from_label"])
        except re.error as e:
            raise SpecError(f"{w}: x.from_label is not a valid regex: {e}")
        if rx.groups < 1:
            raise SpecError(f"{w}: x.from_label needs one capture group")
    if "group" not in x:
        _fmt_ok(x.get("fmt", "{:g}"), f"{w} x.fmt")
        if "labels" in x:
            raise SpecError(f"{w}: x.labels is for a categorical x ('group'); a numeric x prints x.fmt(x × x.scale) "
                            f"(shorten it with short_labels)")
    if "missing_text" in fig and fm != "dumbbell_pair":
        raise SpecError(f"{w}: 'missing_text' belongs to the dumbbell_pair form ({fm} would not print it)")
    series = _need(fig, "series", w)
    if not isinstance(series, list) or not series:
        raise SpecError(f"{w}: 'series' must be a non-empty list")
    names = []
    for j, s in enumerate(series):
        for k in ("name", "source"):
            _need(s, k, f"{w} series[{j}]")
        if s["source"] not in sources:
            raise SpecError(f"{w} series {s['name']!r}: unknown source {s['source']!r}; known: {sorted(sources)}")
        if "labels" in s and (not isinstance(s["labels"], list) or not s["labels"]
                              or not all(isinstance(l, str) for l in s["labels"])):
            raise SpecError(f"{w} series {s['name']!r}: 'labels' must be a non-empty list of label strings")
        if "labels" in s and "label_prefix" in s:
            raise SpecError(f"{w} series {s['name']!r}: give 'labels' or 'label_prefix', not both")
        sw = f"{w} series {s['name']!r}"
        _typed(s, "where", dict, sw, "an object (exact match, merged over the figure's and panel's where)")
        _typed(s, "metric", str, sw, "a string (the row field this series reads)")
        if "scale" in s and (not _num(s["scale"]) or s["scale"] == 0):
            raise SpecError(f"{sw}: scale must be a non-zero number (e.g. 0.001 for ms -> s)")
        if ("metric" in s or "scale" in s) and len(fig.get("panels") or []) != 1:
            raise SpecError(f"{sw}: a series 'metric' or 'scale' overrides the one panel's field; it needs a "
                            f"one-panel figure")
        try:
            SK.color(s.get("color", "accent1"))
        except ValueError as e:
            raise SpecError(f"{w} series {s['name']!r}: {e}")
        names.append(s["name"])
    if len(set(names)) != len(names):
        raise SpecError(f"{w}: duplicate series names")
    panels = _need(fig, "panels", w)
    lo, hi = FORMS[fm].panels
    if not isinstance(panels, list) or not lo <= len(panels) <= hi:
        raise SpecError(f"{w}: form {fm} takes {lo}..{hi} panel(s), got {len(panels) if isinstance(panels, list) else panels!r}"
                        + (" (a second aligned panel is paired_bars)" if fm == "bars" else ""))
    keys = []
    for j, p in enumerate(panels):
        pw = f"{w} panels[{j}]"
        if "derived" in p:
            dn = p["derived"]
            if dn not in DERIVED or DERIVED[dn].kind != "cell":
                raise SpecError(f"{pw}: unknown derived series {dn!r}; known cell series: "
                                f"{sorted(k for k, v in DERIVED.items() if v.kind == 'cell')}")
            if dn == "rate_model":
                n = p.get("n")
                if not (isinstance(n, list) and len(n) == 2 and all(isinstance(v, int) for v in n) and 1 <= n[0] < n[1]):
                    raise SpecError(f"{pw}: rate_model needs 'n': [n0, n1], integers with 1 <= n0 < n1")
            if dn == "step_ms":
                for s in names:
                    constant_for(p, s, pw)
        else:
            _need(p, "metric", pw)
        st = _need(p, "stat", pw)
        if st not in STATS and st not in SPECIAL_STATS:
            raise SpecError(f"{pw}: unknown stat {st!r}; known: {sorted(STATS) + list(SPECIAL_STATS)}")
        if st == "aggregate_field":
            if "derived" in p:
                raise SpecError(f"{pw}: aggregate_field reads one stored column; it cannot be derived")
            _need(p, "field", pw)
            if p.get("reps") == "dots":
                raise SpecError(f"{pw}: aggregate_field has one value per label, no per-request dots")
        if p.get("reps", "none") not in ("dots", "none"):
            raise SpecError(f"{pw}: reps must be 'dots' or 'none'")
        if st == "n" and p.get("reps") == "dots":
            raise SpecError(f"{pw}: stat 'n' counts rows; its dots would be the metric's values drawn on the count "
                            f"axis (drop reps)")
        for k in FORM_PANEL_KEYS:
            if k in p and k not in FORMS[fm].keys:
                raise SpecError(f"{pw}: {fm} does not use panel key {k!r} (it would be ignored); it uses "
                                f"{sorted(FORMS[fm].keys) or 'none of ' + str(list(FORM_PANEL_KEYS))}")
        if "scale" in p and (not _num(p["scale"]) or p["scale"] == 0):
            raise SpecError(f"{pw}: scale must be a non-zero number")
        if "domain" in p and not (isinstance(p["domain"], list) and len(p["domain"]) == 2
                                  and all(_num(v) for v in p["domain"]) and p["domain"][0] < p["domain"][1]):
            raise SpecError(f"{pw}: domain must be [lo, hi] with lo < hi")
        if "color" in p:
            try:
                SK.color(p["color"])
            except ValueError as e:
                raise SpecError(f"{pw}: {e}")
        _fmt_ok(p.get("fmt", "{:g}"), f"{pw} fmt")
        if "interval" in p:
            iv = p["interval"]
            if not isinstance(iv, dict) or not isinstance(iv.get("lo"), str) or not isinstance(iv.get("hi"), str):
                raise SpecError(f"{pw}: interval must be {{\"lo\": <row field>, \"hi\": <row field>}} (+ optional "
                                f"\"text\"), the stored bounds of each one-row cell")
            if sorted(set(iv) - INTERVAL_KEYS):
                raise SpecError(f"{pw}: interval: unknown key(s) {sorted(set(iv) - INTERVAL_KEYS)}; it takes "
                                f"{sorted(INTERVAL_KEYS)}")
            t = iv.get("text", INTERVAL_TEXT)
            if not isinstance(t, str) or not all(f"{{{k}}}" in t for k in ("value", "lo", "hi")):
                raise SpecError(f"{pw}: interval text must contain {{value}}, {{lo}} and {{hi}} (each is checked by "
                                f"expect), got {t!r}")
            try:                                      # review 09 #5: an unknown placeholder is exit 2, not a traceback
                t.format(value="v", lo="l", hi="h")
            except (KeyError, IndexError, ValueError, AttributeError) as e:
                raise SpecError(f"{pw}: interval text {t!r} does not format with {{value}}, {{lo}} and {{hi}} only "
                                f"({type(e).__name__}: {e}); write a literal brace as {{{{ or }}}}")
            if "derived" in p or st == "aggregate_field":
                raise SpecError(f"{pw}: an interval reads stored bounds of a measured row; this panel is "
                                f"{'derived' if 'derived' in p else 'aggregate_field'}")
        keys.append(panel_key(p))
    if len(set(keys)) != len(keys):
        raise SpecError(f"{w}: two panels share the expect key {keys}; give one an 'id'")
    over = [s["name"] for s in series if "metric" in s or "scale" in s]
    if over and ("derived" in panels[0] or panels[0]["stat"] == "aggregate_field"):
        raise SpecError(f"{w} series {over[0]!r}: 'metric' / 'scale' override a measured panel's field; panel 0 is "
                        f"{'derived' if 'derived' in panels[0] else 'aggregate_field'}")
    both = [s["name"] for s in series if "scale" in s]
    if both and "scale" in panels[0]:                 # review 09 #7: two factors would multiply
        raise SpecError(f"{w} series {both[0]!r}: a series 'scale' and the panel's 'scale' would multiply; give the "
                        f"unit conversion once (on the series, or on the panel when every series shares it)")
    if FORMS[fm].check:                               # form shape first: its message is the useful one
        FORMS[fm].check(fig, w)
    for pk, by_s in (fig.get("expect") or {}).items():
        if pk not in keys:
            raise SpecError(f"{w} expect: unknown panel key {pk!r}; panels: {keys}")
        for sn, by_x in by_s.items():
            if sn not in names:
                raise SpecError(f"{w} expect[{pk}]: unknown series {sn!r}; series: {names}")
            for xkey, val in by_x.items():
                xk(fig, xkey)
                if not isinstance(val, str):
                    raise SpecError(f"{w} expect[{pk}][{sn}][{xkey}]: give the printed text as a string, e.g. \"16.6\"")
    drawn = FORMS[fm].items
    crossing_xs = set()

    def drawable(kind, where):
        if kind not in drawn:
            raise SpecError(f"{where}: {fm} does not draw a {kind} (it would be listed in values.md and the table "
                            f"twin but missing from the figure); {fm} draws "
                            f"{', '.join(sorted(drawn)) if drawn else 'no annotations or references'}")
    for j, a in enumerate(fig.get("annotations") or []):
        aw = f"{w} annotations[{j}]"
        lc = isinstance(a.get("derive"), dict) and a["derive"].get("fn") == "line_crossing"
        _known_keys(a, "line crossing annotation" if lc else "written annotation" if "derive" not in a
                    else "derived annotation", aw)
        if isinstance(a.get("derive"), dict):
            _known_keys(a["derive"], "derive", f"{aw} derive")
        if lc:                                         # lines: the x is computed (where the two lines cross)
            drawable("line crossing annotation", aw)
            _validate_pair(fig, a["derive"], names, f"{aw} derive")
            pi = panel_index(fig, a["derive"].get("panel", a.get("panel", 0)), aw)
            if "panel" in a and "panel" in a["derive"] and panel_index(fig, a["panel"], aw) != pi:
                raise SpecError(f"{aw}: 'panel' and 'derive.panel' name different panels")
            _validate_value_text(a, aw)
            a["_prov"] = "INFERRED"
            continue
        _need(a, "x", aw)
        xk(fig, a["x"])
        d = a.get("derive")
        drawable("written annotation" if d is None else "crossing annotation"
                 if isinstance(d, dict) and d.get("fn") == "crossing" else "derived annotation", aw)
        if "derive" in a:
            _typed(a, "derive", dict, aw, "an object")
            if d.get("fn") == "crossing" and fm == "crossing":
                if xk(fig, a["x"]) in crossing_xs:
                    raise SpecError(f"{aw}: two crossing annotations at x {a['x']} (the crossing form draws one per "
                                    f"small plot)")
                crossing_xs.add(xk(fig, a["x"]))
            _validate_pair(fig, d, names, f"{aw} derive")
            panel_index(fig, d.get("panel", a.get("panel", 0)), aw)
            _validate_value_text(a, aw)
            if "series" in a and a["series"] not in names:
                raise SpecError(f"{aw}: unknown series {a['series']!r}")
            a["_prov"] = "INFERRED"
            continue
        for k in ("series", "text"):
            _need(a, k, aw)
        if a["series"] not in names:
            raise SpecError(f"{aw}: unknown series {a['series']!r}")
        panel_index(fig, a.get("panel", 0), aw)
        a["_prov"] = _has_provenance(a, aw)
    for j, r in enumerate(fig.get("refs") or []):
        rw = f"{w} refs[{j}]"
        if fm == "lines" and "x" in r and "series" not in r:   # lines: a vertical marker at an x
            _known_keys(r, "x marker", rw)
            _need(r, "label", rw)
            if not _num(r["x"]) or (fig.get("x_scale") == "log" and r["x"] <= 0):
                raise SpecError(f"{rw}: an x marker's x must be a number (> 0 on a log x axis)")
            drawable("x marker", rw)
        else:
            _known_keys(r, "reference", rw)
            for k in ("value", "label"):
                _need(r, k, rw)
            if not _num(r["value"]):
                raise SpecError(f"{rw}: value must be a number")
            if ("series" in r) != ("x" in r):
                raise SpecError(f"{rw}: a reference tick needs both 'series' and 'x' (a line needs neither)")
            drawable("reference tick" if "x" in r else "reference line", rw)
        if "series" in r and r["series"] not in names:
            raise SpecError(f"{rw}: unknown series {r['series']!r}")
        panel_index(fig, r.get("panel", 0), rw)
        _typed(r, "label", str, rw, "a string")
        r["_prov"] = _has_provenance(r, rw)
        # a reference is drawn in the reference style, never the INFERRED one, so its label carries its tag
        r["_label"] = r["label"] if r["_prov"] in tags_in(r["label"]) else f"{r['label']} ({r['_prov']})"
    if "delta" in fig:
        if fm != "dumbbell_pair":
            raise SpecError(f"{w}: 'delta' belongs to the dumbbell_pair form")
        _validate_pair(fig, fig["delta"], names, f"{w} delta", allow_crossing=False)
        _validate_value_text(fig["delta"], f"{w} delta")
        for xkey, v in (fig["delta"].get("expect") or {}).items():
            xk(fig, xkey)
            if not isinstance(v, str):
                raise SpecError(f"{w} delta expect[{xkey}]: give the printed text as a string")
    if "total" in fig:
        if fm != "stacked_split":
            raise SpecError(f"{w}: 'total' belongs to the stacked_split form")
        t = fig["total"]
        if ("metric" in t) == ("derived" in t):
            raise SpecError(f"{w} total: give exactly one of 'metric' or 'derived'")
        if "derived" in t and (t["derived"] not in DERIVED or DERIVED[t["derived"]].kind != "cell"):
            raise SpecError(f"{w} total: unknown derived series {t['derived']!r}")
        if _need(t, "stat", f"{w} total") not in STATS and t["stat"] != "rep_mean":
            raise SpecError(f"{w} total: unknown stat {t['stat']!r}")
        _fmt_ok(t.get("fmt", "{:g}"), f"{w} total fmt")
        for sn, by_x in (t.get("expect") or {}).items():
            if sn not in names:
                raise SpecError(f"{w} total expect: unknown series {sn!r}")
            for xkey, v in by_x.items():
                xk(fig, xkey)
                if not isinstance(v, str):
                    raise SpecError(f"{w} total expect[{sn}][{xkey}]: give the printed text as a string")
    feed = fig.get("feed")
    if feed is not None:
        fp = feed.get("preset", "feed-1x1")
        if not fp.startswith("feed-") or fp not in SK.PRESETS:
            raise SpecError(f"{w} feed: preset {fp!r} must be feed-1x1 or feed-4x5")
        for j in feed.get("panels", range(len(panels))):
            if not isinstance(j, int) or not 0 <= j < len(panels):
                raise SpecError(f"{w} feed: panel {j} out of range")
        for sn in feed.get("series", names):
            if sn not in names:
                raise SpecError(f"{w} feed: unknown series {sn!r}")
    return fid


# ============================================================ loading + computing
def load(spec_path, repo=None, draft=False, only=None):
    raw = read_bytes(spec_path)
    try:
        spec = json.loads(raw)
    except ValueError as e:
        raise SpecError(f"{spec_path} is not valid JSON: {e}")
    spec_sha = hashlib.sha256(raw).hexdigest()
    if repo is None:
        repo = git_toplevel(os.path.dirname(os.path.abspath(spec_path)))
        if repo is None:
            raise SpecError("the spec is not inside a git repo; pass --repo DIR (inputs are repo-relative)")
    repo = os.path.abspath(repo)
    sources = _need(spec, "sources", "spec")
    figs = _need(spec, "figures", "spec")
    rounding = spec.get("rounding", "half_even")
    if rounding not in ROUNDINGS:
        raise SpecError(f"spec: rounding {rounding!r} must be one of {ROUNDINGS}")
    if not isinstance(sources, dict) or not isinstance(figs, list) or not figs:
        raise SpecError("spec: 'sources' must be an object and 'figures' a non-empty list")
    for sid, v in sources.items():
        source_spec(sid, v)
    ids = [validate_figure(f, i, sources) for i, f in enumerate(figs)]
    if len(set(ids)) != len(ids):
        raise SpecError("spec: duplicate figure ids")
    if only:
        unknown = sorted(set(only) - set(ids))
        if unknown:
            raise SpecError(f"--only: unknown figure id(s) {unknown}; spec has {ids}")
        figs = [f for f in figs if f["id"] in only]
    used = sorted({s["source"] for f in figs for s in f["series"]})
    inputs, rows, warnings, row_file = {}, {}, [], {}
    for sid in used:
        inputs[sid], rows[sid] = read_source(repo, sid, sources[sid], draft, warnings, row_file)
    try:
        spec_rel = os.path.relpath(os.path.abspath(spec_path), repo).replace(os.sep, "/")
    except ValueError:
        spec_rel = os.path.abspath(spec_path)
    D = {"spec": spec, "spec_path": os.path.abspath(spec_path), "spec_rel": spec_rel, "spec_sha": spec_sha,
         "repo": repo, "draft": draft, "inputs": inputs, "rows": rows, "warnings": warnings, "figures": [],
         "rounding": rounding, "row_file": row_file}
    for f in figs:
        D["figures"].append(compute_figure(f, D))
    return D


def x_of(label, rows, xspec, where):
    if "from_label" in xspec:
        m = re.search(xspec["from_label"], label)
        if not m:
            raise SpecError(f"{where}: label {label!r} does not match x.from_label {xspec['from_label']!r} "
                            f"(select the series' rows with 'labels' or a tighter 'label_prefix')")
        return parse_x_key(m.group(1))
    vals = {r.get(xspec["field"]) for r in rows}
    if len(vals) != 1 or not _num(next(iter(vals))):
        raise SpecError(f"{where}: x.field {xspec['field']!r} is not one number within label {label!r}: {sorted(map(str, vals))}")
    return parse_x_key(next(iter(vals)))


def x_text(fig, x):
    xs = fig["x"]
    if "group" in xs:
        return str((xs.get("labels") or {}).get(x, x))
    return true_minus(xs.get("fmt", "{:g}").format(x * xs.get("scale", 1)))


def x_label(fig, var, x):
    """The x text as drawn in a variant: short_labels may shorten it too (e.g. long config names on a phone)."""
    t = x_text(fig, x)
    return var["short"].get(t, t)


def series_groups(fig, s, pan_where, pan_prefix, D, w):
    """{x: (labels, rows)} for one series under the merged where/prefix."""
    sel = select_rows(D["rows"][s["source"]], pan_where, pan_prefix)
    if "labels" in s:
        sel = [r for r in sel if str(r.get("label")) in s["labels"]]
        seen = {str(r.get("label")) for r in sel}
        for lab in s["labels"]:
            if lab not in seen:
                D["warnings"].append(f"{w} series {s['name']!r}: label {lab!r} has no rows")
    elif s.get("label_prefix"):
        sel = [r for r in sel if str(r.get("label", "")).startswith(s["label_prefix"])]
    out = {}
    src = D["spec"]["sources"][s["source"]]
    pool = not isinstance(src, dict) or "glob" not in src or src.get("pool_files")

    def one_file(key, grp):                            # review 09 #2: a rerun's second file is no silent mean
        files = sorted({D["row_file"][id(r)] for r in grp if id(r) in D["row_file"]})
        if not pool and len(files) > 1:
            raise SpecError(f"{w} series {s['name']!r} x {key}: the cell pools rows of {len(files)} files of glob "
                            f"source {s['source']!r} ({', '.join(files)}); select one file per cell (a tighter glob, "
                            f"a `keys` field from the path, a series 'where'), or set \"pool_files\": true on the "
                            f"source to average across files on purpose")
    if is_cat(fig):
        g = fig["x"]["group"]
        lack = [r for r in sel if g not in r]
        if lack:                                       # they would pool under an x printed "None"
            raise SpecError(f"{w} series {s['name']!r}: {len(lack)} of {len(sel)} selected rows have no field {g!r} "
                            f"(x.group); select the rows that have it (a series 'where', or the figure's where), or "
                            f"check the source's keys regex")
        for key, grp in group_rows(sel, g).items():
            one_file(key, grp)
            labs = sorted({str(r["label"]) for r in grp if "label" in r}) or [f"{g}={key}"]
            out[key] = (labs, grp)
        return out
    for lab, grp in group_rows(sel, "label").items():
        x = x_of(lab, grp, fig["x"], w)
        one_file(x, grp)
        if x in out:
            raise SpecError(f"{w} series {s['name']!r}: labels {out[x][0][0]!r} and {lab!r} give the same x {x}")
        out[x] = ([lab], grp)
    return out


def cell_source(D, sid, grp):
    """The source text of a cell: the input's path, or for a multi-file source (glob) the files its rows came from."""
    files = sorted({D["row_file"][id(r)] for r in grp if id(r) in D["row_file"]})
    return ", ".join(files) if files else D["inputs"][sid].get("path", D["inputs"][sid].get("glob"))


def merged(fig, pan, agg=False):
    where = dict(fig.get("where") or {})
    if agg and "kind" not in (pan.get("where") or {}):
        where["kind"] = "aggregate"
    where.update(pan.get("where") or {})
    prefix = dict(fig.get("prefix") or {})
    prefix.update(pan.get("prefix") or {})
    return where, prefix


def table_provenance(D, sid):
    """The declared provenance of an md_table source (its cells are values as printed in a report), else None."""
    rec = D["inputs"][sid]
    return rec["provenance"] if rec.get("format") == "md_table" else None


def cell_from(pan, grp, series, w, ser=None, table=None):
    kinds = sorted({str(r["kind"]) if "kind" in r else "(none)" for r in grp})
    if len(kinds) > 1:                                 # review #6: the p50 trap through the back door
        raise SpecError(f"the cell mixes {' and '.join('kind=' + k for k in kinds)} rows (pooled into one "
                        f"statistic); add \"where\": {{\"kind\": \"request\"}} (or the kind you mean) to the figure or panel")
    if "derived" in pan:
        c = DERIVED[pan["derived"]].fn(grp, pan, series)
        c["provenance"] = "INFERRED"
        c["formula"] = DERIVED[pan["derived"]].formula
    else:
        ser = ser or {}
        metric = ser.get("metric", pan["metric"])
        c = compute_stat(grp, metric, pan["stat"], pan.get("field"), pan.get("rep_field", "rep"))
        c["provenance"] = "MEASURED"
        if table:                                     # a report-table cell: one printed value, its declared provenance
            if len(grp) != 1 or pan["stat"] == "n":
                raise SpecError(f"a report-table cell is one printed value; the cell has {len(grp)} rows and stat "
                                f"{pan['stat']!r} (select one row per cell; stat 'n' counts rows)")
            c["provenance"], c["stat_text"] = table, "as printed in the report table"
        if "metric" in ser or "scale" in ser:        # this series reads its own field / unit (e.g. ms -> s)
            sc = ser.get("scale")
            if sc:
                c["value"] *= sc
                c["dots"] = [(t, v * sc) for t, v in c["dots"]]
            c["stat_text"] += f" of `{metric}`" + (f" ×{sc:g}" if sc else "")
        iv = pan.get("interval")
        if iv:                                        # a stored interval (e.g. a bootstrap CI) belongs to one row
            if len(grp) != 1:
                raise SpecError(f"interval {iv['lo']!r}–{iv['hi']!r}: the cell has {len(grp)} rows; a stored interval "
                                f"belongs to one row (select one row per cell)")
            lo, hi = grp[0].get(iv["lo"]), grp[0].get(iv["hi"])
            if not (_num(lo) and _num(hi)) or lo > hi:
                raise SpecError(f"interval: the row needs numeric {iv['lo']!r} <= {iv['hi']!r}, got {lo!r}, {hi!r}")
            k = ser.get("scale") or 1
            c["lo"], c["hi"] = lo * k, hi * k
            c["stat_text"] += f"; interval `{iv['lo']}`–`{iv['hi']}` of the row"
    sc = pan.get("scale")
    if sc:
        c["value"] *= sc
        c["dots"] = [(t, v * sc) for t, v in c["dots"]]
        c["stat_text"] += f" ×{sc:g}"
        if "lo" in c:
            c["lo"], c["hi"] = c["lo"] * sc, c["hi"] * sc
    if "lo" in c:                                     # review 09 #6: a negative scale swaps the bounds
        c["lo"], c["hi"] = sorted((c["lo"], c["hi"]))
    return c


def compute_figure(fig, D):
    """Resolve every (panel, series, x) cell: value, printed text, statistic, rows, source; then the derived
    items (annotations, delta, totals)."""
    w = f"figure {fig['id']}"
    cells, xs_seen = {}, []
    for pi, pan in enumerate(fig["panels"]):
        pwhere, prefix = merged(fig, pan, pan["stat"] == "aggregate_field")
        for s in fig["series"]:
            where = {**pwhere, **(s.get("where") or {})}   # a series where (exact match) goes over the panel's
            where_text = ", ".join(f"{k}={v}" for k, v in where.items()) or "all rows"
            for x, (labs, grp) in series_groups(fig, s, where, prefix, D, w).items():
                try:
                    c = cell_from(pan, grp, s["name"], w, s, table_provenance(D, s["source"]))
                except SpecError as e:
                    raise SpecError(f"{w} series {s['name']!r} label {', '.join(labs)}: {e}")
                pf = pan.get("fmt", "{:g}")
                printed = fmt_value(pf, c["value"], D["rounding"])
                if "lo" in c:                          # the interval is printed with the value, one expect text
                    printed = pan["interval"].get("text", INTERVAL_TEXT).format(
                        value=printed, lo=fmt_value(pf, c["lo"], D["rounding"]), hi=fmt_value(pf, c["hi"], D["rounding"]))
                    if not c["lo"] <= c["value"] <= c["hi"]:
                        D["warnings"].append(f"{w} series {s['name']!r} x {x}: the value {c['value']:g} lies outside "
                                             f"its interval {c['lo']:g}–{c['hi']:g}")
                c.update(printed=printed, label=labs[0], labels=labs,
                         source=cell_source(D, s["source"], grp), where=where_text,
                         stat_text=f"{c['stat_text']} ({where_text})", panel=pi, series=s["name"], x=x)
                cells[(pi, s["name"], x)] = c
                if x not in xs_seen:
                    xs_seen.append(x)
    if fig["x"].get("values"):
        xs = [xk(fig, v) for v in fig["x"]["values"]]
    else:
        xs = xs_seen if is_cat(fig) else sorted(xs_seen)
    if not cells:
        raise SpecError(f"{w}: no rows match any series (check where/prefix/label_prefix/labels)")
    for s in fig["series"]:                            # review #10: a typo'd selector is not a warning
        if not any(k[1] == s["name"] for k in cells):
            sel = (f"labels {s['labels']}" if "labels" in s else f"label_prefix {s.get('label_prefix', '')!r}")
            raise SpecError(f"{w}: series {s['name']!r} matches no row in any panel (source {s['source']!r}, {sel}, "
                            f"where/prefix of the figure and panels); check the selector")
    if FORMS[fig["form"]].positive:                    # review #3: a bar below 0 cannot encode its value
        for (pi, sn, x), c in cells.items():
            if c["value"] < 0:
                raise SpecError(f"{w}: {fig['form']} draws zero-based bars, but {sn!r} at x {x} "
                                f"({panel_key(fig['panels'][pi])}) is {c['printed']}; bars are zero-based and "
                                f"positive: use dot_strip or dumbbell_pair for values below 0")
    xs_text = {}
    for x in xs:                                       # review #12: two rows with one heading
        t = x_text(fig, x)
        if t in xs_text:
            raise SpecError(f"{w}: x values {xs_text[t]} and {x} print the same x text {t!r} (x.fmt / x.scale / "
                            f"x.labels); a reader could not tell the rows apart")
        xs_text[t] = x
    for j, a in enumerate(fig.get("annotations") or []):   # review #2: an item at an x the figure has not
        if "x" in a and xk(fig, a["x"]) not in xs:          # (a line_crossing has no x: it computes one)
            raise SpecError(f"{w} annotations[{j}]: x {a['x']} is not an x of the figure "
                            f"({', '.join(map(str, xs))}); the annotation would not be drawn")
    for j, r in enumerate(fig.get("refs") or []):
        if "x" not in r or "series" not in r:          # a line, or a lines x marker (any x on the axis)
            continue
        x = xk(fig, r["x"])
        if x not in xs:
            raise SpecError(f"{w} refs[{j}]: x {r['x']} is not an x of the figure ({', '.join(map(str, xs))}); the "
                            f"reference tick would not be drawn")
        pi = panel_index(fig, r.get("panel", 0), w)
        if (pi, r["series"], x) not in cells:
            raise SpecError(f"{w} refs[{j}]: series {r['series']!r} has no value at x {x} "
                            f"({panel_key(fig['panels'][pi])}); the reference tick would not be drawn")
    for pi, pan in enumerate(fig["panels"]):
        for s in fig["series"]:
            for x in xs:
                if (pi, s["name"], x) not in cells:
                    D["warnings"].append(f"{w}: no rows for series {s['name']!r} at x {x} (panel {panel_key(pan)})")
    footer = fig.get("footer", "")
    agg = [p["field"] for p in fig["panels"] if p["stat"] == "aggregate_field"]
    if agg:
        footer = (footer + " · " if footer else "") + "; ".join(f"{f} of aggregate rows (not a mean of requests)" for f in agg)
    F = {"fig": fig, "cells": cells, "xs": xs, "footer": footer, "items": []}
    compute_items(F, D)
    return F


def _fill(text, value, ops):
    t = text.replace("{value}", value)
    if ops:
        t = t.replace("{a}", ops[0]["printed"]).replace("{b}", ops[1]["printed"])
    if "INFERRED" not in tags_in(t):                   # either spelling; the figure prints the plain word
        t += " (INFERRED)"
    return t


def compute_items(F, D):
    """Derived and as-written items printed beside the cells: annotations, the dumbbell delta, stacked totals."""
    fig, w = F["fig"], f"figure {F['fig']['id']}"
    items = F["items"]
    if fig["form"] == "lines":                         # log-axis domain check, then the power-law fits
        compute_fits(F, D)
    for j, a in enumerate(fig.get("annotations") or []):
        x = xk(fig, a["x"]) if "x" in a else None      # a line_crossing computes its x
        if "derive" in a:
            d = a["derive"]
            pi = panel_index(fig, d.get("panel", a.get("panel", 0)), w)
            r = DERIVED[d["fn"]].fn(F, pi, d["of"], x)
            if d["fn"] == "line_crossing":             # the value is an x: printed like the x axis, fmt(x × scale)
                x = r["value"]
                vt = fmt_value(a.get("fmt", fig["x"].get("fmt", "{:g}")), r["value"] * fig["x"].get("scale", 1),
                               D["rounding"])
            else:
                vt = fmt_value(a.get("fmt", "{:g}"), r["value"], D["rounding"])
            items.append({"kind": "annotation", "fn": d["fn"], "panel": pi, "series": a.get("series", d["of"][0]),
                          "x": x, "value": r["value"], "printed": vt, "text": _fill(a.get("text", "{value}"), vt, r["operands"]),
                          "formula": r["formula"], "expect": a.get("expect"), "provenance": "INFERRED",
                          "in_range": r.get("in_range", True),
                          "source": r.get("source") or ", ".join(sorted({c["source"] for c in r["operands"]})),
                          "id": f"annotations[{j}]",
                          **({"of": r["of"], "bracket": r["bracket"], "y": r["y"], "must_draw": True}
                             if d["fn"] == "line_crossing" else {})})
        else:
            if NUM_RE.search(a["text"]):
                D["warnings"].append(f"{w} annotations[{j}]: {a['text']!r} prints numbers as written in the spec "
                                     f"(not computed); use \"derive\" (ratio, difference, pct_change, crossing) so "
                                     f"they are checked")
            items.append({"kind": "annotation", "panel": panel_index(fig, a.get("panel", 0), w), "series": a["series"],
                          "x": x, "text": a["text"], "printed": a["text"], "provenance": a["_prov"],
                          "source": "as written in the spec (not computed)", "written": True,
                          "id": f"annotations[{j}]"})
    if "delta" in fig:
        d = fig["delta"]
        exp = {xk(fig, k): v for k, v in (d.get("expect") or {}).items()}
        for x in F["xs"]:
            if all((0, s, x) in F["cells"] for s in d["of"]):
                r = DERIVED[d["fn"]].fn(F, 0, d["of"], x)
                vt = fmt_value(d.get("fmt", "{:g}"), r["value"], D["rounding"])
                items.append({"kind": "delta", "fn": d["fn"], "panel": 0, "series": d["of"][0], "x": x,
                              "value": r["value"], "printed": vt, "text": _fill(d.get("text", "{value}"), vt, r["operands"]),
                              "formula": r["formula"], "expect": exp.pop(x, None), "provenance": "INFERRED",
                              "source": ", ".join(sorted({c["source"] for c in r["operands"]})), "id": "delta"})
        for x, want in exp.items():                   # an expected delta that cannot be computed is a mismatch
            items.append({"kind": "delta", "panel": 0, "series": d["of"][0], "x": x, "value": None, "printed": None,
                          "text": "", "formula": "no value: a state has no rows", "expect": want,
                          "provenance": "INFERRED", "source": "", "id": "delta"})
    if fig["form"] == "stacked_split":
        compute_totals(F, D)


def compute_totals(F, D):
    fig, w = F["fig"], f"figure {F['fig']['id']}"
    t = fig.get("total")
    pans = fig["panels"]
    fmt = (t or {}).get("fmt", pans[0].get("fmt", "{:g}"))
    exp = {(sn, xk(fig, k)): v for sn, by_x in ((t or {}).get("expect") or {}).items() for k, v in by_x.items()}
    for s in fig["series"]:
        for x in F["xs"]:
            segs = [F["cells"].get((pi, s["name"], x)) for pi in range(len(pans))]
            if any(c is None for c in segs):
                continue
            ssum = sum(c["value"] for c in segs)
            if t:
                where, prefix = merged(fig, t)
                where.update(s.get("where") or {})     # the series' own rows, as in its segments
                g = series_groups(fig, s, where, prefix, D, w).get(x)
                if g is None:
                    raise SpecError(f"{w} total: no rows for series {s['name']!r} at x {x}")
                c = cell_from(t, g[1], s["name"], w, table=table_provenance(D, s["source"]))
                if abs(c["value"] - ssum) > 1e-6 * max(1.0, abs(c["value"])):
                    raise SpecError(f"{w} total: the segments of {s['name']!r} at x {x} do not add up to the total "
                                    f"({' + '.join(f'{v['value']:.6g}' for v in segs)} = {ssum:.6g}, "
                                    f"{t.get('metric') or t.get('derived')} {t['stat']} {c['value']:.6g}); the "
                                    f"segments must partition the total")
                prov, formula, value, src = c["provenance"], f"total: {c['stat_text']}", c["value"], segs[0]["source"]
            else:
                prov, value, src = "INFERRED", ssum, segs[0]["source"]
                formula = f"total = sum of segments ({' + '.join(panel_key(p) for p in pans)})"
            vt = fmt_value(fmt, value, D["rounding"])
            unit = (t or {}).get("unit", pans[0].get("unit", ""))
            F["items"].append({"kind": "total", "panel": "total", "series": s["name"], "x": x, "value": value,
                               "printed": vt, "text": vt + (f" {unit}" if unit else ""),
                               "formula": formula, "expect": exp.pop((s["name"], x), None), "provenance": prov,
                               "source": src, "id": "total"})
    for (sn, x), want in exp.items():
        F["items"].append({"kind": "total", "panel": "total", "series": sn, "x": x, "value": None, "printed": None,
                           "text": "", "formula": "no value: a segment has no rows", "expect": want,
                           "provenance": "", "source": "", "id": "total"})


def check_expect(F):
    """List of mismatches for one computed figure (cells, then derived items)."""
    fig, out = F["fig"], []
    for pi, pan in enumerate(fig["panels"]):
        pk = panel_key(pan)
        for sn, by_x in ((fig.get("expect") or {}).get(pk) or {}).items():
            for xkey, want in by_x.items():
                x = xk(fig, xkey)
                c = F["cells"].get((pi, sn, x))
                got = c["printed"] if c else None
                if not same_printed(want, got):
                    msg = (f"{fig['id']} {pk} series {sn!r} x {xkey}: expected {want!r}, computed "
                           + (f"{got!r} ({c['stat_text']}, raw {c['value']:.6g}, rows {', '.join(c['labels'])}, "
                              f"{c['source']})" if c else "nothing (no rows)"))
                    out.append({"figure": fig["id"], "panel": pk, "series": sn, "x": xkey, "expected": want,
                                "computed": got, "message": msg})
                elif c:
                    c["expect"] = want
    for it in F["items"]:
        want = it.get("expect")
        if want is None:
            continue
        if not same_printed(want, it["printed"]):
            raw = f", raw {it['value']:.6g}" if it.get("value") is not None else ""
            out.append({"figure": fig["id"], "panel": it["id"], "series": it["series"], "x": it["x"], "expected": want,
                        "computed": it["printed"],
                        "message": f"{fig['id']} {it['id']} ({it['kind']}) {it['series']!r} x {it['x']}: expected "
                                   f"{want!r}, computed {it['printed']!r} ({it['formula']}{raw})"})
        else:
            it["expect_ok"] = True
    return out


# ============================================================ variants and drawing helpers
class Canvas(SK.Canvas):
    """The reader's canvas: every text it draws or measures (title, subtitle, labels, values, legend, axis titles,
    reference labels, footer, tooltips) prints a provenance tag as its plain word (reader(), PLAIN). The strict tags
    stay in data-provenance attributes, values.md and sources.json; the alt text (<desc>) is printed as written."""

    def text(self, x, y, s, *a, **k):
        return super().text(x, y, reader(s), *a, **k)

    def el(self, tag, attrs, title=None):
        return super().el(tag, attrs, None if title is None else reader(title))

    def block(self, y, s, *a, **k):
        return super().block(y, reader(s), *a, **k)

    def header(self, title, subtitle=""):
        return super().header(reader(title), reader(subtitle))

    def footer_height(self, footer):
        return super().footer_height(reader(footer))

    def legend(self, y, items):
        return super().legend(y, [(kind, col, reader(t)) for kind, col, t in items])

    def x_axis(self, scale, ticks, y_top, y_bot, label=None, **k):
        return super().x_axis(scale, ticks, y_top, y_bot, label=None if label is None else reader(label), **k)

    def ref_line(self, x, y0, y1, label, tip=None, **k):
        return super().ref_line(x, y0, y1, reader(label), tip, **k)

    def ref_hline(self, y, x0, x1, label, tip=None, **k):
        return super().ref_hline(y, x0, x1, reader(label), tip, **k)

    def ref_tick(self, x, cy, half, label, tip=None, **k):
        return super().ref_tick(x, cy, half, reader(label), tip, **k)


def text_w(s, fs):
    """Width of a text as the reader's canvas prints it (plain provenance words)."""
    return SK.text_w(reader(s), fs)


def variants(F):
    """The main figure and its feed variant as resolved drawing inputs."""
    fig = F["fig"]

    def with_minus(d):                                 # an x text prints a true minus: a "-5" key still shortens "−5"
        out = dict(d)
        for k, v in d.items():
            out.setdefault(true_minus(k), v)
        return out
    short = with_minus(fig.get("short_labels") or {})
    base = {"preset": fig.get("preset", "article"), "suffix": "", "xs": F["xs"],
            "panels": list(range(len(fig["panels"]))), "series": [s["name"] for s in fig["series"]],
            "title": fig["title"], "subtitle": fig.get("subtitle", ""), "footer": F["footer"],
            "alt": fig["alt"], "short": short}
    out = [base]
    feed = fig.get("feed")
    if feed is not None:
        bad = [v for v in feed.get("x", []) if xk(fig, v) not in F["xs"]]
        if bad:
            raise SpecError(f"figure {fig['id']} feed: x {bad} not among the figure's x values {F['xs']}")
        fs = dict(short)
        fs.update(with_minus(feed.get("short_labels") or {}))
        footer = feed.get("footer", fig.get("footer", ""))
        agg = [fig["panels"][j]["field"] for j in feed.get("panels", base["panels"])
               if fig["panels"][j]["stat"] == "aggregate_field"]
        if agg:
            footer = (footer + " · " if footer else "") + "; ".join(f"{f} of aggregate rows (not a mean of requests)" for f in agg)
        out.append({"preset": feed.get("preset", "feed-1x1"), "suffix": "-feed",
                    "xs": [xk(fig, v) for v in feed.get("x", F["xs"])],
                    "panels": list(feed.get("panels", base["panels"])), "series": list(feed.get("series", base["series"])),
                    "title": feed.get("title", fig["title"]), "subtitle": feed.get("subtitle", fig.get("subtitle", "")),
                    "footer": footer, "alt": feed.get("alt", fig["alt"]), "short": fs})
    for v in out:
        v["uid"] = f"{fig['id']}{v['suffix']}"
        v["file"] = f"{fig['id']}{v['suffix']}.svg"
        seen = {}
        for x in v["xs"]:                              # review #12, after short_labels
            t = x_label(fig, v, x)
            if t in seen:
                raise SpecError(f"figure {v['uid']}: x values {seen[t]} and {x} print the same x text {t!r} "
                                f"(short_labels); a reader could not tell the rows apart")
            seen[t] = x
    return out


def shown_items(F, var, kinds, panel=None):
    names = set(var["series"])
    return [it for it in F["items"] if it["kind"] in kinds and it["x"] in var["xs"] and it["series"] in names
            and (panel is None or it["panel"] == panel) and it.get("printed") is not None]


def draw(F, var):
    """Lay out one variant with its form; returns (svg, alt, printed list)."""
    fig = F["fig"]
    series = [s for s in fig["series"] if s["name"] in var["series"]]
    SK.check_palette(var["preset"], [s.get("color", "accent1") for s in series]
                     + [fig["panels"][i].get("color") for i in var["panels"] if fig["panels"][i].get("color")])
    # the note explains the mark styles, so it goes only where INFERRED marks are drawn (a derived panel);
    # derived TEXT (annotation, delta, total) carries its own INFERRED tag (printed as "derived"). A footer that
    # names the upper-case tag INFERRED is the author's own key; the plain word alone does not count here, because
    # "derived" is ordinary prose in a footer
    inferred = any("derived" in fig["panels"][i] for i in var["panels"])
    if inferred and "INFERRED" not in var["footer"] and INFERRED_NOTE not in var["footer"]:
        var["footer"] = (var["footer"] + " · " if var["footer"] else "") + INFERRED_NOTE
    return FORMS[fig["form"]].fn(F, var, series)


def axis_title(pan, unit_in=True):
    unit = pan.get("unit", "")
    t = pan.get("label", panel_key(pan)) + (f" ({unit})" if unit and unit_in else "")
    return t + (" · INFERRED" if "derived" in pan else "")


def value_text(c, pan, with_unit=True):
    unit = pan.get("unit", "")
    return c["printed"] + (f" {unit}" if unit and with_unit else "")


def axis_ticks(pan, values, preset, refs=()):
    """Zero-based nice ticks over the values (or the panel's fixed domain)."""
    n = 4 if preset.startswith("feed") else 5
    if "domain" in pan:
        lo, hi = pan["domain"]
        out = [v for v in list(values) + list(refs) if v < lo - 1e-9 or v > hi + 1e-9]
        if out:
            raise SK.LayoutError(f"panel {panel_key(pan)}: value {out[0]:g} lies outside the fixed domain [{lo:g}, {hi:g}]")
        return SK.linear_ticks(lo, hi, n)
    vmax = max(list(values) + list(refs) + [0.0])
    vmin = min(list(values) + [0.0])
    return SK.linear_ticks(vmin, vmax, n)


def head_and_centre(cv, var, block_h, legend=None):
    """Header (+ optional legend), then on a fixed-height preset centre the plot block between header and footer."""
    y = cv.header(var["title"], var["subtitle"])
    if legend:
        y = cv.legend(y - cv.size("label") * 0.4, legend) + 4
    if cv.H is not None:
        fh = cv.footer_height(var["footer"])
        y += max(0.0, (cv.H - cv.m - fh - y - block_h) / 2)
    return y


def finish(cv, var, fig, y_end):
    """Footer after the plot (growing canvas) or pinned to the bottom margin (fixed canvas); render; texts."""
    if cv.H is None:
        end_y = cv.footer(y_end, var["footer"])
    else:
        fy = cv.H - cv.m - cv.footer_height(var["footer"])
        if y_end > fy + 0.5:
            raise SK.LayoutError(f"{fig['id']}{var['suffix']} ({var['preset']}): the plot ends at y {y_end:.0f} but "
                                 f"the footer starts at {fy:.0f}; show fewer x/series in `feed` or shorten the title, "
                                 f"subtitle or footer")
        end_y = cv.footer(fy, var["footer"])
    svg, alt = cv.render(var["alt"], end_y)
    var["texts"] = list(cv.texts)
    return svg, alt


def printed_value(c, text):
    return {"text": c["printed"], "shown": text, "kind": "value", "cell": c}


def printed_item(it, text=None):
    return {"text": it["text"] if text is None else text, "kind": it["kind"], "item": it,
            "provenance": it["provenance"], "panel": it["panel"], "series": it["series"], "x": it["x"]}


def tip_of(s, xt, c, pan):
    return (f"{s['name']} at {xt}: {value_text(c, pan)} — {c['stat_text']}; {c['provenance']}; rows "
            f"{', '.join(c['labels'])}; {c['source']}")


# ============================================================ K4 forms
def _zero_based(fig, w, panels):
    """Bars start at 0: a domain that starts above 0 would cut every bar and stretch the gaps between them
    (review #8: domain [60, 130] drew a 2.0x gap as 5.5x). A zoomed axis is for dot_strip and dumbbell_pair."""
    for j in panels:
        dom = fig["panels"][j].get("domain")
        if dom is not None and dom[0] > 0:
            raise SpecError(f"{w} panels[{j}]: {fig['form']} draws zero-based bars, so its domain must start at or "
                            f"below 0, got {dom}; a domain above 0 would stretch the gaps between bars (use dot_strip "
                            f"or dumbbell_pair for a zoomed axis)")


def _bars_check(fig, w):
    _zero_based(fig, w, range(len(fig["panels"])))


def _ref_crosses_bar_end(F, col, refs, texts, vs):
    """True when a value printed at its bar end would be crossed by one of the panel's reference lines (any row) or
    reference ticks (its own row): clear_x would push it to the far side of the mark, where it reads as a value
    beyond the reference (S5.4 F5: "174.5 tok/s" printed right of the 200 tok/s line). The test interval starts at
    the bar end, not at the text: a mark in the 6 px gap between them would also put the value on its far side."""
    sc = col["sc"]
    for (sn, x), t in texts.items():
        end = sc(F["cells"][(col["pi"], sn, x)]["value"])
        x1 = end + 6 + text_w(t, vs)
        for r in refs:
            if "x" in r and (r["series"] != sn or xk(F["fig"], r["x"]) != x):
                continue
            if end - 0.5 < sc(r["value"]) < x1 + 1:
                return True
    return False


@form("paired_bars", panels=(1, 2), check=_bars_check, items=ITEM_KINDS, keys=("reps", "domain"), positive=True)
def form_paired_bars(F, var, series):
    """Rows = x groups (heading = printed x), one bar per series, zero-based; per panel the printed value at each
    bar end, optional per-row dots, reference ticks across a bar and reference lines across the plot; an
    annotation on its own line under its bar. Panels sit side by side and share the rows."""
    fig = F["fig"]
    pis = var["panels"]
    pans = [fig["panels"][i] for i in pis]
    cv = Canvas(var["preset"], uid=var["uid"])
    p, m, W = cv.p, cv.m, cv.W
    ls, vs, ns = cv.size("label"), cv.size("value"), cv.size("note")
    one = len(pis) == 1
    labels = {s["name"]: var["short"].get(s["name"], s["name"]) for s in series}
    notes = {}
    for it in shown_items(F, var, ("annotation",)):
        if it["panel"] in pis:
            notes.setdefault((it["series"], it["x"]), []).append(it)
    refs = {pi: [r for r in (fig.get("refs") or []) if panel_index(fig, r.get("panel", 0), "") == pi
                 and ("x" not in r or (xk(fig, r["x"]) in var["xs"] and r["series"] in labels))] for pi in pis}
    cols = []
    for pi, pan in zip(pis, pans):
        drawn = [c for x in var["xs"] for s in series for c in [F["cells"].get((pi, s["name"], x))] if c]
        if not drawn:
            raise SK.LayoutError(f"{fig['id']}{var['suffix']}: nothing to draw in panel {panel_key(pan)}")
        dots = pan.get("reps") == "dots"
        vals = [c["value"] for c in drawn] + [v for c in drawn if dots for _, v in c["dots"]]
        ticks = axis_ticks(pan, vals, var["preset"], [r["value"] for r in refs[pi]])
        right = max(text_w(value_text(c, pan, one), vs) for c in drawn) + p["dot_r"] + 8
        right = max(right, text_w(SK.fmt_tick(ticks[-1]), cv.size("tick")) / 2 + 2)
        cols.append({"pi": pi, "pan": pan, "ticks": ticks, "right": right, "dots": dots})
    longest = max(labels.values(), key=lambda t: text_w(t, ls))
    G = SK.gutter(list(labels.values()), ls, pad=0)
    x0 = m + G + 8
    gap = 0 if one else 18
    plot_w = (W - m - x0 - sum(c["right"] for c in cols) - gap * (len(cols) - 1)) / len(cols)
    need = p["min_plot"] if one else p["min_panel_plot"]
    if plot_w < need:
        raise SK.LayoutError(f"{fig['id']}{var['suffix']} ({var['preset']}): the series label {longest!r} and the "
                             f"printed values leave {plot_w:.0f} px per plot, the minimum is {need}; shorten it via "
                             f"short_labels in the spec, or show fewer panels in `feed`")
    xx = x0
    for c in cols:
        c["sc"] = SK.Linear(c["ticks"][0], c["ticks"][-1], xx, xx + plot_w)
        c["x0"] = xx
        xx += plot_w + c["right"] + gap
    for c in cols:                                     # where the printed values go: VALUE COLUMN (docstring)
        texts = {(s["name"], x): value_text(cl, c["pan"], one) for x in var["xs"] for s in series
                 for cl in [F["cells"].get((c["pi"], s["name"], x))] if cl}
        c["column"] = c["dots"] or _ref_crosses_bar_end(F, c, refs[c["pi"]], texts, vs)
        c["col_end"] = c["x0"] + plot_w + 6 + max(text_w(t, vs) for t in texts.values())
    bh, rg, gg = p["bar_h"], p["row_gap"], p["group_gap"]
    head_h, note_h = ls + 6, ns + 6
    n_notes = sum(len(v) for (sn, x), v in notes.items())
    rows_h = (len(var["xs"]) * head_h + len(var["xs"]) * len(series) * (bh + rg) + n_notes * note_h
              + (len(var["xs"]) - 1) * gg - rg)
    has_line = any(not ("x" in r) for c in cols for r in refs[c["pi"]])
    ts, asz = cv.size("tick"), cv.size("axis")
    block_h = rows_h + rg + ts * 1.3 + 4 + (asz * 1.3 + 4) + (ns + 6 if has_line else 0)
    y = head_and_centre(cv, var, block_h)
    if has_line:
        y += ns + 6
    top, bot = y, y + rows_h + rg
    y_end = max(cv.x_axis(c["sc"], c["ticks"], top - 2, bot, label=axis_title(c["pan"], one or True)) for c in cols)
    printed = []
    for c in cols:
        for r in refs[c["pi"]]:
            if "x" not in r:
                cv.ref_line(c["sc"](r["value"]), top - 2, bot, r["_label"], tip=r["_label"])
                printed.append({"text": r["_label"], "kind": "reference", "value": r["value"], "provenance": r["_prov"],
                                "source": r.get("source", "as written in the spec"), "panel": c["pi"], "ref": r})
    yy = top
    for x in var["xs"]:
        xt = x_label(fig, var, x)
        cv.text(m, yy + ls, xt, "label", bold=True, cls="t", what="x label")
        yy += head_h
        for s in series:
            cy = yy + bh / 2
            cv.text(x0 - 8, cy + ls * 0.35, labels[s["name"]], "label", "end", what="series label")
            for col in cols:
                pi, pan, sc = col["pi"], col["pan"], col["sc"]
                cl = F["cells"].get((pi, s["name"], x))
                if cl is None:
                    cv.text(col["x0"] + 6, cy + ns * 0.35, "no rows", "note", what="missing value")
                    continue
                inf = cl["provenance"] == "INFERRED"
                cv.bar(sc(0), yy, sc(cl["value"]) - sc(0), bh, SK.color(s.get("color", "accent1")), tip_of(s, xt, cl, pan),
                       data={"series": s["name"], "x": x, "panel": panel_key(pan)}, inferred=inf)
                end = sc(cl["value"])
                if col["dots"] and cl["dots"]:
                    px = [sc(v) for _, v in cl["dots"]]
                    cv.rep_dots(px, cy, bh * 0.5, [f"{s['name']} at {xt}, {t}: {v:g} {pan.get('unit', '')}".rstrip()
                                                   for t, v in cl["dots"]],
                                data={"series": s["name"], "x": x, "panel": panel_key(pan)}, hollow=inf)
                    end = max([end] + [v + p["dot_r"] for v in px])
                for r in refs[pi]:
                    if "x" in r and r["series"] == s["name"] and xk(fig, r["x"]) == x:
                        # in a column panel the label (in the row gap) goes left of its tick when the previous row's
                        # value in the column is in its way
                        cv.ref_tick(sc(r["value"]), cy, bh / 2 + 3, r["_label"], tip=r["_label"],
                                    left_if_overlap=col["column"])
                        printed.append({"text": r["_label"], "kind": "reference", "value": r["value"],
                                        "provenance": r["_prov"], "source": r.get("source", "as written in the spec"),
                                        "panel": pi, "series": s["name"], "x": x, "ref": r})
                vt = value_text(cl, pan, one)
                if col["column"]:
                    cv.text(col["col_end"], cy + vs * 0.35, vt, "value", "end", what="printed value")
                else:
                    cv.text(cv.clear_x(end + 6, text_w(vt, vs), cy - vs * 0.45, cy + vs * 0.6), cy + vs * 0.35, vt,
                            "value", what="printed value")
                printed.append(printed_value(cl, vt))
            yy += bh
            for it in notes.get((s["name"], x), []):
                col = next(c for c in cols if c["pi"] == it["panel"])
                cv.text(col["x0"], yy + ns * 0.95, it["text"], "note", what="annotation", halo=True)
                printed.append(printed_item(it))
                yy += note_h
            yy += rg
        yy += gg
    svg, alt = finish(cv, var, fig, y_end)
    return svg, alt, printed


FORMS["bars"] = FormSpec(form_paired_bars, (1, 1), _bars_check, ITEM_KINDS, ("reps", "domain"), True)  # K3 alias


def _dumbbell_check(fig, w):
    if len(fig["series"]) != 2:
        raise SpecError(f"{w}: dumbbell_pair needs exactly 2 series (from -> to), got {len(fig['series'])}")
    feed = fig.get("feed")
    if feed is not None and "series" in feed and len(feed["series"]) != 2:
        raise SpecError(f"{w} feed: dumbbell_pair needs exactly 2 series")


@form("dumbbell_pair", panels=(1, 1), check=_dumbbell_check, keys=("reps", "domain"))
def form_dumbbell_pair(F, var, series):
    """One row per x: the first series as a hollow marker, the second as a solid one, joined on one shared
    zero-based axis; "from → to unit" printed right of the row, then the optional computed delta. Hollow / solid is
    the state, not the provenance (documented exception to the INFERRED convention): on a derived panel the markers
    keep it and carry data-provenance="INFERRED"; the connector is dashed and the rep dots hollow."""
    fig = F["fig"]
    pi = var["panels"][0]
    pan = fig["panels"][pi]
    cv = Canvas(var["preset"], uid=var["uid"])
    p, m, W = cv.p, cv.m, cv.W
    ls, vs, ns = cv.size("label"), cv.size("value"), cv.size("note")
    sa, sb = series
    short = {s["name"]: var["short"].get(s["name"], s["name"]) for s in series}
    unit = pan.get("unit", "")
    deltas = {it["x"]: it for it in shown_items(F, var, ("delta",))}
    missing = fig.get("missing_text")
    rows = []
    for x in var["xs"]:
        ca, cb = F["cells"].get((pi, sa["name"], x)), F["cells"].get((pi, sb["name"], x))
        if ca and cb:
            main = f"{ca['printed']} → {cb['printed']}" + (f" {unit}" if unit else "")
        elif ca or cb:
            c = ca or cb
            main = value_text(c, pan) + f" ({missing or (short[(sa if ca else sb)['name']] + ' only')})"
        else:
            main = "no rows"
        d = deltas.get(x)
        rows.append((x, ca, cb, main, d))
    dots = pan.get("reps") == "dots"
    vals = [c["value"] for _, ca, cb, _, _ in rows for c in (ca, cb) if c]
    vals += [v for _, ca, cb, _, _ in rows for c in (ca, cb) if c and dots for _, v in c["dots"]]
    if not vals:
        raise SK.LayoutError(f"{fig['id']}{var['suffix']}: nothing to draw")
    ticks = axis_ticks(pan, vals, var["preset"])
    xts = [x_label(fig, var, x) for x in var["xs"]]
    G = SK.gutter(xts, ls, pad=0)
    x0 = m + G + 10
    r_pt = p["dot_r"] * 1.3
    tick_half = text_w(SK.fmt_tick(ticks[-1]), cv.size("tick")) / 2 + 2

    def plot_width(inline):
        if inline:
            r = max(text_w(main, vs) + (12 + text_w(d["text"], ns) if d else 0) for _, _, _, main, d in rows)
        else:                                         # the delta on its own line under the values
            r = max([text_w(main, vs) for _, _, _, main, _ in rows]
                    + [text_w(d["text"], ns) for _, _, _, _, d in rows if d])
        return W - m - max(r + r_pt + 10, tick_half) - x0
    inline = True
    plot_w = plot_width(True)
    if plot_w < p["min_plot"] and deltas:
        inline, plot_w = False, plot_width(False)
    if plot_w < p["min_plot"]:
        raise SK.LayoutError(f"{fig['id']}{var['suffix']} ({var['preset']}): the row labels and the printed values "
                             f"leave {plot_w:.0f} px for the plot, the minimum is {p['min_plot']}; shorten the x "
                             f"labels (x.labels), the units or the delta text")
    sc = SK.Linear(ticks[0], ticks[-1], x0, x0 + plot_w)
    pitch = p["bar_h"] + p["row_gap"] + 6 + (0 if inline else ns * 1.3)
    rows_h = len(rows) * pitch
    ts, asz = cv.size("tick"), cv.size("axis")
    inf = "derived" in pan
    legend = [("hollow", SK.color(sa.get("color", "accent1")), short[sa["name"]]),
              ("solid", SK.color(sb.get("color", "accent1")), short[sb["name"]])]
    block_h = rows_h + ts * 1.3 + 4 + asz * 1.3 + 4
    y = head_and_centre(cv, var, block_h, legend)
    top, bot = y, y + rows_h
    y_end = cv.x_axis(sc, ticks, top - 2, bot, label=axis_title(pan))
    printed = []
    hb = p["bar_h"] + p["row_gap"] + 6
    for i, (x, ca, cb, main, d) in enumerate(rows):
        cy = top + i * pitch + hb / 2
        xt = xts[i]
        cv.text(x0 - 10, cy + ls * 0.35, xt, "label", "end", what="row label")
        pts = [c for c in (ca, cb) if c]
        if ca and cb:
            cv.el("line", dict(x1=f"{sc(ca['value']):.1f}", y1=f"{cy:.1f}", x2=f"{sc(cb['value']):.1f}", y2=f"{cy:.1f}",
                               stroke=SK.color(sb.get("color", "accent1")), stroke_width=p["stroke"] + 1,
                               stroke_dasharray="5 4" if inf else None, data_kind="connector"),
                  f"{sa['name']} → {sb['name']} at {xt}: {ca['printed']} → {cb['printed']} {unit}".rstrip())
        end = 0.0
        for s, c, kind, hollow in ((sa, ca, "point-from", True), (sb, cb, "point-to", False)):
            if not c:
                continue
            col = SK.color(s.get("color", "accent1"))
            if dots and c["dots"]:
                px = [sc(v) for _, v in c["dots"]]
                cv.rep_dots(px, cy, p["bar_h"] * 0.7, [f"{s['name']} at {xt}, {t}: {v:g} {unit}".rstrip()
                                                       for t, v in c["dots"]],
                            data={"series": s["name"], "x": x}, hollow=inf, color=col)   # hollow = INFERRED
                end = max([end] + [v + p["dot_r"] for v in px])
            cv.dot(sc(c["value"]), cy, col, tip_of(s, xt, c, pan), kind=kind, hollow=hollow,   # state, not provenance
                   data={"series": s["name"], "x": x, **({"provenance": "INFERRED"} if inf else {})})
            end = max(end, sc(c["value"]) + r_pt)
            printed.append(printed_value(c, main))
        if not pts:
            end = x0
        tx = end + 8
        w = cv.text(tx, cy + vs * 0.35, main, "value", what="printed value")
        if d:
            if inline:
                cv.text(tx + w + 12, cy + ns * 0.35, d["text"], "note", what="delta label")
            else:
                cv.text(tx, cy + vs * 0.35 + ns * 1.3, d["text"], "note", what="delta label")
            printed.append(printed_item(d))
    svg, alt = finish(cv, var, fig, y_end)
    return svg, alt, printed


def _strip_check(fig, w):
    if fig["panels"][0].get("reps", "dots") != "dots":
        raise SpecError(f"{w} panels[0]: dot_strip always draws the dots (one per row); drop reps or use paired_bars")
    if fig["panels"][0]["stat"] == "n":
        raise SpecError(f"{w} panels[0]: stat 'n' counts rows; dot_strip would draw the metric's values on the count "
                        f"axis (use paired_bars without reps)")


@form("dot_strip", panels=(1, 1), check=_strip_check, items=("reference line",), keys=("reps", "domain", "interval"))
def form_dot_strip(F, var, series):
    """Rows = x (and series, when there is more than one): one dot per rep, a mean tick with the printed mean,
    labelled reference lines; zero-based axis (or the panel's domain)."""
    fig = F["fig"]
    pi = var["panels"][0]
    pan = fig["panels"][pi]
    cv = Canvas(var["preset"], uid=var["uid"])
    p, m, W = cv.p, cv.m, cv.W
    ls, vs, ns = cv.size("label"), cv.size("value"), cv.size("note")
    one = len(series) == 1
    labels = {s["name"]: var["short"].get(s["name"], s["name"]) for s in series}
    refs = [r for r in (fig.get("refs") or []) if panel_index(fig, r.get("panel", 0), "") == pi and "x" not in r]
    rows = [(x, s, F["cells"].get((pi, s["name"], x))) for x in var["xs"] for s in series]
    drawn = [c for _, _, c in rows if c]
    if not drawn:
        raise SK.LayoutError(f"{fig['id']}{var['suffix']}: nothing to draw")
    vals = [c["value"] for c in drawn] + [v for c in drawn for _, v in c["dots"]]
    vals += [v for c in drawn if "lo" in c for v in (c["lo"], c["hi"])]   # the interval whiskers fit the axis
    ticks = axis_ticks(pan, vals, var["preset"], [r["value"] for r in refs])
    row_labels = [x_label(fig, var, x) for x in var["xs"]] if one else list(labels.values())
    G = SK.gutter(row_labels, ls, pad=0)
    x0 = m + G + 10
    right = max(text_w(value_text(c, pan), vs) for c in drawn) + p["dot_r"] + 10
    right = max(right, text_w(SK.fmt_tick(ticks[-1]), cv.size("tick")) / 2 + 2)
    plot_w = W - m - right - x0
    if plot_w < p["min_plot"]:
        raise SK.LayoutError(f"{fig['id']}{var['suffix']} ({var['preset']}): labels and printed values leave "
                             f"{plot_w:.0f} px for the plot, the minimum is {p['min_plot']}; use short_labels")
    sc = SK.Linear(ticks[0], ticks[-1], x0, x0 + plot_w)
    col_end = x0 + plot_w + 6 + max(text_w(value_text(c, pan), vs) for c in drawn)   # right of every dot and line
    pitch = p["bar_h"] + p["row_gap"]
    head_h = 0 if one else ls + 6
    rows_h = len(var["xs"]) * (head_h + len(series) * pitch) + (0 if one else (len(var["xs"]) - 1) * p["group_gap"])
    ts, asz = cv.size("tick"), cv.size("axis")
    block_h = rows_h + ts * 1.3 + 4 + asz * 1.3 + 4 + (ns + 6 if refs else 0)
    y = head_and_centre(cv, var, block_h)
    if refs:
        y += ns + 6
    top, bot = y, y + rows_h
    y_end = cv.x_axis(sc, ticks, top - 2, bot, label=axis_title(pan))
    printed = []
    for r in refs:
        cv.ref_line(sc(r["value"]), top - 2, bot, r["_label"], tip=r["_label"])
        printed.append({"text": r["_label"], "kind": "reference", "value": r["value"], "provenance": r["_prov"],
                        "source": r.get("source", "as written in the spec"), "panel": pi, "ref": r})
    yy = top
    for x in var["xs"]:
        xt = x_label(fig, var, x)
        if not one:
            cv.text(m, yy + ls, xt, "label", bold=True, cls="t", what="x label")
            yy += head_h
        for s in series:
            c = F["cells"].get((pi, s["name"], x))
            cy = yy + pitch / 2
            cv.text(x0 - 10, cy + ls * 0.35, xt if one else labels[s["name"]], "label", "end", what="row label")
            if c is None:
                cv.text(x0 + 6, cy + ns * 0.35, "no rows", "note", what="missing value")
                yy += pitch
                continue
            inf = c["provenance"] == "INFERRED"
            col = SK.color(s.get("color", "accent1"))
            if "lo" in c:                              # the stored interval: a whisker with end caps, under the dots
                iv, lo, hi, cap = pan["interval"], sc(c["lo"]), sc(c["hi"]), p["bar_h"] * 0.3
                cv.el("path", dict(d=f"M{lo:.1f},{cy - cap:.1f}V{cy + cap:.1f}M{lo:.1f},{cy:.1f}H{hi:.1f}"
                                     f"M{hi:.1f},{cy - cap:.1f}V{cy + cap:.1f}", fill="none", stroke=col,
                                   stroke_width=p["stroke"] + 0.5, data_kind="interval", data_series=s["name"],
                                   data_x=x, data_provenance=c["provenance"]),
                      f"{s['name']} at {xt}: interval {iv['lo']}–{iv['hi']} {c['lo']:g}–{c['hi']:g} "
                      f"{pan.get('unit', '')}".rstrip())
            px = [sc(v) for _, v in c["dots"]]
            if px:
                cv.rep_dots(px, cy, p["bar_h"] * 0.5, [f"{s['name']} at {xt}, {t}: {v:g} {pan.get('unit', '')}".rstrip()
                                                      for t, v in c["dots"]],
                            data={"series": s["name"], "x": x}, hollow=inf, color=col)
            mx = sc(c["value"])
            cv.mean_tick(mx, cy, p["bar_h"] / 2, tip_of(s, xt, c, pan), data={"series": s["name"], "x": x},
                         inferred=inf)                 # solid: the hollow dots alone carry INFERRED
            vt = value_text(c, pan)
            cv.text(col_end, cy + vs * 0.35, vt, "value", "end", what="printed value")   # VALUE COLUMN
            printed.append(printed_value(c, vt))
            yy += pitch
        if not one:
            yy += p["group_gap"]
    svg, alt = finish(cv, var, fig, y_end)
    return svg, alt, printed


def _split_check(fig, w):
    units = {p.get("unit", "") for p in fig["panels"]}
    if len(units) != 1:
        raise SpecError(f"{w}: stacked_split segments must share one unit, got {sorted(units)}")
    feed = fig.get("feed")
    if feed is not None and "panels" in feed and sorted(feed["panels"]) != list(range(len(fig["panels"]))):
        raise SpecError(f"{w} feed: stacked_split shows every segment (drop feed.panels)")
    if any("domain" in p for p in fig["panels"][1:]):
        raise SpecError(f"{w}: stacked_split takes the axis domain from panels[0] only (the segments share one axis)")
    _zero_based(fig, w, [0])


@form("stacked_split", panels=(2, 4), check=_split_check, items=("written annotation", "derived annotation"),
      keys=("color", "domain"), positive=True)
def form_stacked_split(F, var, series):
    """Rows = x groups, one horizontal stacked bar per series; the segments are the panels (e.g. prompt time,
    generation time) in their own colours with a legend; the total printed at the bar end; zero-based axis. An
    annotation (written, or derived from one segment's cells, e.g. the difference of two series' prompt times)
    goes on its own line under its series' bar, as in paired_bars."""
    fig = F["fig"]
    pis = var["panels"]
    pans = [fig["panels"][i] for i in pis]
    cv = Canvas(var["preset"], uid=var["uid"])
    p, m, W = cv.p, cv.m, cv.W
    ls, vs, ns = cv.size("label"), cv.size("value"), cv.size("note")
    labels = {s["name"]: var["short"].get(s["name"], s["name"]) for s in series}
    totals = {(it["series"], it["x"]): it for it in shown_items(F, var, ("total",))}
    notes = {}
    for it in shown_items(F, var, ("annotation",)):
        notes.setdefault((it["series"], it["x"]), []).append(it)
    if not totals:
        raise SK.LayoutError(f"{fig['id']}{var['suffix']}: nothing to draw (no series has every segment)")
    ticks = axis_ticks(pans[0], [it["value"] for it in totals.values()], var["preset"])
    G = SK.gutter(list(labels.values()), ls, pad=0)
    x0 = m + G + 8
    right = max(text_w(it["text"], vs) for it in totals.values()) + 10
    right = max(right, text_w(SK.fmt_tick(ticks[-1]), cv.size("tick")) / 2 + 2)
    plot_w = W - m - right - x0
    if plot_w < p["min_plot"]:
        raise SK.LayoutError(f"{fig['id']}{var['suffix']} ({var['preset']}): labels and totals leave {plot_w:.0f} px "
                             f"for the bars, the minimum is {p['min_plot']}; use short_labels")
    sc = SK.Linear(ticks[0], ticks[-1], x0, x0 + plot_w)
    unit = pans[0].get("unit", "")
    legend = [("swatch-inferred" if "derived" in pan else "swatch", SK.color(pan.get("color", "grey")),
               pan.get("label", panel_key(pan))
               + (" · INFERRED" if "derived" in pan else "")) for pan in pans]
    bh, rg, gg = p["bar_h"], p["row_gap"], p["group_gap"]
    head_h, note_h = ls + 6, ns + 6
    n_notes = sum(len(v) for v in notes.values())
    rows_h = (len(var["xs"]) * head_h + len(var["xs"]) * len(series) * (bh + rg) + n_notes * note_h
              + (len(var["xs"]) - 1) * gg - rg)
    ts, asz = cv.size("tick"), cv.size("axis")
    block_h = rows_h + rg + ts * 1.3 + 4 + asz * 1.3 + 4
    y = head_and_centre(cv, var, block_h, legend)
    top, bot = y, y + rows_h + rg
    y_end = cv.x_axis(sc, ticks, top - 2, bot, label=pans[0].get("axis", "time") + (f" ({unit})" if unit else ""))
    printed = []
    yy = top
    for x in var["xs"]:
        xt = x_label(fig, var, x)
        cv.text(m, yy + ls, xt, "label", bold=True, cls="t", what="x label")
        yy += head_h
        for s in series:
            cy = yy + bh / 2
            cv.text(x0 - 8, cy + ls * 0.35, labels[s["name"]], "label", "end", what="series label")
            it = totals.get((s["name"], x))
            if it is None:
                cv.text(x0 + 6, cy + ns * 0.35, "no rows", "note", what="missing value")
            else:
                acc = 0.0
                for pi, pan in zip(pis, pans):
                    c = F["cells"][(pi, s["name"], x)]
                    cv.bar(sc(acc), yy, sc(acc + c["value"]) - sc(acc), bh, SK.color(pan.get("color", "grey")),
                           f"{s['name']} at {xt}, {pan.get('label', panel_key(pan))}: " + tip_of(s, xt, c, pan),
                           kind="segment", data={"series": s["name"], "x": x, "panel": panel_key(pan)},
                           inferred=c["provenance"] == "INFERRED")
                    acc += c["value"]
                cv.text(sc(acc) + 6, cy + vs * 0.35, it["text"], "value", what="printed total")
                printed.append(printed_item(it))
            yy += bh
            for nt in notes.get((s["name"], x), []):
                cv.text(x0, yy + ns * 0.95, nt["text"], "note", what="annotation", halo=True)
                printed.append(printed_item(nt))
                yy += note_h
            yy += rg
        yy += gg
    svg, alt = finish(cv, var, fig, y_end)
    return svg, alt, printed


def _crossing_check(fig, w):
    if fig["panels"][0].get("derived") != "rate_model":
        raise SpecError(f"{w}: crossing needs panel 0 to be a rate_model panel (\"derived\": \"rate_model\")")
    if len(fig["panels"]) == 2 and fig["panels"][1].get("derived") == "rate_model":
        raise SpecError(f"{w}: crossing's second panel is the measured one (drawn as dots)")
    feed = fig.get("feed")
    if feed is not None and 0 not in feed.get("panels", [0]):
        raise SpecError(f"{w} feed: crossing needs its rate_model panel 0")
    if "at" in fig["panels"][0]:
        raise SpecError(f"{w} panels[0]: 'at' belongs to the measured panel 1 (the n its dots are drawn at)")
    if len(fig["panels"]) == 2 and "at" in fig["panels"][1] and not _num(fig["panels"][1]["at"]):
        raise SpecError(f"{w} panels[1]: 'at' must be a number (the n of the measured dots)")
    for j, pan in enumerate(fig["panels"]):
        for k in CROSSING_TEXT_KEYS:
            if k in pan and j != 0:
                raise SpecError(f"{w} panels[{j}]: '{k}' belongs to the rate_model panel 0 (it names the axes and "
                                f"lines of the whole figure)")
            if k in pan and (not isinstance(pan[k], str) or not pan[k].strip()):
                raise SpecError(f"{w} panels[{j}]: '{k}' must be a non-empty string")


@form("crossing", panels=(1, 2), check=_crossing_check, items=("crossing annotation",),
      keys=("at",) + CROSSING_TEXT_KEYS)
def form_crossing(F, var, series):
    """One small plot per x, stacked: y = request time, x = generated tokens n; one dashed (INFERRED) estimate line
    per series, the measured panel's means as solid dots at n = "at"; the crossing annotation as a dotted
    vertical line with its computed text. Each small plot has its own y range, stated in its label. The texts come
    from panel 0: y_title (once, above the first plot; default "<label> (<unit>)"; " · INFERRED", printed
    "· derived", appended when the variant draws no measured panel, so only estimate lines share the axis), n_title
    (the shared x axis; default "generated tokens n", no formula), line_label (legend "<series> (<line_label>,
    INFERRED)", printed "derived"; default "estimate", never "model", which a reader takes for the LLM)."""
    fig = F["fig"]
    pm = fig["panels"][0]
    meas_pi = 1 if (1 in var["panels"] and len(fig["panels"]) == 2) else None
    pmeas = fig["panels"][meas_pi] if meas_pi is not None else None
    cv = Canvas(var["preset"], uid=var["uid"])
    p, m, W = cv.p, cv.m, cv.W
    ls, vs, ns, ts = cv.size("label"), cv.size("value"), cv.size("note"), cv.size("tick")
    n0, n1 = pm["n"]
    at = pmeas.get("at", n1) if pmeas else n1
    unit = pm.get("unit", "")
    short = {s["name"]: var["short"].get(s["name"], s["name"]) for s in series}
    cross = {it["x"]: it for it in shown_items(F, var, ("annotation",)) if it.get("fn") == "crossing"}
    subs = []
    for x in var["xs"]:
        cl = {s["name"]: F["cells"].get((0, s["name"], x)) for s in series}
        if not any(cl.values()):
            raise SK.LayoutError(f"{fig['id']}{var['suffix']}: no model rows at x {x}")
        meas = {s["name"]: F["cells"].get((meas_pi, s["name"], x)) for s in series} if pmeas else {}
        ys = [c["model"]["a"] + (n - 1) / c["model"]["b"] for c in cl.values() if c for n in (n0, n1)]
        ys += [c["value"] for c in meas.values() if c]
        subs.append({"x": x, "cells": cl, "meas": meas, "ticks": SK.linear_ticks(0.0, max(ys), 3)})
    ytw = max(text_w(SK.fmt_tick(t), ts) for sub in subs for t in sub["ticks"])
    x0 = m + ytw + 10
    right = 10 + p["dot_r"] * 1.3
    if pmeas:
        right += max([text_w(value_text(c, pmeas), vs) for sub in subs for c in sub["meas"].values() if c] + [0]) + 8
    nt = SK.linear_ticks(0, n1, 4 if var["preset"].startswith("feed") else 5)
    right = max(right, text_w(SK.fmt_tick(nt[-1]), ts) / 2 + 2)
    plot_w = W - m - right - x0
    if plot_w < p["min_plot"]:
        raise SK.LayoutError(f"{fig['id']}{var['suffix']} ({var['preset']}): tick labels and printed values leave "
                             f"{plot_w:.0f} px for the plot, the minimum is {p['min_plot']}")
    sx = SK.Linear(nt[0], nt[-1], x0, x0 + plot_w)
    sub_h = p["bar_h"] * 4.5
    lab_h = ls + 10
    pitch = lab_h + sub_h + p["group_gap"] + 6
    line_label = pm.get("line_label", "estimate")
    legend = [("dash", SK.color(s.get("color", "accent1")), f"{short[s['name']]} ({line_label}, INFERRED)")
              for s in series]
    if pmeas:
        legend.append(("solid", "var(--ink)", f"{pmeas.get('label', panel_key(pmeas))} at n = {at:g}"))
    asz = cv.size("axis")
    ylab = pm.get("y_title") or (pm.get("label", "request time") + (f" ({unit})" if unit else ""))
    if not pmeas and "INFERRED" not in tags_in(ylab):  # only estimate lines on the axis: it is a derived axis
        ylab += " · INFERRED"                          # (with measured dots it is shared, the legend tags the lines)
    yt_h = asz * 1.3 + 4                               # the y-axis title, once above the first small plot
    block_h = yt_h + len(subs) * pitch - p["group_gap"] - 6 + ts * 1.3 + 4 + asz * 1.3 + 4
    y = head_and_centre(cv, var, block_h, legend)
    cv.text(m, y + asz, ylab, "axis", what="axis title")
    y += yt_h
    printed = []
    y_end = y
    xname = fig["x"].get("name", "")
    for i, sub in enumerate(subs):
        x = sub["x"]
        xt = x_label(fig, var, x)
        ty = sub["ticks"]
        top = y + i * pitch + lab_h
        bot = top + sub_h
        sy = SK.Linear(ty[0], ty[-1], bot, top)
        cv.text(m, top - 10, f"{xt}{' ' + xname if xname else ''} · y 0–{SK.fmt_tick(ty[-1])} {unit}".rstrip(),
                "label", bold=True, cls="t", what="small-plot label")
        cv.y_axis(sy, ty, x0, x0 + plot_w)
        last = i == len(subs) - 1
        if last:
            y_end = cv.x_axis(sx, nt, top, bot, label=pm.get("n_title", "generated tokens n"))
        else:
            for t in nt:
                cv.el("line", dict(x1=f"{sx(t):.1f}", y1=f"{top:.1f}", x2=f"{sx(t):.1f}", y2=f"{bot:.1f}",
                                   stroke="var(--grid)", stroke_width=1))
        for s in series:
            c = sub["cells"][s["name"]]
            if not c:
                continue
            a, b = c["model"]["a"], c["model"]["b"]
            cv.polyline([(sx(n0), sy(a + (n0 - 1) / b)), (sx(n1), sy(a + (n1 - 1) / b))],
                        SK.color(s.get("color", "accent1")),
                        f"{s['name']} at {xt}: T(n) = {a:.4g} + (n − 1) / {b:.4g} {unit} (INFERRED; {c['stat_text']})",
                        dashed=True, data={"series": s["name"], "x": x})
        ci = cross.get(x)
        if ci is not None:
            if n0 <= ci["value"] <= n1:
                cx = sx(ci["value"])
                cv.vline(cx, top, bot, f"{ci['text']} — {ci['formula']}", kind="crossing")
                w = text_w(ci["text"], ns)
                lx, anc = (cx + 6, "start") if cx + 6 + w <= x0 + plot_w else (cx - 6, "end")
                cv.text(lx, top + ns, ci["text"], "note", anc, what="crossing label")
            else:
                cv.text(x0 + 6, top + ns, f"{ci['text']} (outside n {n0}–{n1})", "note", what="crossing label")
            printed.append(printed_item(ci))
        if pmeas:
            ms = sorted(((s, sub["meas"][s["name"]]) for s in series if sub["meas"].get(s["name"])),
                        key=lambda t: -t[1]["value"])
            last_y = None
            for s, c in ms:
                py = sy(c["value"])
                cv.dot(sx(at), py, SK.color(s.get("color", "accent1")), tip_of(s, xt, c, pmeas), kind="point",
                       data={"series": s["name"], "x": x})
                vt = value_text(c, pmeas)
                ty_ = py + vs * 0.35
                if last_y is not None and ty_ - last_y < vs * 1.1:      # keep two close values readable
                    ty_ = last_y + vs * 1.1
                cv.text(sx(at) + p["dot_r"] * 1.3 + 6, ty_, vt, "value", what="measured value")
                last_y = ty_
                printed.append(printed_value(c, vt))
    svg, alt = finish(cv, var, fig, y_end)
    return svg, alt, printed


def _lines_check(fig, w):
    if fig.get("x_scale") not in ("log", "linear"):
        raise SpecError(f"{w}: lines needs \"x_scale\": \"log\" or \"linear\" (no default: say which axis the reader "
                        f"gets; a rate against context depth is read on a log x, iron rule 16), got "
                        f"{fig.get('x_scale')!r}")
    if "group" in fig["x"]:
        raise SpecError(f"{w}: lines draws a numeric x (x.from_label or x.field), not a categorical x.group")
    names = [s["name"] for s in fig["series"]]
    for j, pan in enumerate(fig["panels"]):
        pw = f"{w} panels[{j}]"
        if pan.get("values", "ends") not in ("ends", "all", "none"):
            raise SpecError(f"{pw}: values must be 'ends' (first and last point per series), 'all' or 'none'")
        if pan.get("y_scale", "linear") not in ("log", "linear"):
            raise SpecError(f"{pw}: y_scale must be 'log' or 'linear'")
        if pan.get("y_scale") == "log" and "domain" in pan and pan["domain"][0] <= 0:
            raise SpecError(f"{pw}: a log y axis needs a domain above 0, got {pan['domain']}")
        if "fit" not in pan:
            continue
        ft, fw = pan["fit"], f"{pw} fit"
        if not isinstance(ft, dict):
            raise SpecError(f"{fw}: must be an object {{\"fn\": \"power_law\", …}}")
        _known_keys(ft, "fit", fw)
        if ft.get("fn") != "power_law":
            raise SpecError(f"{fw}: fn must be 'power_law' (the one fit implemented), got {ft.get('fn')!r}")
        ser = ft.get("series", names)
        if not isinstance(ser, list) or not ser or not all(s in names for s in ser) or len(set(ser)) != len(ser):
            raise SpecError(f"{fw}: series must be a non-empty list of distinct series of the figure, got {ser!r}; "
                            f"series: {names}")
        if "project_to" in ft and (not _num(ft["project_to"]) or ft["project_to"] <= 0):
            raise SpecError(f"{fw}: project_to must be a number > 0 (an x beyond the fit range)")
        for k in ("exponent_fmt", "r2_fmt", "fmt"):
            _typed(ft, k, str, fw, "a string")
            if k in ft:
                _fmt_ok(ft[k], f"{fw} {k}")
        if "fmt" in ft and "project_to" not in ft:
            raise SpecError(f"{fw}: 'fmt' formats the projected value; it needs project_to")
        if "text" in ft:
            t = ft["text"]
            if not isinstance(t, str) or "{exponent}" not in t or "{r2}" not in t:
                raise SpecError(f"{fw}: text must contain {{exponent}} and {{r2}} (the checked numbers go there; "
                                f"{{series}}, {{n}} and {{range}} are optional), got {t!r}")
        exp = ft.get("expect", {})
        if not isinstance(exp, dict):
            raise SpecError(f"{fw}: expect must be {{series: {{exponent|r2|projected: printed text}}}}")
        for sn, by in exp.items():
            if sn not in ser:
                raise SpecError(f"{fw} expect: {sn!r} is not a fitted series ({ser})")
            if not isinstance(by, dict) or not set(by) <= set(FIT_ROLES) or not all(isinstance(v, str) for v in by.values()):
                raise SpecError(f"{fw} expect[{sn}]: must map exponent / r2 / projected to the printed text, got {by!r}")
            if "projected" in by and "project_to" not in ft:
                raise SpecError(f"{fw} expect[{sn}]: 'projected' needs project_to")


def _place(cv, cands, obstacles, lo, hi):
    """The first candidate text box (x0, x1, y0, y1, …) that stays inside the band lo..hi and touches no text drawn
    so far and no obstacle box; None when every candidate collides."""
    for c in cands:
        x0_, x1_, y0_, y1_ = c[:4]
        if y0_ < lo or y1_ > hi or cv.overlaps_text(x0_, x1_, y0_, y1_):
            continue
        if any(min(x1_, b[1]) - max(x0_, b[0]) > 0.5 and min(y1_, b[3]) - max(y0_, b[2]) > 0.5 for b in obstacles):
            continue
        return c
    return None


@form("lines", panels=(1, 2), check=_lines_check, items=LINES_ITEMS, keys=("reps", "domain") + LINES_PANEL_KEYS)
def form_lines(F, var, series):
    """Numeric x on a log or linear axis (x_scale), 1–2 panels stacked with a shared x scale, one line per series
    with a solid marker at every measured x (hollow and dashed on a derived panel), optional rep dots. Direct labels
    in a right gutter at each line's end ("<series> <value at the end>"), moved apart when they collide (a muted
    leader joins a moved label to its line end). Printed values per panel ("values": ends | all | none) sit above or
    below their marker. Optional power-law fit per panel (thin dashed line over the fit range, a caption row
    "<series>: exponent … · R² … (derived)" under the panel) and its projection (dashed, ending in a hollow marker
    whose value is the end label). A line_crossing annotation is a dotted vertical line with a ring where the two
    lines cross and its label at the top of the plot. refs: horizontal value lines and vertical x markers."""
    fig = F["fig"]
    pis = var["panels"]
    cv = Canvas(var["preset"], uid=var["uid"])
    p, m, W = cv.p, cv.m, cv.W
    ls, vs, ns, ts, asz = (cv.size(r) for r in ("label", "value", "note", "tick", "axis"))
    logx = fig["x_scale"] == "log"
    fx, ix = _tr(fig["x_scale"])
    names = [s["name"] for s in series]
    labels = {sn: var["short"].get(sn, sn) for sn in names}
    colour = {s["name"]: SK.color(s.get("color", "accent1")) for s in series}
    sobj = {s["name"]: s for s in series}
    vx = sorted(var["xs"])
    fits, cross, marks, hrefs = {}, {}, {}, {}
    for it in F["items"]:
        if it["panel"] not in pis:
            continue
        if it["kind"] == "fit" and it["series"] in names and set(it["model"]["xs"]) <= set(vx):
            fits.setdefault((it["panel"], it["series"]), {})[it["role"]] = it      # a feed may hide a fit
        elif it.get("fn") == "line_crossing" and set(it["of"]) <= set(names) and set(it["bracket"]) <= set(vx):
            cross.setdefault(it["panel"], []).append(it)
    for r in fig.get("refs") or []:
        pi = panel_index(fig, r.get("panel", 0), "")
        if pi in pis:
            (marks if "x" in r else hrefs).setdefault(pi, []).append(r)
    # ---- footer: the INFERRED key for fits and crossings; the fit range whenever a projection is drawn
    foot = var["footer"]
    if (fits or cross) and "INFERRED" not in foot and INFERRED_NOTE not in foot:
        foot = (foot + " · " if foot else "") + INFERRED_NOTE
    for f in fits.values():
        if "projected" in f:
            md = f["exponent"]["model"]
            rng = f"{x_label(fig, var, md['lo'])}–{x_label(fig, var, md['hi'])}"
            if rng not in foot and rng.replace("–", "-") not in foot:
                foot += (" · " if foot else "") + (f"power-law fit over {rng}, projected to "
                                                   f"{x_label(fig, var, f['projected']['x'])}")
    var["footer"] = foot
    # ---- x scale (shared by the panels)
    proj = [f["projected"]["x"] for f in fits.values() if "projected" in f]
    mxs = [r["x"] for rs in marks.values() for r in rs]
    xlo, xhi = min(vx + mxs), max(vx + proj + mxs)
    if logx:
        l0, l1 = fx(xlo), fx(xhi)
        pad = 0.05 * ((l1 - l0) or 1.0)
        xdom = (ix(l0 - pad), ix(l1 + pad))
        xticks = sorted(set(vx + proj))
    else:
        xticks = SK.linear_ticks(xlo, xhi, 4 if var["preset"].startswith("feed") else 5)
        xdom = (xticks[0], xticks[-1])
    # ---- per panel: cells, y ticks, end labels
    P = []
    for pi in pis:
        pan = fig["panels"][pi]
        cells = {(sn, x): F["cells"][(pi, sn, x)] for sn in names for x in vx if (pi, sn, x) in F["cells"]}
        if not cells:
            raise SK.LayoutError(f"{fig['id']}{var['suffix']}: nothing to draw in panel {panel_key(pan)}")
        dots = pan.get("reps") == "dots"
        vals = [c["value"] for c in cells.values()] + [v for c in cells.values() if dots for _, v in c["dots"]]
        for (q, sn), f in fits.items():
            if q == pi:
                md = f["exponent"]["model"]
                vals += [md["a"] * md["lo"] ** md["b"], md["a"] * md["hi"] ** md["b"]]
                vals += [f["projected"]["value"]] if "projected" in f else []
        rv = [r["value"] for r in hrefs.get(pi, [])]
        logy = pan.get("y_scale") == "log"
        if logy:
            lo_, hi_ = pan.get("domain") or (min(vals + rv), max(vals + rv))
            out = [v for v in vals + rv if v < lo_ - 1e-9 or v > hi_ + 1e-9]
            if out:
                raise SK.LayoutError(f"panel {panel_key(pan)}: value {out[0]:g} lies outside the fixed domain "
                                     f"[{lo_:g}, {hi_:g}]")
            yt = SK.log_ticks(lo_, hi_)
        else:
            yt = axis_ticks(pan, vals, var["preset"], rv)
        ends = []
        for sn in names:
            own = sorted(x for (s_, x) in cells if s_ == sn)
            if not own:
                continue
            pr = fits.get((pi, sn), {}).get("projected")
            last = cells[(sn, own[-1])]
            if pr:
                ex, ey, vt = pr["x"], pr["value"], pr["text"]
            else:
                ex, ey, vt = own[-1], last["value"], last["printed"] if pan.get("values", "ends") != "none" else ""
            ends.append({"sn": sn, "x": ex, "y": ey, "text": labels[sn] + (f" {vt}" if vt else ""), "proj": pr,
                         "cell": last, "own": own})
        P.append({"pi": pi, "pan": pan, "cells": cells, "dots": dots, "yt": yt, "logy": logy, "ends": ends})
    ytw = max(text_w(SK.fmt_tick(t), ts) for c in P for t in c["yt"])
    x0 = m + ytw + 8
    sw = 14                                            # the series swatch before an end label
    right = max(text_w(e["text"], ls) for c in P for e in c["ends"]) + sw + 4 + 10
    right = max(right, text_w(x_label(fig, var, xticks[-1]), ts) / 2 + 2)
    plot_w = W - m - right - x0
    if plot_w < p["min_plot"]:
        longest = max((e["text"] for c in P for e in c["ends"]), key=lambda t: text_w(t, ls))
        raise SK.LayoutError(f"{fig['id']}{var['suffix']} ({var['preset']}): the end label {longest!r} and the tick "
                             f"labels leave {plot_w:.0f} px for the plot, the minimum is {p['min_plot']}; shorten the "
                             f"series name via short_labels, or set the panel's values to 'none'")
    sx = (SK.Log if logx else SK.Linear)(xdom[0], xdom[1], x0, x0 + plot_w)
    # ---- vertical layout: per panel a title row, a marker-label row, the plot, x ticks, fit captions
    title_h = asz * 1.3 + 10                         # clear of the top y tick label
    xtick_h = ts + 6 + ts * 0.3 + 4                   # x tick labels clear of the lowest y tick label
    cap_h = ns * 1.4
    xname = fig["x"].get("name", "")
    if xname and logx and "log" not in xname.lower():
        xname += " · log scale"
    xtitle_h = asz + 4 + asz * 0.3 if xname else 0
    gap = p["group_gap"] + 10
    fixed = sum(title_h + (ns + 8 if marks.get(c["pi"]) else 0) + xtick_h
                + cap_h * sum(1 for (q, _) in fits if q == c["pi"]) for c in P) + gap * (len(P) - 1) + xtitle_h
    y = cv.header(var["title"], var["subtitle"])
    if cv.H is None:
        ph = 240 if len(P) == 1 else 190
    else:
        ph = (cv.H - cv.m - cv.footer_height(var["footer"]) - y - fixed) / len(P)
        if ph < p["min_panel_plot"]:
            raise SK.LayoutError(f"{fig['id']}{var['suffix']} ({var['preset']}): {ph:.0f} px per plot is left, the "
                                 f"minimum is {p['min_panel_plot']}; show fewer panels in `feed` or shorten the title, "
                                 f"subtitle or footer")
    r_pt = p["dot_r"]
    printed = []
    gx = x0 + plot_w + 10                              # the end-label gutter
    for k, c in enumerate(P):
        pi, pan, cells = c["pi"], c["pan"], c["cells"]
        block_top = y
        cv.text(m, y + asz, axis_title(pan) + (" · log scale" if c["logy"] else ""), "axis", what="axis title")
        y += title_h + (ns + 8 if marks.get(pi) else 0)
        top, bot = y, y + ph
        yt = c["yt"]
        sy = (SK.Log if c["logy"] else SK.Linear)(yt[0], yt[-1], bot, top)
        cv.y_axis(sy, yt, x0, x0 + plot_w)
        for t in xticks:
            cv.el("line", dict(x1=f"{sx(t):.1f}", y1=f"{top:.1f}", x2=f"{sx(t):.1f}", y2=f"{bot:.1f}",
                               stroke="var(--grid)", stroke_width=1))
            cv.text(sx(t), bot + ts + 6, x_label(fig, var, t), "tick", "middle", what="tick label")
        for r in hrefs.get(pi, []):                    # the line now, its label once the data marks are known
            cv.ref_hline(sy(r["value"]), x0, x0 + plot_w, r["_label"], tip=r["_label"], place=False)
            printed.append({"text": r["_label"], "kind": "reference", "value": r["value"], "provenance": r["_prov"],
                            "source": r.get("source", "as written in the spec"), "panel": pi, "ref": r})
        for r in marks.get(pi, []):
            cv.ref_line(sx(r["x"]), top, bot, r["_label"], tip=r["_label"])
            printed.append({"text": r["_label"], "kind": "reference", "value": r["x"], "x": r["x"],
                            "provenance": r["_prov"], "source": r.get("source", "as written in the spec"),
                            "panel": pi, "ref": r})
        # boxes no value or label may cover: reference lines and x markers (a haloed text would hide them), markers
        obstacles = [(x0, x0 + plot_w, sy(r["value"]) - 1, sy(r["value"]) + 1) for r in hrefs.get(pi, [])]
        obstacles += [(sx(r["x"]) - 1, sx(r["x"]) + 1, top, bot) for r in marks.get(pi, [])]
        # fit lines and projections (under the measured lines)
        for sn in names:
            f = fits.get((pi, sn))
            if not f:
                continue
            md = f["exponent"]["model"]
            fl = f"{labels[sn]} fit: y = {md['a']:.4g}·x^{md['b']:.4g}, exponent {f['exponent']['printed']}, " \
                 f"R² {f['r2']['printed']}, over {md['range']} (INFERRED)"
            segs = [("fit-line", md["lo"], md["hi"])] + ([("projection-line", md["hi"], f["projected"]["x"])]
                                                        if "projected" in f else [])
            for kind, a_, b_ in segs:
                pts = [ix(fx(a_) + (fx(b_) - fx(a_)) * i / 24) for i in range(25)]
                cv.el("polyline", dict(points=" ".join(f"{sx(v):.1f},{sy(md['a'] * v ** md['b']):.1f}" for v in pts),
                                       fill="none", stroke=colour[sn], stroke_width=max(1.0, p["stroke"] - 0.5),
                                       stroke_dasharray="4 3", data_kind=kind, data_provenance="INFERRED",
                                       data_series=sn, data_panel=panel_key(pan)), fl)
            if "projected" in f:
                pr = f["projected"]
                px_, py_ = sx(pr["x"]), sy(pr["value"])
                cv.dot(px_, py_, colour[sn], f"{sn} projected at {x_label(fig, var, pr['x'])}: {pr['text']} — "
                                             f"{pr['formula']}", kind="projected-point", hollow=True, r=r_pt,
                       data={"series": sn, "panel": panel_key(pan), "provenance": "INFERRED"})
                obstacles.append((px_ - r_pt, px_ + r_pt, py_ - r_pt, py_ + r_pt))
        # measured lines, rep dots, markers
        for sn in names:
            own = [x for x in vx if (sn, x) in cells]
            if not own:
                continue
            inf = cells[(sn, own[0])]["provenance"] == "INFERRED"
            pts = [(sx(x), sy(cells[(sn, x)]["value"])) for x in own]
            cv.polyline(pts, colour[sn], f"{sn}, {pan.get('label', panel_key(pan))}: "
                        + ", ".join(f"{x_label(fig, var, x)} {cells[(sn, x)]['printed']}" for x in own)
                        + f" ({cells[(sn, own[0])]['provenance']})", kind="line", dashed=inf,
                        data={"series": sn, "panel": panel_key(pan)})
            for x in own:
                cl = cells[(sn, x)]
                xt = x_label(fig, var, x)
                if c["dots"]:
                    for t, v in cl["dots"]:
                        a = dict(cx=f"{sx(x):.1f}", cy=f"{sy(v):.1f}", r=f"{r_pt * 0.6:.1f}", data_kind="rep-dot",
                                 data_series=sn, data_x=x, data_panel=panel_key(pan))
                        if inf:
                            a.update(fill="var(--surface)", stroke=colour[sn], stroke_width=1, data_provenance="INFERRED")
                        else:
                            a.update(fill=colour[sn], fill_opacity=0.5)
                        cv.el("circle", a, f"{sn} at {xt}, {t}: {v:g} {pan.get('unit', '')}".rstrip())
                px_, py_ = sx(x), sy(cl["value"])
                cv.dot(px_, py_, colour[sn], tip_of(sobj[sn], xt, cl, pan), kind="point", hollow=inf, r=r_pt,
                       data={"series": sn, "x": x, "panel": panel_key(pan), **({"provenance": "INFERRED"} if inf else {})})
                obstacles.append((px_ - r_pt, px_ + r_pt, py_ - r_pt, py_ + r_pt))
        # crossings: dotted vertical line, a ring at the crossing, the label at the top of the plot
        for it in cross.get(pi, []):
            cx_, cy_ = sx(it["value"]), sy(it["y"])
            cv.vline(cx_, top, bot, f"{it['text']} — {it['formula']}", kind="crossing")
            cv.dot(cx_, cy_, "var(--ink2)", it["text"], kind="crossing-point", hollow=True, r=r_pt * 0.9,
                   data={"panel": panel_key(pan), "provenance": "INFERRED"})
            obstacles.append((cx_ - r_pt, cx_ + r_pt, cy_ - r_pt, cy_ + r_pt))
            w_ = text_w(it["text"], ns)
            ty_ = top + ns + 2
            cands = [(cx_ + 6, cx_ + 6 + w_, ty_ - ns * 0.8, ty_ + ns * 0.25, "start", cx_ + 6, ty_),
                     (cx_ - 6 - w_, cx_ - 6, ty_ - ns * 0.8, ty_ + ns * 0.25, "end", cx_ - 6, ty_)]
            cands = ([cd for cd in cands if x0 + 2 <= cd[0] and cd[1] <= x0 + plot_w - 2]
                     or [cd for cd in cands if m <= cd[0] and cd[1] <= W - m] or cands[:1])
            ok = _place(cv, cands, obstacles, top - 2, bot) or cands[0]
            cv.text(ok[5], ok[6], it["text"], "note", ok[4], what="crossing label", halo=True)
            printed.append(printed_item(it))
        for r in hrefs.get(pi, []):                    # reference labels: above the line at its right end, else
            ry, w_ = sy(r["value"]), text_w(r["_label"], ns)   # left end, else below (right, left)
            cands = [(xa, xa + w_, yb - ns * 0.8, yb + ns * 0.25, xa, yb)
                     for yb in (ry - 5, ry + 5 + ns * 0.8) for xa in (x0 + plot_w - 2 - w_, x0 + 4)]
            ok = _place(cv, cands, obstacles, block_top, bot)
            if ok is None:
                raise SK.LayoutError(f"{fig['id']}{var['suffix']} ({var['preset']}): the reference label "
                                     f"{r['_label']!r} collides with a mark at both ends, above and below its line; "
                                     f"shorten it")
            cv.text(ok[4], ok[5], r["_label"], "note", what="reference label", halo=True)
        # end labels in the gutter, moved apart when they collide (a muted leader joins a moved one)
        h = ls * 1.25
        es = sorted(({**e, "py": sy(e["y"]), "px": sx(e["x"])} for e in c["ends"]), key=lambda e: e["py"])
        for i, e in enumerate(es):
            e["ly"] = e["py"] if i == 0 else max(e["py"], es[i - 1]["ly"] + h)
        for i in range(len(es) - 1, -1, -1):
            lim = bot if i == len(es) - 1 else es[i + 1]["ly"] - h
            es[i]["ly"] = min(es[i]["ly"], lim)
        if es and es[0]["ly"] < top - ls * 0.5:
            raise SK.LayoutError(f"{fig['id']}{var['suffix']} ({var['preset']}): the end labels of panel "
                                 f"{panel_key(pan)} ({', '.join(repr(e['text']) for e in es)}) do not fit beside the "
                                 f"plot; show fewer series in `feed`, or a taller plot")
        for e in es:
            sn = e["sn"]
            if abs(e["ly"] - e["py"]) > 2 or gx - e["px"] > r_pt + 16:
                cv.el("line", dict(x1=f"{e['px'] + r_pt + 2:.1f}", y1=f"{e['py']:.1f}", x2=f"{gx - 3:.1f}",
                                   y2=f"{e['ly']:.1f}", stroke="var(--muted)", stroke_width=1, data_kind="leader"))
            cv.el("line", dict(x1=f"{gx:.1f}", y1=f"{e['ly']:.1f}", x2=f"{gx + sw:.1f}", y2=f"{e['ly']:.1f}",
                               stroke=colour[sn], stroke_width=p["stroke"] + 1.5,
                               stroke_dasharray="4 3" if e["proj"] or "derived" in pan else None,
                               data_kind="end-swatch"))
            cv.text(gx + sw + 4, e["ly"] + ls * 0.35, e["text"], "label", what="end label")
            if e["proj"]:
                printed.append(printed_item(e["proj"]))
            elif e["text"] != labels[sn]:
                printed.append(printed_value(e["cell"], e["text"]))
        # printed values beside their markers: the top series at an x above, the others below (else the other side)
        policy = pan.get("values", "ends")
        for x in vx:
            here = sorted((sy(cells[(sn, x)]["value"]), sn) for sn in names if (sn, x) in cells)
            for rank, (py_, sn) in enumerate(here):
                e = next(e for e in c["ends"] if e["sn"] == sn)
                own = e["own"]
                want = policy == "all" or (policy == "ends" and x in (own[0], own[-1]))
                if not want or (x == own[-1] and not e["proj"]):
                    continue                           # the last value is in the end label
                cl = cells[(sn, x)]
                vt = cl["printed"]
                w_ = text_w(vt, vs)
                tx = min(max(sx(x), x0 + w_ / 2 + 2), x0 + plot_w - w_ / 2 - 2)
                above = (tx - w_ / 2, tx + w_ / 2, py_ - r_pt - 5 - vs * 0.8, py_ - r_pt - 5 + vs * 0.25, py_ - r_pt - 5)
                below = (tx - w_ / 2, tx + w_ / 2, py_ + r_pt + 4, py_ + r_pt + 4 + vs * 1.05,
                         py_ + r_pt + 4 + vs * 0.8)
                px_, by = sx(x), py_ + vs * 0.35
                left = (px_ - r_pt - 4 - w_, px_ - r_pt - 4, by - vs * 0.8, by + vs * 0.25, by, px_ - r_pt - 4 - w_ / 2)
                right = (px_ + r_pt + 4, px_ + r_pt + 4 + w_, by - vs * 0.8, by + vs * 0.25, by, px_ + r_pt + 4 + w_ / 2)
                cands = ([above, below] if rank == 0 else [below, above]) + [
                    cd for cd in (left, right) if x0 + 2 <= cd[0] and cd[1] <= x0 + plot_w - 2]
                ok = _place(cv, cands, obstacles, block_top, bot - 1)
                if ok is None:
                    raise SK.LayoutError(f"{fig['id']}{var['suffix']} ({var['preset']}): the value {vt!r} of {sn!r} at "
                                         f"{x_label(fig, var, x)} ({panel_key(pan)}) collides above, below and beside "
                                         f"its marker; set the panel's values to 'ends' or 'none', or show fewer series")
                cv.text(ok[5] if len(ok) > 5 else tx, ok[4], vt, "value", "middle", what="printed value", halo=True)
                printed.append(printed_value(cl, vt))
        y = bot + xtick_h
        if k == len(P) - 1 and xname:                  # the x-axis title under the last plot's ticks
            half = text_w(xname, asz) / 2
            mid = min(max(x0 + plot_w / 2, m + half), W - m - half)
            cv.text(mid, y + asz - 4, xname, "axis", "middle", what="axis title")
            y += xtitle_h
        # fit captions: a dashed swatch in the series colour, then "<series>: exponent … · R² … (derived)"
        for sn in names:
            f = fits.get((pi, sn))
            if not f:
                continue
            md = f["exponent"]["model"]
            t = (pan["fit"].get("text", "{series}: exponent {exponent} · R² {r2}")
                 .replace("{series}", labels[sn]).replace("{exponent}", f["exponent"]["printed"])
                 .replace("{r2}", f["r2"]["printed"]).replace("{n}", str(md["n"]))
                 .replace("{range}", f"{x_label(fig, var, md['lo'])}–{x_label(fig, var, md['hi'])}"))
            if "INFERRED" not in tags_in(t):           # either spelling; printed as the plain word
                t += " (INFERRED)"
            cy_ = y + ns * 0.7
            cv.el("line", dict(x1=f"{m:.1f}", y1=f"{cy_:.1f}", x2=f"{m + 18:.1f}", y2=f"{cy_:.1f}", stroke=colour[sn],
                               stroke_width=p["stroke"] + 0.5, stroke_dasharray="4 3", data_kind="fit-swatch"))
            cv.text(m + 24, cy_ + ns * 0.35, t, "note", what="fit caption")
            printed += [printed_item(f["exponent"]), printed_item(f["r2"])]
            y += cap_h
        if k < len(P) - 1:
            y += gap
    svg, alt = finish(cv, var, fig, y)
    return svg, alt, printed


# ============================================================ outputs
def alt_warnings(fid, alt, texts):
    """Numbers in the alt text that appear in no text of the figure (a warning, not an error: the check is
    lexical). `texts` = every string the form printed (title, labels, values, ticks, footer)."""
    have = {n.rstrip(",") for t in texts for n in NUM_RE.findall(t)}
    return [f"{fid}: alt text number {n!r} is printed nowhere in the figure"
            for n in NUM_RE.findall(alt) if n.rstrip(",") not in have]


def table_twin(F):
    fig = F["fig"]
    L = []
    for pi, pan in enumerate(fig["panels"]):
        unit = pan.get("unit", "")
        L.append(f"| {fig['x'].get('name', 'x')} | " + " | ".join(
            f"{s['name']} — {pan.get('label', panel_key(pan))}" + (f" ({unit})" if unit else "") for s in fig["series"]) + " |")
        L.append("|---|" + "--:|" * len(fig["series"]))
        for x in F["xs"]:
            vals = []
            for s in fig["series"]:
                c = F["cells"].get((pi, s["name"], x))
                vals.append(c["printed"] if c else "—")
            L.append(f"| {x_text(fig, x)} | " + " | ".join(vals) + " |")
        stats = sorted({c["stat_text"] for (i, _, _), c in F["cells"].items() if i == pi})
        L.append("")
        L.append("Statistic: " + "; ".join(stats) + ".")
        L.append("")
    items = [it for it in F["items"] if it.get("printed") is not None]
    if items:
        L += ["| derived / annotated | series | x | printed | provenance |", "|---|---|---|---|---|"]
        for it in items:
            L.append(f"| {it['kind']} ({it.get('fn', it['id'])}) | {it['series']} | {x_text(fig, it['x'])} | "
                     f"{it['text']} | {it['provenance']} |")
        L.append("")
    return "\n".join(L)


def values_md(D, rendered):
    L = [f"# Figure values — {D['spec'].get('article', '')} (generated by `bench/core/figures.py`; do not edit)", ""]
    if D["draft"]:
        L += ["**DRAFT render: at least one input is not committed (see sources.json).**", ""]
    L += [f"Spec `{D['spec_rel']}` (sha256 `{D['spec_sha'][:16]}…`); inputs and hashes in `sources.json`. "
          "Every value printed in a figure is listed with its statistic or formula, rows, source file and "
          "provenance. INFERRED values are computed by a named series of figures.py DERIVED.", ""]
    for F, outs in rendered:
        fig = F["fig"]
        L += [f"## {fig['id']} — {fig['title']}", ""]
        for v, alt, _ in outs:
            L.append(f"- `{v['file']}` ({v['preset']}) alt: {alt}")
        L += ["", "### Table twin", "", table_twin(F), "### Printed values", "",
              "| printed | unit | panel | series | x | statistic | n | raw value | per-row values | provenance | "
              "rows (labels) | source file | expect |", "|---|---|---|---|---|---|--:|--:|---|---|---|---|---|"]
        for pi, pan in enumerate(fig["panels"]):
            for s in fig["series"]:
                for x in F["xs"]:
                    c = F["cells"].get((pi, s["name"], x))
                    if not c:
                        continue
                    per = ", ".join(f"{val:g}" for _, val in c["dots"]) or "—"
                    exp = f"ok ({c['expect']})" if c.get("expect") else "not in spec"
                    raw = f"{c['value']:.6g}" + (f" ({c['lo']:.6g}–{c['hi']:.6g})" if "lo" in c else "")
                    L.append(f"| {c['printed']} | {pan.get('unit', '')} | {panel_key(pan)} | {s['name']} | "
                             f"{x_text(fig, x)} | {c['stat_text']} | {c['n']} | {raw} | {per} | "
                             f"{c['provenance']} | {', '.join(c['labels'])} | `{c['source']}` | {exp} |")
        extra = {}
        for _, _, printed in outs:
            for pr in printed:
                if pr["kind"] != "value":              # series + panel: two fits may print the same "0.99"
                    extra[(pr["kind"], pr["text"], str(pr.get("x")), str(pr.get("series")), str(pr.get("panel")))] = pr
        for (kind, text, *_), pr in extra.items():
            it = pr.get("item")
            if it is not None:
                pk = it["panel"] if isinstance(it["panel"], str) else panel_key(fig["panels"][it["panel"]])
                stat = f"{kind}: {it.get('formula', '')}"
                raw = f"{it['value']:.6g}" if it.get("value") is not None else ""
                exp = f"ok ({it['expect']})" if it.get("expect_ok") else "not in spec"
                L.append(f"| {text} | | {pk} | {it['series']} | {x_text(fig, it['x'])} | {stat} | | {raw} | | "
                         f"{it['provenance']} | | {it['source']} | {exp} |")
            else:
                L.append(f"| {text} | | {panel_key(fig['panels'][pr['panel']])} | {pr.get('series', '')} | "
                         f"{x_text(fig, pr['x']) if 'x' in pr else ''} | {kind} | | "
                         f"{pr['value'] if 'value' in pr else ''} | | {pr['provenance']} | | {pr['source']} | |")
        L.append("")
    return "\n".join(L)


def tool_rev():
    rc, rev = git(HERE, "rev-parse", "HEAD")
    _, dirty = git(HERE, "status", "--porcelain", "--", "figures.py", "svgkit.py", "svg2png.py")
    return {"git_rev": rev if rc == 0 else None, "dirty": bool(dirty)}


def sources_json(D, outputs, png=None):
    return {"tool": {"name": "bench/core/figures.py", **tool_rev(),
                     "python": ".".join(map(str, sys.version_info[:3]))},
            "spec": {"path": D["spec_rel"], "sha256": D["spec_sha"]},
            "draft": D["draft"],
            "inputs": [D["inputs"][k] for k in sorted(D["inputs"])],
            "outputs": outputs,
            "png": png or []}                  # svg2png records (Chrome version, font, scale, sha256)


# ============================================================ commands
def not_drawn(F, main):
    """Every derived/annotated item and every reference of the spec must be drawn in the main variant (a feed may
    hide an x, a panel or a series). A form that accepts an item and leaves it off is refused: the item would be
    listed in values.md and the table twin without being in the figure."""
    fig = F["fig"]
    v, _, printed = main
    got_items = {id(pr["item"]) for pr in printed if pr.get("item") is not None}
    got_refs = {id(pr["ref"]) for pr in printed if pr.get("ref") is not None}
    for it in F["items"]:
        if it.get("printed") is not None and (it["x"] in v["xs"] or it.get("must_draw")) and id(it) not in got_items:
            raise SpecError(f"figure {fig['id']}: {it['kind']} {it['text']!r} ({it['id']}, x {it['x']}) is not drawn by "
                            f"the {fig['form']} form; it would be listed in values.md and the table twin only")
    for j, r in enumerate(fig.get("refs") or []):
        if id(r) not in got_refs:
            raise SpecError(f"figure {fig['id']}: refs[{j}] {r['label']!r} is not drawn by the {fig['form']} form; it "
                            f"would be listed in values.md only")


def build(spec, repo=None, draft=False, only=None):
    """Load, compute, check expect, lay out. Raises SpecError / ExpectError / SK.LayoutError; writes nothing."""
    D = load(spec, repo, draft, only)
    mism = [m for F in D["figures"] for m in check_expect(F)]
    if mism:
        raise ExpectError(mism)
    rendered = []
    for F in D["figures"]:
        outs = []
        for v in variants(F):
            svg, alt, printed = draw(F, v)
            D["warnings"].extend(alt_warnings(v["uid"], alt, v.get("texts", [p["text"] for p in printed])))
            outs.append((v, alt, printed))
            v["svg"] = svg
        rendered.append((F, outs))
        not_drawn(F, outs[0])
        seen = set()
        for _, _, printed in outs:
            for pr in printed:
                c, it = pr.get("cell"), pr.get("item")
                if c is not None and not c.get("expect") and id(c) not in seen:
                    seen.add(id(c))
                    D["warnings"].append(f"{F['fig']['id']}: printed {c['printed']!r} ({panel_key(F['fig']['panels'][c['panel']])}, "
                                         f"{c['series']}, x {c['x']}) has no `expect` entry (unchecked)")
                if it is not None and not it.get("written") and it.get("expect") is None and id(it) not in seen:
                    seen.add(id(it))
                    D["warnings"].append(f"{F['fig']['id']}: derived {it['kind']} {it['text']!r} (x {it['x']}) has no "
                                         f"`expect` (computed, but unchecked against the article)")
    return D, rendered


def write(D, rendered, out_dir, png=None):
    os.makedirs(out_dir, exist_ok=True)
    outputs = []
    for F, outs in rendered:
        for v, _, _ in outs:
            b = v["svg"].encode("utf-8")
            with open(os.path.join(out_dir, v["file"]), "wb") as f:
                f.write(b)
            outputs.append({"path": v["file"], "sha256": hashlib.sha256(b).hexdigest(), "preset": v["preset"],
                            "font": SK.PRESETS[v["preset"]]["font"]})
        tw = reader(table_twin(F)).encode("utf-8")     # embedded for readers: plain words (values.md keeps the tags)
        name = f"{F['fig']['id']}-table.md"
        with open(os.path.join(out_dir, name), "wb") as f:
            f.write(tw)
        outputs.append({"path": name, "sha256": hashlib.sha256(tw).hexdigest()})
    with open(os.path.join(out_dir, "values.md"), "w", encoding="utf-8") as f:
        f.write(values_md(D, rendered))
    with open(os.path.join(out_dir, "sources.json"), "w", encoding="utf-8") as f:
        json.dump(sources_json(D, outputs, png), f, indent=1, ensure_ascii=False)
        f.write("\n")


def png_jobs(rendered):
    """(variant, png name, svg2png kwargs) for every feed variant (at its preset target) and, when the figure
    asks with "article_png": true, the article variant at scale 2."""
    jobs = []
    for F, outs in rendered:
        for v, _, _ in outs:
            pre = SK.PRESETS[v["preset"]]
            margin = min(40, 2 * pre["margin"] - 4)
            if v["preset"].startswith("feed-"):
                target = f"{pre['width'] * 2}x{pre['height'] * 2}"
                jobs.append((v, f"{v['uid']}-{target}.png", dict(target=target, margin=margin)))
            elif F["fig"].get("article_png"):
                jobs.append((v, f"{v['uid']}-2x.png", dict(scale=2, margin=margin)))
    return jobs


class WriteError(Exception):
    """An I/O error while writing the outputs: exit 1."""


def stale_outputs(out_dir, keep, ids):
    """Files in out_dir that an earlier figures.py render wrote and this one does not: those its sources.json lists
    (outputs and PNGs), and those named after a figure id of this render (<id>.svg, <id>-feed.svg,
    <id>-feed-WxH.png, <id>-2x.png, <id>-table.md). Other files (hand-made figures) are never touched."""
    if not os.path.isdir(out_dir):
        return []
    old = set()
    try:
        with open(os.path.join(out_dir, "sources.json"), encoding="utf-8") as f:
            src = json.load(f)
        old = {o["path"] for o in src.get("outputs", [])} | {p["png"] for p in src.get("png", [])}
    except (OSError, ValueError, KeyError, TypeError, AttributeError):
        pass
    old = {n for n in old if isinstance(n, str) and n == os.path.basename(n) and not n.startswith(".")}
    pat = re.compile(r"^(?:%s)(?:\.svg|-feed\.svg|-feed-\d+x\d+\.png|-2x\.png|-table\.md)$"
                     % "|".join(map(re.escape, ids))) if ids else None
    return sorted(n for n in os.listdir(out_dir)
                  if n not in keep and os.path.isfile(os.path.join(out_dir, n))
                  and (n in old or (pat is not None and pat.match(n))))


def write_out(D, rendered, out_dir, found=None, png=False):
    """Stage every output under bench/core/tmp/ (and rasterise there with --png), then move it into out_dir and
    remove the stale outputs of an earlier render (review #5). A failure before the move leaves out_dir untouched.
    Returns (number of PNGs, removed stale names)."""
    stage = os.path.join(HERE, "tmp", f"figures-stage-{os.getpid()}-{time.time_ns()}")
    try:
        try:
            write(D, rendered, stage)
            recs = []
            if png:
                for v, name, kw in png_jobs(rendered):
                    rec = svg2png.render(os.path.join(stage, v["file"]), out=os.path.join(stage, name), theme="light",
                                         surface=SK.THEME_L["surface"], sidecar=False, prereqs=found, **kw)
                    rec["svg"], rec["png"] = v["file"], name
                    recs.append(rec)
                write(D, rendered, stage, png=recs)
            keep = set(os.listdir(stage))
            stale = stale_outputs(out_dir, keep, [F["fig"]["id"] for F, _ in rendered])
        except OSError as e:
            raise WriteError(f"writing the staged render failed, nothing written to {out_dir}: {e}")
        try:
            os.makedirs(out_dir, exist_ok=True)
            for name in sorted(keep):
                shutil.move(os.path.join(stage, name), os.path.join(out_dir, name))
            for name in stale:
                os.remove(os.path.join(out_dir, name))
        except OSError as e:
            raise WriteError(f"moving the staged render into {out_dir} failed part-way, the dir may hold a partial "
                             f"render (re-run the render): {e}")
        return len(recs), stale
    finally:
        shutil.rmtree(stage, ignore_errors=True)


def main(argv=None):
    ap = argparse.ArgumentParser(prog="figures.py", description=__doc__.split("\n\n")[0],
                                 epilog="Prerequisites: none for SVG (stdlib). --png: " + svg2png.PREREQ_LINE
                                        + ". Format, forms, derived series: this module's docstring and "
                                          "docs/guides/figures.md.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("check", "render"):
        s = sub.add_parser(name)
        s.add_argument("--spec", required=True, help="figures.json (paths inside are repo-relative)")
        s.add_argument("--only", help="comma-separated figure ids")
        s.add_argument("--draft", action="store_true", help="admit uncommitted inputs (warning per file)")
        s.add_argument("--repo", help="repo root (default: git top-level of the spec's dir)")
        if name == "render":
            s.add_argument("--out", help="output dir (default: <spec dir>/img)")
            s.add_argument("--png", action="store_true", help="also rasterise each feed SVG at its preset target "
                           "(and article SVGs at 2x when the figure sets article_png) via bench/core/svg2png.py")
    a = ap.parse_args(argv)
    only = [s.strip() for s in a.only.split(",") if s.strip()] if a.only else None
    if a.cmd == "render" and only and not a.out:       # review #4: values.md/sources.json would lose the others
        print("figures.py: render --only needs --out DIR: values.md and sources.json are rewritten from the figures "
              "of this render, so a partial render into img/ would drop the provenance of the others. Render the "
              "whole spec into img/, or try figures in a scratch dir (--out bench/core/tmp/try/img).", file=sys.stderr)
        return 2
    found = None
    if a.cmd == "render" and a.png:
        try:                                          # before anything is computed or written
            found = svg2png.check_prereqs()
        except svg2png.PrereqError as e:
            print(str(e), file=sys.stderr)
            return 3
    try:
        D, rendered = build(a.spec, a.repo, a.draft, only)
    except SpecError as e:
        print(f"figures.py: {e}", file=sys.stderr)
        return 2
    except ExpectError as e:
        print("figures.py: EXPECT MISMATCH (the figure would print values the article does not):", file=sys.stderr)
        for m in e.mismatches:
            print(f"  {m['message']}", file=sys.stderr)
        return 5
    except SK.LayoutError as e:
        print(f"figures.py: LAYOUT: {e}", file=sys.stderr)
        return 6
    for w in D["warnings"]:
        print(f"figures.py: WARN {w}", file=sys.stderr)
    for F, outs in rendered:
        n = sum(1 for c in F["cells"].values() if c.get("expect")) + sum(1 for it in F["items"] if it.get("expect_ok"))
        print(f"{F['fig']['id']}: {len(F['cells'])} values, {len(F['items'])} derived/annotated items, {n} match "
              f"expect; variants: {', '.join(v['preset'] for v, _, _ in outs)}")
        for (pi, sn, x), c in F["cells"].items():
            print(f"  {panel_key(F['fig']['panels'][pi])}\t{sn}\t{x}\t{c['printed']}\t{c['provenance']}\t{c['stat_text']}"
                  + ("\tok" if c.get("expect") else ""))
        for it in F["items"]:
            print(f"  {it['id']}\t{it['series']}\t{it['x']}\t{it['text']}\t{it['provenance']}"
                  + ("\tok" if it.get("expect_ok") else ""))
    if a.cmd == "check":
        print("figures.py check: OK (nothing written)")
        return 0
    out = os.path.abspath(a.out) if a.out else os.path.join(os.path.dirname(os.path.abspath(a.spec)), "img")
    if a.png and not png_jobs(rendered):
        print("figures.py: WARN --png: no feed variant and no article_png in the rendered figures; no PNG made",
              file=sys.stderr)
    try:
        n_png, stale = write_out(D, rendered, out, found, a.png)
    except svg2png.PrereqError as e:
        print(str(e), file=sys.stderr)
        return 3
    except (svg2png.RenderError, svg2png.InputError) as e:
        print(f"figures.py: PNG failed, nothing written: {e}", file=sys.stderr)
        return 4
    except WriteError as e:
        print(f"figures.py: {e}", file=sys.stderr)
        return 1
    print(f"figures.py render: wrote {sum(len(o) for _, o in rendered)} SVG(s), {n_png} PNG(s), table twins, "
          f"values.md, sources.json -> {os.path.relpath(out, os.getcwd())}" + (" [DRAFT]" if D["draft"] else ""))
    if stale:
        print(f"figures.py render: removed stale output(s) of an earlier render: {', '.join(stale)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
