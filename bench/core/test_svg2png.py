#!/usr/bin/env python3
"""Tests for svg2png.py. Scratch lives under bench/core/tmp/unit-svg2png/, never /tmp.

The browser tests (end-to-end Chrome renders) need google-chrome, fc-match + Noto Sans and PIL; when one is missing
they FAIL with svg2png's own prerequisite message. FIGURES_NO_BROWSER=1 skips them (and says so)."""
import io
import json
import os
import shutil
import struct
import subprocess
import sys
import unittest
import zlib
from contextlib import redirect_stderr, redirect_stdout

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import svg2png as S  # noqa: E402

TOOL = os.path.join(HERE, "svg2png.py")
SCRATCH = os.path.join(HERE, "tmp", "unit-svg2png")
NO_BROWSER = os.environ.get("FIGURES_NO_BROWSER") == "1"
LIGHT, DARK, MARK = "#fcfcfb", "#1a1a19", "#e34948"
RGB = {LIGHT: (0xfc, 0xfc, 0xfb), DARK: (0x1a, 0x1a, 0x19), MARK: (0xe3, 0x49, 0x48)}


def scratch(*parts):
    p = os.path.join(SCRATCH, *parts)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    return p


def png_bytes(w, h, ctype=2):
    """A minimal valid PNG (stdlib only): one filter byte + zero pixels per row."""
    def chunk(kind, data):
        return struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data) & 0xffffffff)
    bpp = {0: 1, 2: 3, 4: 2, 6: 4}[ctype]
    raw = b"".join(b"\x00" + b"\x00" * (w * bpp) for _ in range(h))
    return (S.PNG_SIG + chunk(b"IHDR", struct.pack(">IIBBBBB", w, h, 8, ctype, 0, 0, 0))
            + chunk(b"IDAT", zlib.compress(raw)) + chunk(b"IEND", b""))


def pil_png(name, w, h, colour=LIGHT, mode="RGB", dot=None):
    from PIL import Image
    path = scratch("pil", name)
    fill = RGB[colour] + ((255,) if mode == "RGBA" else ())
    im = Image.new(mode, (w, h), fill)
    if dot:
        x, y = dot
        im.putpixel((x, y), RGB[MARK] + ((255,) if mode == "RGBA" else ()))
    im.save(path)
    return path


def svg_file(name, w, h, dark_block=False, marker=True):
    """A test chart: surface rect + a 16x8 marker flush with the bottom edge (y = h-8 .. h)."""
    css = f":root{{--surface:{LIGHT};--mark:{MARK}}}"
    if dark_block:
        css += f"@media (prefers-color-scheme:dark){{:root{{--surface:{DARK}}}}}"
    mk = f'<rect x="{w // 2 - 8}" y="{h - 8}" width="16" height="8" fill="var(--mark)"/>' if marker else ""
    body = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}">'
            f'<style>{css}</style><rect width="{w}" height="{h}" fill="var(--surface)"/>{mk}</svg>\n')
    path = scratch("svg", name)
    with open(path, "w") as f:
        f.write(body)
    return path


def fake_bin(name, script):
    path = scratch("bin", name)
    with open(path, "w") as f:
        f.write("#!/bin/sh\n" + script + "\n")
    os.chmod(path, 0o755)
    return path


def run_cli(args, env):
    return subprocess.run([sys.executable, TOOL] + args, capture_output=True, text=True, env=env, timeout=120)


class TestIhdr(unittest.TestCase):
    def test_rgb(self):
        self.assertEqual(S.parse_ihdr(png_bytes(1080, 1350)), (1080, 1350, 8, 2))

    def test_rgba(self):
        self.assertEqual(S.parse_ihdr(png_bytes(4, 3, ctype=6))[3], 6)

    def test_not_png(self):
        with self.assertRaises(S.RenderError):
            S.parse_ihdr(b"GIF89a" + b"\x00" * 40)


class TestCheckPng(unittest.TestCase):
    def test_ok_returns_surface(self):
        p = pil_png("ok.png", 200, 100)
        self.assertEqual(S.check_png(p, 200, 100), RGB[LIGHT])

    def test_size(self):
        p = pil_png("size.png", 200, 100)
        with self.assertRaisesRegex(S.RenderError, r"size check failed: got 200x100, expected 1080x1350"):
            S.check_png(p, 1080, 1350)

    def test_alpha(self):
        p = pil_png("alpha.png", 200, 100, mode="RGBA")
        with self.assertRaisesRegex(S.RenderError, r"opaque check failed: PNG colour type 6 \(RGBA\)"):
            S.check_png(p, 200, 100)

    def test_bytes(self):
        p = pil_png("bytes.png", 200, 100)
        n = os.path.getsize(p)
        with self.assertRaisesRegex(S.RenderError, rf"bytes check failed: {n} bytes, limit 10"):
            S.check_png(p, 200, 100, max_bytes=10)
        self.assertEqual(S.MAX_BYTES, 5_000_000)

    def test_margin_names_band_and_values(self):
        p = pil_png("margin.png", 200, 100, dot=(100, 95))
        with self.assertRaisesRegex(S.RenderError, r"margin check failed \(40 px edge band, surface #fcfcfb\): "
                                                   r"bottom band has #e34948 at \(100,95\)"):
            S.check_png(p, 200, 100)
        self.assertEqual(S.check_png(p, 200, 100, margin=0), RGB[LIGHT])
        self.assertEqual(S.check_png(p, 200, 100, margin=4), RGB[LIGHT])   # dot is 5 px from the edge

    def test_margin_against_given_surface(self):
        p = pil_png("surface.png", 200, 100)
        with self.assertRaisesRegex(S.RenderError, r"surface #1a1a19\): top band has #fcfcfb at \(0,0\)"):
            S.check_png(p, 200, 100, surface=RGB[DARK])


class TestSizePlan(unittest.TestCase):
    def test_svg_size(self):
        self.assertEqual(S.svg_size(svg_file("a.svg", 540, 675)), (540.0, 675.0))
        p = scratch("svg", "vb.svg")
        with open(p, "w") as f:
            f.write('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 720 370"/>')
        self.assertEqual(S.svg_size(p), (720.0, 370.0))
        with open(p, "w") as f:
            f.write('<svg xmlns="http://www.w3.org/2000/svg" width="100%" height="50%"/>')
        with self.assertRaisesRegex(S.InputError, "plain px numbers"):
            S.svg_size(p)
        with open(p, "w") as f:
            f.write("<svg")
        with self.assertRaisesRegex(S.InputError, "cannot read SVG"):
            S.svg_size(p)

    def test_targets(self):
        self.assertEqual(S.plan_size((540, 675), target="1080x1350"), (540, 675, 2.0, 1080, 1350))
        self.assertEqual(S.plan_size((540, 540), target="1080x1080"), (540, 540, 2.0, 1080, 1080))
        self.assertEqual(S.plan_size((720, 370)), (720, 370, 2.0, 1440, 740))
        self.assertEqual(S.plan_size((720, 370), scale=1.5), (720, 370, 1.5, 1080, 555))
        with self.assertRaisesRegex(S.InputError, "aspect differs"):
            S.plan_size((720, 370), target="1080x1350")
        with self.assertRaisesRegex(S.InputError, "contradicts"):
            S.plan_size((540, 675), scale=3, target="1080x1350")
        with self.assertRaisesRegex(S.InputError, "not whole px"):
            S.plan_size((540.5, 675))


class TestPrereqMessages(unittest.TestCase):
    """PATH and CHROME emptied / faked: one stderr line naming the program and the install command, exit 3."""

    def env(self, path="", chrome=""):
        e = {k: v for k, v in os.environ.items() if k not in ("PATH", "CHROME")}
        e["PATH"], e["CHROME"] = path, chrome
        return e

    def assert_one_line(self, p, *needles):
        self.assertEqual(p.returncode, 3, p.stderr)
        lines = [ln for ln in p.stderr.splitlines() if ln.strip()]
        self.assertEqual(len(lines), 1, p.stderr)
        for n in needles:
            self.assertIn(n, lines[0])

    def test_no_chrome(self):
        p = run_cli(["--check-prereqs"], self.env())
        self.assert_one_line(p, "svg2png: google-chrome not found (looked for $CHROME, google-chrome-stable, "
                                "google-chrome)", "install as root: apt-get install google-chrome-stable",
                             "docs/guides/figures.md#prerequisites")

    def test_no_chrome_on_render_writes_nothing(self):
        svg = svg_file("noprereq.svg", 540, 675)
        out = scratch("noprereq", "out.png")
        if os.path.exists(out):
            os.unlink(out)
        p = run_cli([svg, "--out", out], self.env())
        self.assert_one_line(p, "google-chrome not found")
        self.assertFalse(os.path.exists(out))

    def test_chrome_override_not_executable(self):
        p = run_cli(["--check-prereqs"], self.env(chrome=scratch("bin", "missing-chrome")))
        self.assert_one_line(p, "is not an executable file", "apt-get install google-chrome-stable")

    def test_chromium_and_firefox_refused(self):
        for name in ("chromium", "firefox"):
            fake = fake_bin(name, 'echo "Chromium 1.0"')
            p = run_cli(["--check-prereqs"], self.env(chrome=fake))
            self.assert_one_line(p, "is not Google Chrome", "apt-get install google-chrome-stable")

    def test_no_fc_match(self):
        chrome = fake_bin("google-chrome", 'echo "Google Chrome 1.0"')
        p = run_cli(["--check-prereqs"], self.env(chrome=chrome))
        self.assert_one_line(p, "svg2png: fc-match not found — install as root: apt-get install fontconfig")

    def test_font_missing(self):
        chrome = fake_bin("google-chrome", 'echo "Google Chrome 1.0"')
        fake_bin("fc-match", 'echo "DejaVu Sans"')
        p = run_cli(["--check-prereqs"], self.env(path=os.path.dirname(chrome), chrome=chrome))
        self.assert_one_line(p, 'svg2png: font "Noto Sans" missing (fc-match gave "DejaVu Sans") — install as '
                                "root: apt-get install fonts-noto-core")

    def test_pil_missing(self):
        chrome = fake_bin("google-chrome", 'echo "Google Chrome 1.0"')
        fake_bin("fc-match", 'echo "Noto Sans"')
        env = self.env(path=os.path.dirname(chrome), chrome=chrome)
        saved = {k: sys.modules.get(k) for k in ("PIL", "PIL.Image")}
        sys.modules["PIL"] = None          # makes `import PIL` raise ImportError
        try:
            with self.assertRaises(S.PrereqError) as cm:
                S.check_prereqs(env)
        finally:
            for k, v in saved.items():
                if v is None:
                    sys.modules.pop(k, None)
                else:
                    sys.modules[k] = v
        self.assertEqual(str(cm.exception), "svg2png: Python package PIL not importable — install as root: "
                                            "apt-get install python3-pil")

    def test_help_epilog(self):
        p = subprocess.run([sys.executable, TOOL, "--help"], capture_output=True, text=True, timeout=30)
        self.assertEqual(p.returncode, 0)
        flat = " ".join(p.stdout.split())
        self.assertIn("Prerequisites: google-chrome-stable", flat)
        self.assertIn("docs/guides/figures.md#prerequisites", flat)


class TestRenderFailures(unittest.TestCase):
    """Chrome failing (faked): exit 4 messages, nothing written at --out."""

    def found(self, chrome):
        return {"chrome": chrome, "chrome_version": "fake", "font": "Noto Sans", "font_file": "", "font_system_ui": "",
                "fontconfig": "", "pil": ""}

    def test_chrome_exit_nonzero(self):
        chrome = fake_bin("chrome-fails", 'echo "noise" >&2; echo "boom: GPU process died" >&2; exit 7')
        out = scratch("fail", "a.png")
        with self.assertRaisesRegex(S.RenderError, r"chrome exited 7 for .*a\.svg: boom: GPU process died"):
            S.render(svg_file("a.svg", 540, 675), out=out, prereqs=self.found(chrome))
        self.assertFalse(os.path.exists(out))

    def test_chrome_writes_nothing(self):
        chrome = fake_bin("chrome-silent", "exit 0")
        with self.assertRaisesRegex(S.RenderError, r"chrome wrote no file for .*a\.svg"):
            S.render(svg_file("a.svg", 540, 675), out=scratch("fail", "b.png"), prereqs=self.found(chrome))

    def test_cli_exit_code_4(self):
        chrome = fake_bin("chrome-fails-render", 'case "$1" in --version) echo "Google Chrome 1.0"; exit 0;; esac\n'
                                                 'echo "boom" >&2; exit 7')
        stderr = io.StringIO()
        saved = os.environ.get("CHROME")
        os.environ["CHROME"] = chrome
        try:
            if NO_BROWSER:
                self.skipTest("needs the real fc-match/PIL prerequisites")
            with redirect_stderr(stderr), redirect_stdout(io.StringIO()):
                rc = S.main([svg_file("a.svg", 540, 675), "--out", scratch("fail", "c.png")])
        finally:
            if saved is None:
                os.environ.pop("CHROME", None)
            else:
                os.environ["CHROME"] = saved
        self.assertEqual(rc, 4)
        self.assertIn("chrome exited 7", stderr.getvalue())


@unittest.skipIf(NO_BROWSER, "browser tests disabled by FIGURES_NO_BROWSER=1")
class TestBrowserSmoke(unittest.TestCase):
    """End-to-end: real headless Chrome renders."""

    @classmethod
    def setUpClass(cls):
        try:
            cls.found = S.check_prereqs()
        except S.PrereqError as e:
            raise AssertionError(str(e))

    def render(self, svg, name, **kw):
        out = scratch("render", name)
        for p in (out, out + ".json"):
            if os.path.exists(p):
                os.unlink(p)
        rec = S.render(svg, out=out, prereqs=self.found, **kw)
        return out, rec

    def pixel(self, path, xy):
        from PIL import Image
        with Image.open(path) as im:
            return im.convert("RGB").getpixel(xy)

    def test_feed_4x5_exact_no_crop(self):
        svg = svg_file("feed45.svg", 540, 675)
        out, rec = self.render(svg, "feed45.png", target="1080x1350", margin=0)
        w, h, depth, ctype = S.parse_ihdr(open(out, "rb").read(33))
        self.assertEqual((w, h, ctype), (1080, 1350, 2))
        self.assertEqual(self.pixel(out, (0, 0)), RGB[LIGHT])
        self.assertEqual(self.pixel(out, (1079, 1349)), RGB[LIGHT])
        self.assertEqual(self.pixel(out, (540, 1349)), RGB[MARK])      # marker flush with the bottom edge survived
        self.assertEqual(self.pixel(out, (540, 1334)), RGB[MARK])      # ... and is the full 8 px (16 physical) tall
        self.assertEqual(self.pixel(out, (540, 1333)), RGB[LIGHT])
        side = json.load(open(out + ".json"))
        self.assertEqual(side["png_size"], [1080, 1350])
        self.assertEqual(side["scale"], 2.0)
        self.assertEqual(side["theme"], "light")
        self.assertEqual(side["png_sha256"], S._sha(out))
        self.assertEqual(side["svg_sha256"], S._sha(svg))
        self.assertEqual(rec["chrome_version"], self.found["chrome_version"])
        leftovers = [n for n in os.listdir(os.path.join(HERE, "tmp")) if n.startswith(("chrome-profile-", "svg2png-1",
                                                                                       "svg2png-2", "svg2png-3"))]
        self.assertEqual(leftovers, [], "scratch profile / screenshot not cleaned up")

    def test_margin_check_catches_edge_marker(self):
        svg = svg_file("feed45.svg", 540, 675)
        out = scratch("render", "feed45-margin.png")
        if os.path.exists(out):
            os.unlink(out)
        with self.assertRaisesRegex(S.RenderError, r"margin check failed .*bottom band has #e34948"):
            S.render(svg, out=out, target="1080x1350", prereqs=self.found)
        self.assertFalse(os.path.exists(out), "a rejected render must not land at --out")
        self.assertTrue(os.path.exists(os.path.join(HERE, "tmp", "svg2png-rejected", "feed45-margin.png")))

    def test_feed_1x1_default_margin_passes(self):
        svg = svg_file("feed11.svg", 540, 540, marker=False)
        out, rec = self.render(svg, "feed11.png", target="1080x1080", preview=True)
        self.assertEqual(S.parse_ihdr(open(out, "rb").read(33))[:2], (1080, 1080))
        self.assertEqual(rec["surface"], LIGHT)
        from PIL import Image
        with Image.open(rec["preview"]) as im:
            self.assertEqual(im.size, (400, 400))

    def test_dark_theme(self):
        svg = svg_file("themed.svg", 540, 675, dark_block=True)
        out, rec = self.render(svg, "themed-dark.png", target="1080x1350", theme="dark", margin=0)
        self.assertEqual(self.pixel(out, (0, 0)), RGB[DARK])
        self.assertEqual(rec["surface"], DARK)
        out, rec = self.render(svg, "themed-light.png", target="1080x1350", theme="light", margin=0)
        self.assertEqual(self.pixel(out, (0, 0)), RGB[LIGHT])

    def test_light_only_svg_stays_light_in_dark(self):
        svg = svg_file("feed45.svg", 540, 675)
        out, _ = self.render(svg, "lightonly-dark.png", target="1080x1350", theme="dark", margin=0)
        self.assertEqual(self.pixel(out, (0, 0)), RGB[LIGHT])

    def test_cli_success(self):
        svg = svg_file("cli.svg", 360, 200, marker=False)
        out = scratch("render", "cli.png")
        p = subprocess.run([sys.executable, TOOL, svg, "--out", out, "--scale", "3"], capture_output=True,
                           text=True, timeout=120)
        self.assertEqual(p.returncode, 0, p.stderr)
        self.assertIn("1080x600 RGB", p.stdout)
        self.assertEqual(S.parse_ihdr(open(out, "rb").read(33))[:2], (1080, 600))


def setUpModule():
    shutil.rmtree(SCRATCH, ignore_errors=True)
    os.makedirs(SCRATCH)
    if NO_BROWSER:
        print("SKIPPED: browser tests disabled by FIGURES_NO_BROWSER=1", file=sys.stderr)


if __name__ == "__main__":
    unittest.main()
