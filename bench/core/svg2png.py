#!/usr/bin/env python3
"""svg2png.py — rasterise one SVG chart to an exact-size, opaque PNG with headless Google Chrome.

    python3 bench/core/svg2png.py IN.svg [--out PNG] [--scale 2 | --target 1080x1350|1080x1080]
                                  [--theme light|dark] [--margin 40] [--surface '#rrggbb'] [--preview]
    python3 bench/core/svg2png.py --check-prereqs

The Chrome window is sized from the SVG's own width/height (a window smaller than the SVG crops WITHOUT a
warning), the output is PNG = SVG size x scale, and the result is checked before it is written to --out:
  size     exactly round(width*scale) x round(height*scale) pixels (or the --target preset)
  opaque   PNG colour type RGB (2) or grey (0), no alpha channel (IHDR, stdlib)
  bytes    file <= 5,000,000 bytes
  margin   the outer --margin physical px (default 40; 0 = off) all equal the surface colour (--surface, else the
           top-left pixel): catches content that overflows or touches the edge, i.e. a silent crop
A rejected render is kept under bench/core/tmp/svg2png-rejected/ for a look, never at --out.
A sidecar <out>.json records the Chrome version, the fonts fc-match resolves, scale, theme and the sha256 of the
SVG and the PNG (iron rule 2). `render()` returns the same record for callers that keep their own sources.json.

Theme: --theme light|dark forces `prefers-color-scheme` (--blink-settings=preferredColorScheme=1|0). A light-only SVG
(no dark @media block) renders light either way.

Exit codes: 0 ok · 2 bad input (unreadable SVG, no usable width/height, --scale/--target conflict) · 3 a prerequisite
is missing (one stderr line naming it and the install command; no fallback to another browser, font or rasteriser)
· 4 the render failed or a check failed (the line names the check and both values).

Prerequisites: google-chrome (deb; never snap chromium or firefox; CHROME=/path is the only override), fontconfig with
fonts-noto-core ("Noto Sans" must resolve to Noto Sans), python3-pil. Importable: check_prereqs(), render(),
parse_ihdr(), check_png(). Chrome's throwaway profile and all scratch live under bench/core/tmp/ (never /tmp).
"""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import time
import xml.etree.ElementTree as ET
from pathlib import Path

HERE = Path(__file__).resolve().parent
SCRATCH = HERE / "tmp"                                 # ignored (tmp/ anywhere), iron rule 19
GUIDE = "docs/guides/figures.md#prerequisites"
CHROME_NAMES = ("google-chrome-stable", "google-chrome")
FONT = "Noto Sans"
MAX_BYTES = 5_000_000
TARGETS = {"1080x1350": (1080, 1350), "1080x1080": (1080, 1080)}
PNG_SIG = b"\x89PNG\r\n\x1a\n"
PREVIEW_W = 400
PREREQ_LINE = ("Prerequisites: google-chrome-stable (deb, not snap), fontconfig + fonts-noto-core (\"Noto Sans\"), "
               "python3-pil — install as root: apt-get install fontconfig fonts-noto-core python3-pil "
               f"google-chrome-stable (Chrome apt repo setup: {GUIDE}). Verify: svg2png.py --check-prereqs")


class InputError(Exception):
    """Bad input (exit 2)."""


class PrereqError(Exception):
    """A prerequisite is missing (exit 3). str() is the full one-line message, prefix included."""


class RenderError(Exception):
    """Chrome failed or a post-render check failed (exit 4). str() is the full one-line message."""


# ============================================================ prerequisites
def _run(cmd, timeout=30):
    p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
    return p.returncode, (p.stdout or "").strip(), (p.stderr or "").strip()


def find_chrome(env=None):
    """Absolute path of the Chrome binary: $CHROME if set, else google-chrome-stable, else google-chrome on PATH.
    Never chromium (snap) or firefox."""
    env = os.environ if env is None else env
    override = env.get("CHROME", "")
    if override:
        if not (os.path.isfile(override) and os.access(override, os.X_OK)):
            raise PrereqError(f"svg2png: CHROME={override} is not an executable file — point CHROME at google-chrome "
                              f"or unset it; install as root: apt-get install google-chrome-stable "
                              f"(repo setup: {GUIDE})")
        real = os.path.realpath(override)
        low = os.path.basename(real).lower()
        if real.startswith("/snap/") or "firefox" in low or "chromium" in low:
            raise PrereqError(f"svg2png: CHROME={override} resolves to {real}, which is not Google Chrome (snap "
                              f"chromium and firefox are never used) — install as root: apt-get install "
                              f"google-chrome-stable (repo setup: {GUIDE})")
        return override
    path = env.get("PATH", "")
    for name in CHROME_NAMES:
        hit = shutil.which(name, path=path)
        if hit:
            return hit
    raise PrereqError("svg2png: google-chrome not found (looked for $CHROME, google-chrome-stable, google-chrome) — "
                      f"install as root: apt-get install google-chrome-stable (repo setup: {GUIDE})")


def check_prereqs(env=None):
    """Check Chrome, fc-match + Noto Sans and PIL. Returns the versions found as a dict; raises PrereqError with the
    one-line message for the FIRST missing item. Other tools call this before writing any file."""
    env = os.environ if env is None else env
    found = {}
    chrome = find_chrome(env)
    try:
        rc, out, err = _run([chrome, "--version"])
    except (OSError, subprocess.TimeoutExpired) as e:
        raise PrereqError(f"svg2png: {chrome} --version failed ({e}) — reinstall as root: apt-get install "
                          f"google-chrome-stable (repo setup: {GUIDE})")
    if rc != 0 or not out:
        raise PrereqError(f"svg2png: {chrome} --version failed (exit {rc}: {(err or out)[-200:]}) — reinstall as "
                          f"root: apt-get install google-chrome-stable (repo setup: {GUIDE})")
    found["chrome"] = chrome
    found["chrome_version"] = out.splitlines()[-1].strip()

    fc = shutil.which("fc-match", path=env.get("PATH", ""))
    if not fc:
        raise PrereqError("svg2png: fc-match not found — install as root: apt-get install fontconfig")
    rc, fam, err = _run([fc, "-f", "%{family}\n", FONT])
    family = fam.splitlines()[0].split(",")[0].strip() if fam else ""
    if rc != 0 or family != FONT:
        raise PrereqError(f'svg2png: font "{FONT}" missing (fc-match gave "{family or err[-80:]}") — install as '
                          f"root: apt-get install fonts-noto-core")
    _, ffile, _ = _run([fc, "-f", "%{file}", FONT])
    _, sysui, _ = _run([fc, "-f", "%{family}", "system-ui"])
    rc, vout, verr = _run([fc, "--version"])
    found["fontconfig"] = (verr or vout).splitlines()[0].strip() if (verr or vout) else "unknown"
    found["font"] = FONT
    found["font_file"] = ffile
    found["font_system_ui"] = sysui.split(",")[0].strip()

    try:
        import PIL
        import PIL.Image  # noqa: F401
    except ImportError:
        raise PrereqError("svg2png: Python package PIL not importable — install as root: apt-get install python3-pil")
    found["pil"] = getattr(PIL, "__version__", "unknown")
    return found


# ============================================================ SVG size
_LEN = re.compile(r"^\s*([0-9]*\.?[0-9]+)\s*(px)?\s*$")


def svg_size(path):
    """Logical (width, height) in CSS px from the root <svg> width/height, else from its viewBox."""
    try:
        root = ET.parse(path).getroot()
    except (OSError, ET.ParseError) as e:
        raise InputError(f"svg2png: cannot read SVG {path}: {e}")
    if not root.tag.endswith("svg"):
        raise InputError(f"svg2png: {path}: root element is <{root.tag}>, not <svg>")
    w, h = root.get("width"), root.get("height")
    if w is not None and h is not None:
        mw, mh = _LEN.match(w), _LEN.match(h)
        if not (mw and mh):
            raise InputError(f"svg2png: {path}: width/height {w!r}/{h!r} must be plain px numbers")
        size = float(mw.group(1)), float(mh.group(1))
    else:
        vb = (root.get("viewBox") or "").replace(",", " ").split()
        if len(vb) != 4:
            raise InputError(f"svg2png: {path}: no width/height and no usable viewBox")
        size = float(vb[2]), float(vb[3])
    if size[0] <= 0 or size[1] <= 0:
        raise InputError(f"svg2png: {path}: non-positive size {size}")
    return size


def plan_size(svg_wh, scale=None, target=None):
    """(window_w, window_h, scale, out_w, out_h). With a target the scale is derived from it and the SVG's aspect
    must match; an explicit scale that disagrees is an InputError."""
    sw, sh = svg_wh
    win_w, win_h = int(round(sw)), int(round(sh))
    if abs(win_w - sw) > 1e-6 or abs(win_h - sh) > 1e-6:
        raise InputError(f"svg2png: SVG size {sw}x{sh} is not whole px; the window would crop or pad it")
    if target:
        tw, th = TARGETS[target] if isinstance(target, str) else target
        s = tw / sw
        if abs(th / sh - s) > 1e-9:
            raise InputError(f"svg2png: SVG {win_w}x{win_h} cannot fill target {tw}x{th} (aspect differs; "
                             f"a feed SVG is 540x675 or 540x540)")
        if scale is not None and abs(scale - s) > 1e-9:
            raise InputError(f"svg2png: --scale {scale} contradicts --target {tw}x{th} (needs scale {s:g})")
        return win_w, win_h, s, tw, th
    s = 2.0 if scale is None else float(scale)
    if s <= 0:
        raise InputError(f"svg2png: scale must be > 0, got {s}")
    return win_w, win_h, s, int(round(sw * s)), int(round(sh * s))


# ============================================================ PNG checks
def parse_ihdr(raw):
    """(width, height, bit_depth, colour_type) from PNG bytes (stdlib)."""
    if len(raw) < 33 or raw[:8] != PNG_SIG or raw[12:16] != b"IHDR":
        raise RenderError("svg2png: not a PNG (bad signature or no IHDR)")
    w = int.from_bytes(raw[16:20], "big")
    h = int.from_bytes(raw[20:24], "big")
    return w, h, raw[24], raw[25]


COLOUR_TYPES = {0: "grey", 2: "RGB", 3: "palette", 4: "grey+alpha", 6: "RGBA"}


def _hex(px):
    return "#" + "".join(f"{c:02x}" for c in px[:3])


def _parse_hex(s):
    m = re.fullmatch(r"#?([0-9a-fA-F]{6})", s or "")
    if not m:
        raise InputError(f"svg2png: --surface must be #rrggbb, got {s!r}")
    v = m.group(1)
    return tuple(int(v[i:i + 2], 16) for i in (0, 2, 4))


def check_png(path, want_w, want_h, margin=40, surface=None, max_bytes=MAX_BYTES):
    """Run the four checks on a PNG file. Returns the surface colour (r, g, b); raises RenderError naming the check
    and both values."""
    raw = Path(path).read_bytes()
    w, h, depth, ctype = parse_ihdr(raw)
    if (w, h) != (want_w, want_h):
        raise RenderError(f"svg2png: size check failed: got {w}x{h}, expected {want_w}x{want_h}")
    if ctype not in (0, 2):
        raise RenderError(f"svg2png: opaque check failed: PNG colour type {ctype} "
                          f"({COLOUR_TYPES.get(ctype, '?')}), expected 2 (RGB, no alpha)")
    if len(raw) > max_bytes:
        raise RenderError(f"svg2png: bytes check failed: {len(raw)} bytes, limit {max_bytes}")
    from PIL import Image
    with Image.open(path) as im:
        im = im.convert("RGB")
        surf = tuple(surface) if surface else im.getpixel((0, 0))
        if margin and margin > 0:
            m = min(margin, w // 2, h // 2)
            bands = (("top", (0, 0, w, m)), ("bottom", (0, h - m, w, h)),
                     ("left", (0, 0, m, h)), ("right", (w - m, 0, w, h)))
            bad = []
            for name, box in bands:
                region = im.crop(box)
                if all(lo == hi == s for (lo, hi), s in zip(region.getextrema(), surf)):
                    continue
                px = region.load()
                hit = next(((x, y) for y in range(region.height) for x in range(region.width)
                            if px[x, y] != surf), (0, 0))
                bad.append(f"{name} band has {_hex(px[hit])} at ({box[0] + hit[0]},{box[1] + hit[1]})")
            if bad:
                raise RenderError(f"svg2png: margin check failed ({m} px edge band, surface {_hex(surf)}): "
                                  f"{'; '.join(bad)} — content touches or overflows the edge (--margin 0 disables)")
    return surf


# ============================================================ render
def _sha(path):
    return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def render(svg, out=None, scale=None, target=None, theme="light", margin=40, surface=None, preview=False,
           sidecar=True, prereqs=None, timeout=60):
    """Rasterise `svg` to `out` (default: next to the SVG, .png). Returns the provenance record (also written to
    <out>.json when sidecar=True). Raises InputError / PrereqError / RenderError."""
    if theme not in ("light", "dark"):
        raise InputError(f"svg2png: theme must be light or dark, got {theme!r}")
    found = prereqs or check_prereqs()
    svg = Path(svg).resolve()
    if not svg.is_file():
        raise InputError(f"svg2png: no such SVG: {svg}")
    out = Path(out).resolve() if out else svg.with_suffix(".png")
    surf = _parse_hex(surface) if isinstance(surface, str) else surface
    win_w, win_h, s, out_w, out_h = plan_size(svg_size(svg), scale, target)

    SCRATCH.mkdir(parents=True, exist_ok=True)
    tag = f"{os.getpid()}-{time.time_ns()}"
    profile = SCRATCH / f"chrome-profile-{tag}"
    shot = SCRATCH / f"svg2png-{tag}.png"
    cmd = [found["chrome"], "--headless=new", "--disable-gpu", "--hide-scrollbars", "--no-first-run",
           "--no-default-browser-check", f"--user-data-dir={profile}",
           f"--force-device-scale-factor={s:g}", f"--window-size={win_w},{win_h}",
           f"--blink-settings=preferredColorScheme={1 if theme == 'light' else 0}",
           f"--screenshot={shot}", svg.as_uri()]
    try:
        try:
            p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout)
        except subprocess.TimeoutExpired:
            raise RenderError(f"svg2png: chrome timed out after {timeout} s for {svg}")
        except OSError as e:
            raise RenderError(f"svg2png: chrome could not start for {svg}: {e}")
        tail = next((ln for ln in reversed((p.stderr or "").splitlines()) if ln.strip()), "(no stderr)")
        if p.returncode != 0:
            raise RenderError(f"svg2png: chrome exited {p.returncode} for {svg}: {tail}")
        if not shot.is_file() or shot.stat().st_size == 0:
            raise RenderError(f"svg2png: chrome wrote no file for {svg}: {tail}")
        try:
            surf = check_png(shot, out_w, out_h, margin=margin, surface=surf)
        except RenderError as e:
            keep = SCRATCH / "svg2png-rejected" / out.name
            keep.parent.mkdir(parents=True, exist_ok=True)
            shutil.move(str(shot), keep)
            raise RenderError(f"{e} [{svg.name}; rejected render kept at {keep}]")
        out.parent.mkdir(parents=True, exist_ok=True)
        shutil.move(str(shot), out)
    finally:
        shutil.rmtree(profile, ignore_errors=True)
        if shot.exists():
            shot.unlink()

    record = {
        "tool": "bench/core/svg2png.py", "svg": str(svg), "png": str(out),
        "svg_sha256": _sha(svg), "png_sha256": _sha(out), "png_bytes": out.stat().st_size,
        "svg_size": [win_w, win_h], "png_size": [out_w, out_h], "scale": s, "target": target, "theme": theme,
        "margin_px": margin, "surface": _hex(surf),
        "chrome": found["chrome"], "chrome_version": found["chrome_version"],
        "font": found["font"], "font_file": found["font_file"], "font_system_ui": found["font_system_ui"],
        "fontconfig": found["fontconfig"], "pil": found["pil"],
    }
    if preview:
        from PIL import Image
        pv = out.with_name(out.stem + "-preview.png")
        with Image.open(out) as im:
            ph = max(1, round(im.height * PREVIEW_W / im.width))
            im.convert("RGB").resize((PREVIEW_W, ph), Image.LANCZOS).save(pv)
        record["preview"] = str(pv)
    if sidecar:
        Path(str(out) + ".json").write_text(json.dumps(record, indent=1) + "\n")
    return record


# ============================================================ CLI
def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.split("\n\n")[0], epilog=PREREQ_LINE,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("svg", nargs="?", help="input SVG (needs px width/height or a viewBox)")
    ap.add_argument("--out", help="output PNG (default: the SVG path with .png)")
    g = ap.add_mutually_exclusive_group()
    g.add_argument("--scale", type=float, help="device scale factor (default 2: article export)")
    g.add_argument("--target", choices=sorted(TARGETS), help="feed preset: exact output size, scale derived from "
                   "the SVG (540x675 -> 1080x1350, 540x540 -> 1080x1080)")
    ap.add_argument("--theme", choices=("light", "dark"), default="light", help="forced prefers-color-scheme")
    ap.add_argument("--margin", type=int, default=40, help="blank edge band in physical px (default 40; 0 = off)")
    ap.add_argument("--surface", help="surface colour #rrggbb for the margin check (default: top-left pixel)")
    ap.add_argument("--preview", action="store_true", help=f"also write <out>-preview.png, {PREVIEW_W} px wide")
    ap.add_argument("--no-sidecar", action="store_true", help="do not write <out>.json")
    ap.add_argument("--check-prereqs", action="store_true", help="print the prerequisite versions found and exit")
    args = ap.parse_args(argv)
    try:
        if args.check_prereqs:
            found = check_prereqs()
            print(f"chrome:     {found['chrome']} ({found['chrome_version']})")
            print(f"fontconfig: {found['fontconfig']}")
            print(f"font:       {found['font']} -> {found['font_file']} (system-ui -> {found['font_system_ui']})")
            print(f"PIL:        {found['pil']}")
            print("svg2png: prerequisites OK")
            return 0
        if not args.svg:
            ap.error("an input SVG is required (or --check-prereqs)")
        rec = render(args.svg, out=args.out, scale=args.scale, target=args.target, theme=args.theme,
                     margin=args.margin, surface=args.surface, preview=args.preview,
                     sidecar=not args.no_sidecar)
    except InputError as e:
        print(str(e), file=sys.stderr)
        return 2
    except PrereqError as e:
        print(str(e), file=sys.stderr)
        return 3
    except RenderError as e:
        print(str(e), file=sys.stderr)
        return 4
    print(f"svg2png: {os.path.relpath(rec['png'])} {rec['png_size'][0]}x{rec['png_size'][1]} RGB "
          f"{rec['png_bytes']} B, {rec['theme']}, scale {rec['scale']:g} ({rec['chrome_version']})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
