# Article figures — prerequisites and tools

Article figures are drawn as theme-aware SVG by the repo's stdlib chart tools and rasterised to PNG for platforms that
need an image (LinkedIn post images at 1080×1080 or 1080×1350, PNG exports of long-form figures). The rasteriser is
headless Google Chrome, driven by `bench/core/svg2png.py`: Chrome is the engine the chart tools' text widths were
calibrated against, it honours the SVGs' CSS variables and `prefers-color-scheme`, and with the window sized from the
SVG it gives an exact pixel size. The plan behind this is `docs/analysis/2026-11-24-1300-article-figure-tooling-plan.md`
(§5, §6).

## Prerequisites

| needed | why | checked by |
|---|---|---|
| `google-chrome-stable` (the Google deb, `/usr/bin/google-chrome[-stable]`) | the rasteriser | `svg2png.py`, before any work |
| `fontconfig` (`fc-match`) and `fonts-noto-core` | the pinned face: `fc-match "Noto Sans"` must return Noto Sans, so another box cannot silently change text metrics | `svg2png.py`, before any work |
| `python3-pil` (apt) | the margin check and `--preview` | `svg2png.py`, before any work |

Not used, even when present: the snap `chromium`, `firefox`, `rsvg-convert`, `cairosvg`, ImageMagick, Playwright.
There is no fallback to any of them. `CHROME=/path/to/google-chrome` is the only override, and it refuses a snap,
chromium or firefox binary.

**Install on a fresh box** (as root; a box that already has the three items needs nothing):

```bash
apt-get update
apt-get install -y fontconfig fonts-noto-core python3-pil curl gnupg
install -d -m 0755 /etc/apt/keyrings
curl -fsSL https://dl.google.com/linux/linux_signing_key.pub | gpg --dearmor -o /etc/apt/keyrings/google-chrome.gpg
echo "deb [arch=amd64 signed-by=/etc/apt/keyrings/google-chrome.gpg] https://dl.google.com/linux/chrome/deb/ stable main" \
  > /etc/apt/sources.list.d/google-chrome.list
apt-get update
apt-get install -y google-chrome-stable
```

No pip, npm or `playwright install` step is part of this route.

**Verify** (as the normal user):

```bash
google-chrome --version; fc-match -f '%{family}\n' 'Noto Sans'; python3 -c 'import PIL; print(PIL.__version__)'
python3 bench/core/svg2png.py --check-prereqs
```

`--check-prereqs` prints what it found and exits 0, e.g. (this box, 2026-11-24):

```
chrome:     /usr/bin/google-chrome-stable (Google Chrome 158.0.8127.36)
fontconfig: fontconfig version 2.17.1
font:       Noto Sans -> /usr/share/fonts/truetype/noto/NotoSans-Regular.ttf (system-ui -> Noto Sans)
PIL:        12.1.1
svg2png: prerequisites OK
```

**When something is missing**, the tool prints one line on stderr naming it and the install command, exits **3**, and
writes nothing:

```
svg2png: google-chrome not found (looked for $CHROME, google-chrome-stable, google-chrome) — install as root: apt-get install google-chrome-stable (repo setup: docs/guides/figures.md#prerequisites)
svg2png: fc-match not found — install as root: apt-get install fontconfig
svg2png: font "Noto Sans" missing (fc-match gave "DejaVu Sans") — install as root: apt-get install fonts-noto-core
svg2png: Python package PIL not importable — install as root: apt-get install python3-pil
```

The first missing item is reported; fix it and run again. Other tools that export PNG call `svg2png.check_prereqs()`
before writing any file and print the same message. The browser tests in `bench/core/test_svg2png.py` fail with the
same message; they are skipped only with `FIGURES_NO_BROWSER=1`, which prints
`SKIPPED: browser tests disabled by FIGURES_NO_BROWSER=1`.

## svg2png.py

```bash
# post image: a 540×675 (or 540×540) feed SVG → exactly 1080×1350 (or 1080×1080), light
python3 bench/core/svg2png.py F1-feed.svg --out img/F1-feed-1080x1350.png --target 1080x1350
# long-form figure as PNG at 2× (the default scale), with a 400 px-wide preview for a desktop look
python3 bench/core/svg2png.py chart.svg --out img/chart.png --preview
# dark render of a theme-aware SVG (a light-only feed SVG stays light)
python3 bench/core/svg2png.py chart.svg --out img/chart-dark.png --theme dark
python3 bench/core/svg2png.py --check-prereqs
```

| option | meaning |
|---|---|
| `--out PNG` | output path (default: the SVG path with `.png`) |
| `--scale S` | device scale factor; output = SVG `width`/`height` × S (default 2) |
| `--target 1080x1350\|1080x1080` | feed preset: exact output size, scale derived from the SVG; an SVG of the wrong aspect is refused (exit 2) |
| `--theme light\|dark` | forces `prefers-color-scheme` (default light) |
| `--margin PX` | width of the blank edge band in physical px (default 40, the feed safe margin; 0 = off) |
| `--surface '#rrggbb'` | surface colour for the margin check (default: the top-left pixel) |
| `--preview` | also writes `<out>-preview.png`, 400 px wide |
| `--no-sidecar` | do not write `<out>.json` |

**What it does.** The Chrome window is sized from the SVG's own `width`/`height` (or its `viewBox`), because a window
smaller than the SVG crops without any warning. Chrome runs headless with a throwaway profile under the ignored
`bench/core/tmp/`, so the owner's running Chrome is never touched and parallel renders do not lock each other. The
render is then checked, and only a render that passes every check is moved to `--out`:

| check | passes when |
|---|---|
| size | exactly SVG size × scale (or the `--target` size) |
| opaque | PNG colour type RGB, no alpha channel |
| bytes | ≤ 5,000,000 bytes |
| margin | every pixel of the outer `--margin` px band equals the surface colour (catches content that touches or overflows the edge, i.e. a crop inside the SVG itself) |

A failure exits **4** with one line naming the check and both values, e.g.
`svg2png: margin check failed (40 px edge band, surface #fcfcfb): right band has #fcfcf3 at (1430,167) — …`; the
rejected PNG is kept under `bench/core/tmp/svg2png-rejected/` for a look. A Chrome failure exits 4 too
(`chrome exited <rc> for <svg>: <last stderr line>` or `chrome wrote no file for <svg>: …`). Bad input (unreadable
SVG, `%` sizes, `--scale` contradicting `--target`) exits **2**.

The 40 px default is the feed safe margin. Charts from the campaign tools (`report.py`, `make_charts.py`) put their
title about 14 px from the top, so they fail it by design; rasterise those with `--margin 0` or a small band, and read
any failure on the left, right or bottom band as a real overflow in the SVG.

**Provenance.** Each PNG gets a sidecar `<out>.json` (iron rule 2): Chrome path and version, the font fc-match
resolves for Noto Sans and for `system-ui`, fontconfig and PIL versions, scale, target, theme, margin, surface colour,
and the sha256 of the SVG and the PNG. `render()` returns the same record, so a caller that keeps its own
`sources.json` can pass `sidecar=False` and store it there.

**From Python:** `import svg2png` (with `bench/core` on `sys.path`), then `svg2png.check_prereqs()` (dict of versions,
or `PrereqError` whose message is the one-line text above) and `svg2png.render(svg, out=…, target=…|scale=…,
theme=…, margin=…, preview=…, sidecar=…)`, which raises `InputError` (2), `PrereqError` (3) or `RenderError` (4).

**Tests:** `python3 bench/core/test_svg2png.py` (IHDR parse, the four checks, size planning, every prerequisite
message with `PATH`/`CHROME` emptied or faked, Chrome failures, and end-to-end renders: 540×675 → exactly 1080×1350
RGB with a marker flush with the bottom edge intact, 540×540 → 1080×1080, dark theme). Scratch goes to
`bench/core/tmp/unit-svg2png/`.

<!-- figures.py sections follow -->

## figures.py

`bench/core/figures.py` draws an article's figures from a spec, `docs/articles/<id>-<slug>/figures.json`, over
**committed** campaign rows only. Every printed number is computed from the rows with a named statistic (or a named
derived formula), compared with the number the article prints (`expect`), and listed in `values.md` with its rows,
source file and provenance tag (`MEASURED`, `INFERRED`, `CLAIMED`; the figure itself prints them as plain words, see
**Provenance words** below). The full key reference is the module docstring (`python3 bench/core/figures.py -h`
points to it); this section is the working summary.

```bash
python3 bench/core/figures.py check  --spec docs/articles/<id>-<slug>/figures.json            # writes nothing
python3 bench/core/figures.py render --spec docs/articles/<id>-<slug>/figures.json --png      # → img/
python3 bench/core/figures.py render --spec … --only F1,F3 --out bench/core/tmp/try/img       # a scratch look
```

### The spec

```json
{
  "article": "S5.4",
  "sources": {"k7": "campaigns/perf/…/dflash-k7/results.jsonl", "unf": "campaigns/perf/…/dflash-unfused/results.jsonl"},
  "rounding": "half_up",
  "figures": [{
    "id": "F1", "form": "paired_bars", "preset": "article", "article_png": true,
    "title": "One vLLM flag: 35B-A3B MXFP4 decode 16.6 → 110.2 tok/s at 10k (Sly 1.9.1, R9700)",
    "subtitle": "Mean of 3 requests (dots: each request)", "footer": "campaign 2026-11-04-1527 · 3 depths, no fit",
    "alt": "…every number the figure shows, in words…",
    "where": {"kind": "request"},
    "x": {"from_label": "-(\\d+)$", "name": "context", "fmt": "{:,.0f}k", "scale": 0.001},
    "series": [{"name": "default (EMULATION)", "source": "k7", "label_prefix": "dflash-k7-", "color": "grey"},
               {"name": "triton_unfused", "source": "unf", "label_prefix": "dflash-unfused-", "color": "accent1"}],
    "short_labels": {"default (EMULATION)": "EMULATION"},
    "panels": [{"metric": "decode_tok_s", "stat": "mean", "reps": "dots", "unit": "tok/s", "fmt": "{:.1f}", "label": "decode"},
               {"metric": "prefill_tok_s", "stat": "mean", "reps": "dots", "unit": "tok/s", "fmt": "{:,.0f}", "label": "prefill"}],
    "expect": {"decode_tok_s": {"triton_unfused": {"10000": "110.2"}, "default (EMULATION)": {"10000": "16.6"}}},
    "annotations": [{"panel": 0, "series": "triton_unfused", "x": 10000,
                     "derive": {"fn": "ratio", "of": ["triton_unfused", "default (EMULATION)"]},
                     "fmt": "{:.1f}×", "text": "{value} (INFERRED: {a} / {b})", "expect": "6.6×"}],
    "feed": {"preset": "feed-1x1", "x": [10000], "panels": [0], "title": "One vLLM flag: decode 16.6 → 110.2 tok/s",
             "alt": "…"}
  }]
}
```

- **Inputs.** Repo-relative JSONL files, committed and unmodified (or a source object: glob, whole-file JSON, a
  report table, derived keys; see **Source objects** below). A `tmp/` or `var/` segment, a `..` escape or an
  uncommitted file is refused (exit 2); `--draft` admits uncommitted files with a warning and marks the outputs draft.
- **x.** `from_label` (a regex group of the row label), `field` (a numeric field constant within a label) or `group`
  (categorical: rows grouped by a field, e.g. `config`; `labels` maps a value to its display text). `values` picks
  and orders the x values.
- **series.** Each names its `source` and selects rows with `label_prefix` or an exact `labels` list. Use `labels`
  when a prefix would also catch a sibling arm (`pf-cr32000` vs `pf-cr32000-q8`): the check names the stray label.
  A series may add its own `where` (exact match, over the figure's and panel's), and in a one-panel figure with a
  measured panel its own `metric` and `scale`: two files that store one quantity under different fields and units
  (`wall_s` in seconds, `duration_ms` in milliseconds) go on one axis. values.md names the series' field and scale
  (``mean of 1 rows of `duration_ms` ×0.001``). A series `scale` and a panel `scale` together are exit 2 (the two
  factors would multiply): give the unit conversion once.
- **panels.** One metric (or one `derived` series) each, with its statistic, `fmt`, `unit` and `label`; `scale`
  (0–1 score → 0–100) and `domain` (the axis range, e.g. `[0, 100]`, rounded out to nice ticks; a value outside it is
  a layout error) are optional. The bar forms are zero-based: their `domain` must start at or below 0 (exit 2); a
  zoomed axis is for `dot_strip` and `dumbbell_pair`.
- **rounding.** `half_even` (the default, Python's `format`: an exact binary tie goes to even, 3678.5 → `3,678`) or
  `half_up` (the row's decimal value rounded half up, 3678.5 → `3,679`, the way a reader rounds). Set it to whatever the article's ledger used; a mismatch shows up as an `expect` failure on a tie.
- **feed.** A phone variant of the same figure: its own preset (`feed-1x1` 540×540, `feed-4x5` 540×675, light only,
  larger minimum font sizes), and optionally fewer x values, panels or series, its own title, subtitle, footer and alt.
  `short_labels` shortens series names and x texts in every variant.

### Source objects: glob, whole-file JSON, report tables, derived keys

A source given as a path string is one JSONL file, exactly as before. A source given as an object (owner-approved
2026-12-04) reads inputs the JSONL reader cannot: rows without a `label`, per-run JSON score files, and a table in
a committed report. Every file still passes the same refusals (no `tmp/` or `var/`, no escape, committed or
`--draft`), and `sources.json` records its sha256.

| key | meaning |
|---|---|
| `path` | one repo-relative file (or `glob`, not both) |
| `glob` | a repo-relative pattern (`*`, `**`); every match is read, refused like a `path`, and hashed on its own in `sources.json` `inputs[].files`; a cell's source names the file(s) its rows came from; no match is exit 2; a file committed at HEAD that the pattern matches but that is deleted in the working tree is exit 2 (a warning under `--draft`), so a deletion cannot silently shrink the set; a cell whose rows come from more than one matched file is exit 2 unless `pool_files` |
| `pool_files` | `true` on a `glob` source only: a cell may average rows of several matched files (e.g. reruns that write the same file name in different directories). Without it, such a cell is exit 2: select one file per cell with a tighter glob, a `keys` field cut from the path (`{"file": "path", "regex": "/(r\\d)/"}`) and a series `where`. Recorded in `sources.json` |
| `format` | `jsonl` (default) · `json` (a whole file: an object is one row, an array of objects is rows; nested values are also reachable as dotted keys, `ci95_nats.0`, `kl_per_position.median`) · `md_table` (below) |
| `keys` | derived row fields: `{"<new field>": {"field": "<row field>"}}` or `{"file": "name"\|"path"}`, with an optional `regex` (group 1, else the whole match); the value is a string; no value or no match gives no field; a row that already has the field is exit 2 (a key never overwrites a stored value) |
| `provenance` | `md_table` only, required: `MEASURED`, `INFERRED` or `CLAIMED`, what the cells this source reads are (a report table mixes them: a measured column, a fitted exponent = `INFERRED`, a cited figure = `CLAIMED`). Every cell read from the source carries it in values.md, sources.json and `data-provenance` (only `INFERRED` is drawn hollow). Read columns of different provenance through two sources |
| `heading`, `table`, `melt` | `md_table` only: the heading text (without the `#`s; it must occur exactly once), the 0-based index of the table under it (up to the next `#` heading of the same or a higher level; a setext heading does not end the section; fenced code, backtick or `~~~`, and `<!-- … -->` comments are skipped; a table without leading pipes in the section is exit 2), and an optional `melt` `{"columns": [...], "name": "…", "value": "…"}` that turns each listed column into its own row (`name` = the column header, `value` = the cell; an empty cell gives no row) |

A table cell becomes a number only when it is a plain number in ASCII digits (a true minus, thousands commas, and
`**`, `_`, `*` or backticks around the whole cell are accepted); anything else stays text, so `~476` (an
approximation) is never read as 476 and `2**10` is not 210. A report-table cell is one printed value: its statistic
reads "as printed in the report table" (not "mean of 1 rows"), and a cell of more than one row, or stat `n`, is
exit 2. It names `<path> § <heading>, table <index> (0-based)` as its source in values.md, the index as the spec
gives it. A categorical x (`x.group`) refuses selected rows
that lack the group field (they would pool under an x printed `None`): select them with a series `where`.

Rows of two files paired by a key cut from a field, with each series reading its own field and unit (S6.2 F4: local
`wall_s` in s against Haiku `duration_ms`, no `label` in either file):

```json
"sources": {
  "local": {"path": "campaigns/workers/…/summary.jsonl",
            "keys": {"pair": {"field": "arm", "regex": "^(.+)\\.P0$"}, "label": {"field": "arm"}}},
  "haiku": {"path": "campaigns/workers/…/arms-haiku/ledger.jsonl",
            "keys": {"pair": {"field": "arm", "regex": "^(.+)\\.haiku$"}, "label": {"field": "arm"}}}},
"x": {"group": "pair", "name": "task", "values": ["classify.S.V2", "…"]},
"series": [{"name": "local", "source": "local", "where": {"preset": "P0", "rep": ""}},
           {"name": "Haiku", "source": "haiku", "metric": "duration_ms", "scale": 0.001}],
"panels": [{"metric": "wall_s", "stat": "mean", "fmt": "{:.1f}", "unit": "s"}]
```

Per-run JSON files by glob, the run name cut from the file name (S4.0 F9, `kldf2-<run>.json`):

```json
"kld": {"glob": "campaigns/perf/2026-11-09-1825-27b-arms-kld/results/forced-*/kld-forced-final.d/kldf2-*.json",
        "format": "json", "keys": {"run": {"file": "name", "regex": "^kldf2-(.+)\\.json$"}}}
```

A table in a committed report, one row per depth (S4.0 F8, the hipfire §3.1 table, whose columns are depths):

```json
"hip31": {"path": "docs/findings/hipfire/2026-09-10-0100-hipfire-final-analysis.md", "format": "md_table",
          "provenance": "MEASURED", "heading": "3.1 The prefill blocker, and the fix", "table": 0,
          "melt": {"columns": ["18k", "37k", "55k", "73k"], "name": "depth", "value": "prefill_tok_s"},
          "keys": {"label": {"field": "depth"}}}
```

with `"x": {"from_label": "(\\d+)k$", …}` and a series `"where": {"27B prefill, tok/s": "default"}`. Committed
campaign rows stay the first choice: read a report table only when the rows behind it are not committed (say so in
the footer), and remember that its numbers are the report's rounded print at its rounded depths, so a fit over them
can differ from the report's own fit (S4.0 F8: exponent −1.30 over the printed 18k–73k columns, −1.324 in the report,
whose fit inputs are not committed).

### Statistics

A panel always names its statistic; nothing is defaulted. `mean`, `median`, `min`, `max`, `n` run over the metric in
the rows of one label (one x, one series). `rep_mean` is the mean of per-rep means (quality scores: rows grouped by
`rep_field`, default `rep`). `aggregate_field` reads `field` from the one aggregate row of the label and says so in the
footer. The engine follows `docs/articles.py stat`, so the ledger's "how checked" number and the chart agree, with one
difference: figures.py skips booleans and non-finite values (NaN, inf), which `articles.py stat` counts (`true` as 1).
**The trap it exists for:** the mean of request rows and an aggregate row's p50 are different numbers (S5.4, default
backend at 10k: mean of 3 request rows 16.6 tok/s, aggregate `decode_tok_s_per_stream_p50` 17.07, both MEASURED,
label `dflash-k7-10000`); `expect` catches a figure that prints the other one.

### Forms

Every form honours the preset's minimum sizes and safe margin, raises a layout error (exit 6) instead of drawing
outside the margin, on top of another label or across a reference line, and lists every value it prints for
`values.md`.

**Provenance words.** The spec, `values.md`, `sources.json`, the SVG's `data-provenance` attributes, the `check`
listing and the error messages use the strict tags. Everything a reader sees uses one mapping of plain words
(`figures.PLAIN`, owner 2026-12-03: upper-case tags on a figure read as written for a machine):

| strict tag (spec, values.md) | printed on the figure and in `<id>-table.md` |
|---|---|
| `MEASURED` | `measured` |
| `INFERRED` | `derived` |
| `CLAIMED` | `claimed` |

That covers every text drawn into the SVG/PNG (title, subtitle, labels, values, annotations, legend, axis titles,
reference labels, the footer and its key, tooltips) and the table twin. A spec text that carries an upper-case tag as a
whole word is printed with the plain word in its place: `"text": "{value} (INFERRED: {a} / {b})"` prints
`6.6× (derived: 110.2 / 16.6)`, `"label": "floor (CLAIMED)"` prints `floor (claimed)`, so existing specs keep working.
The alt text is printed as written. Wherever the tool asks whether a text names its tag, either spelling counts (the
plain word as a whole lower-case word: `unmeasured` names none).

**One INFERRED convention, one key.** In every form an INFERRED (derived) value is drawn lighter with a dashed outline
(bars, segments), dashed (lines) or hollow (dots). Mean ticks are always solid (in `dot_strip` the hollow dots alone
carry INFERRED), and measured rep dots are always solid. The axis title of a derived panel carries `· derived`, and
when a derived panel is drawn the footer gets the one key `dashed or hollow marks = derived (computed, not measured)`,
unless the footer already names the upper-case tag INFERRED (then it is the author's own key, printed with
`derived`). The plain word alone does not suppress the key: `derived` is ordinary prose in a footer.

Two exceptions, both open design questions (not yet decided):
- **`dumbbell_pair` state markers.** The hollow "from" / solid "to" markers encode the state, which the legend
  explains, not the provenance. On a derived panel both markers stay hollow / solid although both are INFERRED (they
  carry `data-provenance="INFERRED"` in the SVG; the connector is dashed, the rep dots hollow, the axis title says
  `· derived`). The automatic key then reads true for the connector, the rep dots and the hollow marker, but does
  not cover the solid "to" marker, and a measured dumbbell elsewhere also has a hollow "from". So for a derived
  dumbbell write a footer that names INFERRED (printed `derived`) and says every marker is computed (it replaces the
  automatic key).
  Unifying this needs a marker shape for "from" other than hollow.
- **`crossing` y-axis title.** With a measured panel the axis is shared by the measured dots and the estimate lines,
  so the title carries no `· derived`; the legend tags each line `(…, derived)`. Without a measured panel (or in a
  feed variant that hides it) only estimate lines are drawn, and the title gets `· derived` (unless it names INFERRED
  or `derived` already).

**Reference marks are not data.** `refs` lines and ticks are drawn thin and solid in `--ink2`, never in the INFERRED
style, so the key never describes them. Their label is the only carrier of their provenance: a label that does not
name its tag gets ` (<plain word>)` appended (`"label": "~200 tok/s target", "provenance": "CLAIMED"` prints
`~200 tok/s target (claimed)`; a label that already says `(CLAIMED)` or `(claimed)` gets no second tag, and prints
`(claimed)`). A mark has one provenance: a tag counts only as a whole word (`unCLAIMED`, `unmeasured` name none), and a
label (or a written annotation's text) that names a tag other than its `provenance` key, or two tags without a key, is
exit 2, in either spelling. The plain words count: `"INFERRED from measured rows: 9"` names two (exit 2), so a label
that describes its inputs avoids them (`"INFERRED from the counters: 9"` prints `derived from the counters: 9`).

**Value column.** In `paired_bars` and `dot_strip`, a panel that draws rep dots (`dot_strip` always), or whose
bar-end value would be crossed by a reference line or tick, prints its values right-aligned in one column right of
the plot, past the axis maximum. An outlying dot can then never sit between a value and its bar end or mean tick
(S5.4 F1, 50k: "92.9" beside the 111 dot), and no value is pushed across a reference line (S5.4 F5, 100k: "174.5"
printed right of the 200 line). "Crossed" counts from the bar end, so a line in the 6 px gap between a bar end and
its value switches the panel too. Panels without dots or crossing references keep the value at the bar end. In a
column panel a reference tick's label (in the row gap above its bar) goes left of the tick when the previous row's
value in the column is in its way.

**Negative values** print a true minus `−` (U+2212), as the articles print them: computed values (cells, `pct_change`
and other derived labels, totals), x texts and axis ticks. To sign a value both ways write the sign in the format,
`{:+.2f}` (`+0.28` / `−0.50`); a literal `+{:.2f}` also prints `−0.50` for a negative value, never `+−0.50`. A
`short_labels` key may write an x text's minus either way (`"-5k"` shortens the printed `−5k`).

| form | panels | shows | minimal spec beyond id/title/alt/x/series |
|---|---|---|---|
| `paired_bars` (`bars` = one panel) | 1–2 | rows = x groups, one bar per series, value at the bar end, rep dots, ref ticks/lines, annotations on their own line; a 2nd panel (cost) shares the rows | `"panels": [{"metric": "decode_tok_s", "stat": "mean", "fmt": "{:.1f}", "unit": "tok/s", "reps": "dots"}, {"metric": "prefill_tok_s", "stat": "mean", "fmt": "{:,.0f}", "unit": "tok/s"}]` |
| `dumbbell_pair` | 1 | exactly 2 series (from → to) per x row: hollow "from", solid "to", `from → to unit`, optional computed `delta`, `missing_text` where one state has no rows | `"panels": [{"metric": "ttft_s", "stat": "mean", "fmt": "{:.2f}", "unit": "s", "reps": "dots"}], "delta": {"fn": "ratio", "of": ["cold", "warm"], "fmt": "{:.1f}×", "text": "{value} (INFERRED)", "expect": {"32000": "13.7×"}}, "missing_text": "cold only"` |
| `dot_strip` | 1 | one dot per rep, a solid mean tick, the printed mean (in the value column), labelled reference lines; optional `interval` (below) | `"panels": [{"derived": "client_decode", "stat": "mean", "fmt": "{:.1f}", "unit": "tok/s", "reps": "dots"}], "refs": [{"panel": 0, "value": 200, "label": "~200 tok/s target (CLAIMED)"}]` |
| `stacked_split` | 2–4 segments, one unit | time split per bar, legend, total at the bar end; annotations (written, or derived from one segment, e.g. the flag's extra prompt time) on their own line under the bar | `"panels": [{"metric": "ttft_s", "stat": "mean", "fmt": "{:.1f}", "unit": "s", "color": "grey"}, {"derived": "gen_time", "stat": "mean", "fmt": "{:.1f}", "unit": "s"}], "total": {"metric": "total_s", "stat": "mean", "fmt": "{:.1f}", "unit": "s"}` |
| `lines` | 1–2, stacked on one x | numeric x on the axis the figure names (`"x_scale": "log"` or `"linear"`, no default), one line per series with a solid marker at every measured x, optional rep dots, direct end labels `<series> <last value>` (moved apart when they collide), printed values per panel (`"values": "ends"` default, `"all"`, `"none"`), optional power-law `fit` (dashed over the fit range, caption `exponent … · R² … (derived)`) and `project_to`, `line_crossing` annotations, horizontal value refs and vertical x markers | `"x_scale": "log", "panels": [{"metric": "decode_tok_s", "stat": "mean", "fmt": "{:.1f}", "unit": "tok/s", "values": "ends", "fit": {"fn": "power_law", "expect": {"llama.cpp": {"exponent": "−0.25", "r2": "0.96"}}}}], "annotations": [{"panel": 0, "derive": {"fn": "line_crossing", "of": ["llama.cpp", "vLLM"]}, "fmt": "{:.0f}k", "text": "lines cross ~{value}", "expect": "38k"}]` |
| `crossing` | rate_model + optional measured | one small plot per x (own y range, stated in its label): dashed estimate lines T(n), the crossing marked and labelled, measured dots at the model's last n; y-axis title, x-axis title and legend wording from panel 0 (`y_title`, default `<label> (<unit>)`; `n_title`, default `generated tokens n`, no formula; `line_label`, default `estimate`, printed as `<series> (estimate, derived)`) | `"panels": [{"id": "model", "derived": "rate_model", "stat": "mean", "n": [1, 256], "fmt": "{:.2f}", "unit": "s"}, {"metric": "total_s", "stat": "mean", "fmt": "{:.1f}", "unit": "s"}], "annotations": [{"x": 10000, "derive": {"fn": "crossing", "panel": "model", "of": ["A", "B"]}, "fmt": "{:.0f}", "text": "pays after ~{value} tokens", "expect": "7"}]` |

**`lines`** draws the repo's depth curves (iron rule 16): a rate against context depth, several engines, ≥4 depths.
x comes from `x.from_label` or `x.field` (a categorical `x.group` is exit 2); `x_scale` is required (`log` puts ticks
at the measured x, `linear` uses nice ticks printed through `x.fmt`). Panels stack and share the x scale; each has its
own y (`y_scale: "log"`, else linear and zero-based, or a `domain`). The value at a line's end goes into the end label
in the right gutter; the other printed values sit above, below or beside their marker, never on another text, marker,
reference line or x marker (exit 6 when no spot is free; set `values` to `ends` or `none`, or shorten labels).
`fit: {"fn": "power_law"}` fits y = a·x^b by least squares on (ln x, ln y) over each fitted series' per-x values
(`series`, default all; the same math as `report.loglog_fit`, unrounded) and prints the exponent and R² (`exponent_fmt`,
`r2_fmt`, default `{:.2f}`) in a caption under the panel, tagged `(derived)`, with `fit.expect` = series → `exponent` /
`r2` / `projected` → printed text. Fewer than 4 x values is exit 2 (take ≥4 depths). `project_to: <x>` extends the
dashed fit line past the data to a hollow marker; the projected value (`fmt`, default the panel's) is the end label,
`<value> (derived)`, values.md lists it as INFERRED beyond the fit range, and the footer gets `power-law fit over
<lo>–<hi>, projected to <x>` unless it already names `<lo>–<hi>`. A fit or crossing adds the one footer key.
A variant draws a fit only when it shows every x of the fit range, and a crossing only when it shows the two x around
it. A `line_crossing` annotation (no `x`; the tool computes it) gives the x where two measured lines cross,
interpolated linearly in the drawn scales (so a log y moves it); no crossing, or more than one, inside the measured
range is exit 2. Its value prints like the x axis,
`fmt(x × x.scale)`, `fmt` defaulting to `x.fmt`. A ref with `value` is a horizontal line; a ref with `x` and neither
`series` nor `value` is a vertical x marker (any x, e.g. a 32,768-token window); both carry their provenance in the
label.

**`dot_strip` interval.** `"interval": {"lo": "<field>", "hi": "<field>", "text": "{value} ({lo}–{hi})"}` on the
panel draws a stored interval (e.g. a bootstrap 95% CI kept with the run) as a whisker with end caps under the dot,
and prints it with the value in the value column. The cell must be one row (a stored interval belongs to one run;
more rows is exit 2), the bounds numeric with lo ≤ hi (after a negative `scale` the two are swapped back into
order), and `text` (default as shown) must contain `{value}`, `{lo}` and `{hi}` and no other placeholder (a literal
brace is `{{` or `}}`; exit 2 otherwise), each printed with the panel's `fmt`; the cell's `expect` is the whole printed text, so the bounds are
checked too. A value outside its interval is a warning. Only `dot_strip` takes it (exit 2 elsewhere), and not on a
derived or `aggregate_field` panel. S4.0 F9:
`"panels": [{"metric": "kl_nats_per_tok", "stat": "mean", "reps": "dots", "fmt": "{:.4f}", "interval": {"lo": "ci95_nats.0", "hi": "ci95_nats.1"}}], "expect": {"kl_nats_per_tok": {"KL": {"b": "0.0575 (0.0424–0.0745)"}}}`.

`stacked_split` with a measured `total` refuses segments that do not add up to it (exit 2); without one the total is
the segment sum, tagged INFERRED. Its annotations take `panel` (the segment a `derive` reads, default 0), `series` and
`x`, and are checked like annotations in `paired_bars`: an unknown series, panel or x, or a written text without a
provenance, is exit 2; a derived value that differs from its `expect` is exit 5. For example
`{"panel": 0, "series": "triton_unfused", "x": 10000, "derive": {"fn": "difference", "of": ["triton_unfused", "EMULATION (default)"]}, "fmt": "{:+.2f} s", "text": "{value} prompt time with the flag", "expect": "+0.28 s"}`
prints `+0.28 s prompt time with the flag (derived)` under the triton_unfused bar at 10k. Reference marks (`refs`)
are written values: each needs a provenance (key, or a tag or its plain word in its label). A line without `series`/`x` crosses the plot;
with them it is a tick across that one bar.

**Allowed keys.** An annotation, its `derive` and a reference take only these keys; any other key (a misspelt
`"expext"`, which would otherwise leave the value unchecked) is exit 2:

| item | keys |
|---|---|
| written annotation | `panel`, `series`, `x`, `text`, `provenance` |
| derived annotation (incl. `crossing`) | `panel`, `series`, `x`, `derive`, `fmt`, `text`, `expect`, `provenance` (INFERRED only) |
| `line_crossing` annotation (`lines`) | `panel`, `derive`, `fmt`, `text`, `expect`, `provenance` (INFERRED only); no `x`, no `series` |
| `derive` | `fn`, `of`, `panel` |
| reference (line or tick) | `panel`, `value`, `label`, `provenance`, `source`, `series` + `x` (tick only) |
| x marker (`lines`) | `panel`, `x`, `label`, `provenance`, `source` |
| `fit` (a `lines` panel key) | `fn`, `series`, `project_to`, `exponent_fmt`, `r2_fmt`, `fmt`, `text`, `expect` |

The panel keys `values`, `fit` and `y_scale`, and the figure key `x_scale`, belong to `lines`, and `interval` to
`dot_strip`; in another form they are exit 2. A source object takes only the keys of its table above, a `keys`
entry only `field`, `file` and `regex`, a `melt` only `columns`, `name` and `value` (else exit 2).

### Derived series

A named registry (not an expression evaluator). Every derived value is tagged INFERRED, and its formula, operands and
rows go to `values.md`.

| name | kind | formula |
|---|---|---|
| `client_decode` | panel | (gen_tokens − 1) / (total_s − ttft_s) per row: the client-clock decode rate |
| `gen_time` | panel | total_s − ttft_s per row: the generation time |
| `step_ms` | panel | 1000 × constant / stat(of); `of` = a row field (default `decode_tok_s`) or `client_decode`; `constant` = `{"value", "provenance", "source"}`, once or per series name (e.g. tokens per step 2.881 from the findings doc) |
| `rate_model` | panel | T(n) = TTFT + (n − 1) / decode over `"n": [n0, n1]`; the cell value is T(n1) |
| `ratio` | pair | A / B |
| `difference` | pair | A − B |
| `pct_change` | pair | (A − B) / B × 100; a drop prints with a true minus, `−13.8%` |
| `crossing` | pair | the n where two rate_model lines cross: 1 + (TTFT_B − TTFT_A) / (1/decode_A − 1/decode_B) |
| `line_crossing` | pair (`lines` only, no `x`) | the x where the measured lines A and B cross: linear interpolation in the drawn x and y scales between the two neighbouring x where A − B changes sign; none or more than one inside the measured range is exit 2; printed as `fmt(x × x.scale)` |
| `power_law` | `lines` panel `fit` | y = a·x^b, least squares on (ln x, ln y): exponent b and R² of the log-log regression; `project_to` adds a·x^b at that x (INFERRED beyond the fit range) |

A panel series replaces `metric` (`"derived": "client_decode"`); the panel's statistic applies to the per-row values.
A pair series fills an annotation's `derive` or a dumbbell `delta`: `"of": [A, B]` at the annotation's x and panel.
The text may use `{value}`, `{a}` and `{b}`; the tag is appended when the text names it in neither spelling, printed
` (derived)`. A written annotation (no `derive`) is printed as written (a tag as its plain word) and needs a provenance; a number in it draws the warning "as written in
the spec (not computed); use "derive"".

### expect

`expect` maps panel key → series → x → the text the article prints, and `annotations[].expect`, `delta.expect` and
`total.expect` do the same for computed labels. `check` and `render` compare at the printed precision and stop with
exit 5 on the first table of mismatches, e.g.
`F3 annotations[0] (crossing) 'default (EMULATION)' x 10000: expected '6', computed '7' (…formula…, raw 6.56)`.
A negative value prints with a true minus (`−13.8%`); its `expect` may be written with either sign, `"-13.8%"` or
`"−13.8%"`, so specs written before 2026-11-24 still match. Only the `expect` side is folded: a hyphen that is still
in the printed text (e.g. after a letter, `x-5.0`) does not match a true minus in the `expect`. A provenance tag in
an `expect` (from a `fmt` that prints one) is compared as the reader sees it, on both sides: `"5.0× INFERRED"` and
`"5.0× derived"` both match the printed `5.0× derived`.
A printed value or a derived label with no `expect` is a warning, not an error, so a draft can be looked at before the
ledger exists; a published figure should have none.

### Outputs and exit codes

`render` writes into the article folder's `img/` (or `--out`): `<id>.svg` (article preset, theme-aware), `<id>-feed.svg`
(the phone variant), `<id>-table.md` (the table twin, with the derived items; plain provenance words, for readers),
`values.md` (every printed value: text, raw value, statistic or formula, n, per-row values, row labels, source,
provenance, expect result; each figure's alt text; the strict upper-case tags, for the fact-checker) and `sources.json` (sha256 of spec, inputs and outputs, the inputs' git state, the tool rev). With `--png`:
`<id>-feed-1080x1080.png` / `<id>-feed-1080x1350.png` for each feed variant at its preset target, and `<id>-2x.png`
for the article SVG when the figure sets `"article_png": true`; the svg2png records go to `sources.json["png"]`.

| exit | meaning |
|---|---|
| 0 | ok |
| 1 | an I/O error while writing (the render is staged: the output dir is untouched unless the final move failed, and the message says which) |
| 2 | spec error or refused input |
| 3 | `--png`: a rasteriser prerequisite is missing (checked before anything is computed or written) |
| 4 | `--png`: a rasterisation or PNG check failed |
| 5 | an `expect` value does not match |
| 6 | layout: a text does not fit its preset, overlaps another, or sits on a reference/marker line |

Nothing is written on a non-zero exit: every file (with `--png` every PNG too) is staged under
`bench/core/tmp/figures-stage-*` and moved into the output dir only when everything passed; the stage dir is always
removed. Files an earlier render wrote that this one does not (a dropped feed, a renamed figure, the PNGs of an earlier
`--png` run; found by the old `sources.json` and the figure ids) are removed, and the render names them. `render
--only` needs `--out`, since `values.md` and `sources.json` describe the rendered figures only.

### The loop: check → render → look → fact-check

1. **check** — `figures.py check --spec …` until it exits 0 with no `no expect` warnings: every printed value and
   derived label matches the article's text and ledger.
2. **render** — `figures.py render --spec … --png`.
3. **look** — open every PNG at phone width (a 390 px-wide downscale is a fair stand-in: article figures at 640 px
   shrink to 61 %, so their 14 px text reads as about 8.5 px; feed images at 540 px shrink to 72 %). Look for cut-off
   text, labels on top of marks, a compressed plot, empty space on the feed canvas, and a title that reads differently
   from the chart. The tool catches overflow and overlaps; it cannot judge whether the figure says the right thing.
4. **fact-check** — the fact-checker reads `values.md` and `sources.json`, not the picture: every number printed in
   the figure appears there with its rows, statistic or formula, provenance and expect result. Title, subtitle and
   footer numbers are written text, not computed: they go in the article's ledger like any other sentence.

**Tests:** `python3 bench/core/test_figures.py` (spec validation, committed-only inputs, every statistic, each form
and each derived series, expect mismatches including a derived ratio and a crossing, layout errors, byte-stable
renders, `lines` on log and linear x with a hand-computed power-law fit, `project_to` and `line_crossing`, `--png`
prerequisite and render failures that leave no output, an end-to-end `--png` render, and the source objects: derived
keys, series where/metric/scale, glob and whole-file JSON with per-file hashes, a deleted committed glob match,
cross-file cells and `pool_files`, the `dot_strip` interval (negative scale, outside warning, bad text), and report
tables with `melt`, their declared provenance and the parser's fences, comments and pipe-less tables, including
every refusal) and
`python3 bench/core/test_svgkit.py`. The end-to-end browser test is skipped only with `FIGURES_NO_BROWSER=1`.
Scratch goes to `bench/core/tmp/unit-figures/`.
