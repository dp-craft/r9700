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
