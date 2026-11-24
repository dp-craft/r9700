#!/usr/bin/env python3
"""Tests for svgkit.py (pure functions; no files written)."""
import importlib.util
import os
import re
import sys
import unittest
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import svgkit as SK  # noqa: E402

SVG_NS = "{http://www.w3.org/2000/svg}"


def _make_charts():
    """bench/quality/make_charts.py, imported by path (its text_w is the calibration source)."""
    p = os.path.join(HERE, "..", "quality", "make_charts.py")
    spec = importlib.util.spec_from_file_location("make_charts_for_svgkit_test", p)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class TextMeasure(unittest.TestCase):
    LABELS = ["a3b-d128-f16-rb16384-t06", "un-d128-f16-rb4096", "Qwen3.5-35B Sly triton_unfused",
              "MMMWWW@@%%", "iljtfr.-_ '()", "default (EMULATION)", "110.2 tok/s", ""]

    def test_text_w_matches_make_charts_calibration(self):
        mc = _make_charts()
        for s in self.LABELS:
            for fs in (9.5, 12.5, 14, 17, 28):
                self.assertAlmostEqual(SK.text_w(s, fs), mc.text_w(s, fs), places=9, msg=(s, fs))

    def test_text_w_pinned_values(self):
        # pinned so a drift in either copy is caught even if both drift together
        self.assertAlmostEqual(SK.text_w("110.2 tok/s", 14), 14 * 1.08 * (0.6 * 8 + 0.31 * 3), places=9)  # 1,1,0,2,o,k,/,s + . space t
        self.assertAlmostEqual(SK.text_w("MW", 10), 10 * 1.08 * 1.9, places=9)
        self.assertAlmostEqual(SK.text_w("Ab", 10), 10 * 1.08 * 1.3, places=9)
        self.assertGreater(SK.text_wb("Ab", 10), SK.text_w("Ab", 10))

    def test_gutter_fits_longest_and_never_truncates(self):
        labs = ["short", "a much longer series label"]
        g = SK.gutter(labs, 14, pad=8)
        self.assertGreaterEqual(g, SK.text_w(labs[1], 14) + 8)

    def test_wrap_lines_fit_and_limits(self):
        s = "One vLLM flag: 35B-A3B MXFP4 decode 16.6 to 110.2 tok/s at 10k (Sly 1.9.1, R9700)"
        lines = SK.wrap(s, 300, 18)
        self.assertGreater(len(lines), 1)
        self.assertEqual(" ".join(lines), s)
        for ln in lines:
            self.assertLessEqual(SK.text_w(ln, 18), 300)
        with self.assertRaises(SK.LayoutError) as cm:
            SK.wrap(s, 300, 18, max_lines=1, what="title")
        self.assertIn("title", str(cm.exception))
        with self.assertRaises(SK.LayoutError):
            SK.wrap("Supercalifragilisticexpialidocious", 50, 14)


class Ticks(unittest.TestCase):
    def test_linear_ticks(self):
        self.assertEqual(SK.linear_ticks(0, 117), [0, 25, 50, 75, 100, 125])        # 117/5 = 23.4 -> 25
        self.assertEqual(SK.linear_ticks(0, 95), [0, 20, 40, 60, 80, 100])
        self.assertEqual(SK.linear_ticks(0, 110.17, 4), [0, 50, 100, 150])
        t = SK.linear_ticks(0, 16.6)
        self.assertEqual(t[0], 0)
        self.assertGreaterEqual(t[-1], 16.6)
        self.assertEqual(SK.linear_ticks(0, 1.0), [0, 0.2, 0.4, 0.6, 0.8, 1.0])
        self.assertEqual(SK.linear_ticks(0, 0)[0], 0)          # degenerate range does not crash

    def test_log_ticks(self):
        self.assertEqual(SK.log_ticks(1, 1000), [1, 10, 100, 1000])
        self.assertEqual(SK.log_ticks(2, 70), [1, 2, 5, 10, 20, 50, 100])
        self.assertEqual(SK.log_ticks(1e-4, 0.5), [1e-4, 1e-3, 1e-2, 0.1, 1.0])
        with self.assertRaises(ValueError):
            SK.log_ticks(0, 10)

    def test_fmt_tick_and_scales(self):
        self.assertEqual(SK.fmt_tick(100000), "100,000")
        self.assertEqual(SK.fmt_tick(2.5), "2.5")
        lin = SK.Linear(0, 100, 50, 250)
        self.assertEqual(lin(50), 150)
        lg = SK.Log(1, 100, 0, 200)
        self.assertAlmostEqual(lg(10), 100)


class Theme(unittest.TestCase):
    def test_feed_css_has_no_dark_block_and_pins_noto(self):
        for p in ("feed-1x1", "feed-4x5"):
            css = SK.style(p)
            self.assertNotIn("@media", css)
            self.assertNotIn("prefers-color-scheme", css)
            self.assertIn("font-family:'Noto Sans',sans-serif", css)

    def test_article_css_is_theme_aware(self):
        css = SK.style("article")
        self.assertIn("@media (prefers-color-scheme:dark)", css)
        self.assertIn("--surface:#fcfcfb", css)
        self.assertIn("--surface:#1a1a19", css)
        self.assertIn("--grey:", css)
        self.assertIn("--s1:#2a78d6", css)

    def test_colors(self):
        self.assertEqual(SK.color("grey"), "var(--grey)")
        self.assertEqual(SK.color("accent3"), "var(--s3)")
        for bad in ("accent9", "red", "accent"):
            with self.assertRaises(ValueError):
                SK.color(bad)
        with self.assertRaises(SK.LayoutError):
            SK.check_palette("feed-1x1", ["grey", "accent1", "accent2", "accent3", "accent4"])
        SK.check_palette("feed-1x1", ["grey", "accent1", "accent2", "accent3"])

    def test_presets(self):
        self.assertEqual(SK.PRESETS["article"]["width"], 640)
        self.assertEqual(min(SK.PRESETS["article"]["mins"].values()), 14)
        f = SK.PRESETS["feed-4x5"]
        self.assertEqual((f["width"], f["height"]), (540, 675))
        self.assertEqual((SK.PRESETS["feed-1x1"]["width"], SK.PRESETS["feed-1x1"]["height"]), (540, 540))
        self.assertEqual(f["mins"]["title"], 28)
        self.assertEqual(f["mins"]["footer"], 15)
        self.assertGreaterEqual(f["bar_min"], 28)
        self.assertGreaterEqual(f["margin"], 24)
        for p in SK.PRESETS.values():
            for role, size in p["sizes"].items():
                self.assertGreaterEqual(size, p["mins"][role], (p["name"], role))


class CanvasTest(unittest.TestCase):
    def test_font_below_preset_minimum_is_an_error(self):
        cv = SK.Canvas("feed-1x1")
        with self.assertRaises(SK.LayoutError) as cm:
            cv.text(100, 100, "x", "label", size=12)
        self.assertIn("minimum", str(cm.exception))
        cv2 = SK.Canvas("article")
        with self.assertRaises(SK.LayoutError):
            cv2.text(100, 100, "x", "tick", size=10.5)

    def test_oversized_label_is_a_layout_error(self):
        cv = SK.Canvas("feed-1x1")
        long = "Qwen3.5-35B-A3B MXFP4 Sly 1.9.1 triton_unfused backend arm"
        with self.assertRaises(SK.LayoutError) as cm:
            cv.text(300, 100, long, "label", "end")
        self.assertIn("short_labels", str(cm.exception))
        self.assertIn(long, str(cm.exception))
        with self.assertRaises(SK.LayoutError):
            cv.text(520, 100, "110.2 tok/s", "value")            # runs past the right margin
        with self.assertRaises(SK.LayoutError):
            cv.text(100, 535, "below", "label")                  # runs into the bottom margin

    def test_frame_title_desc_escaping_and_alt(self):
        cv = SK.Canvas("article", uid="F9")
        y = cv.header("Decode <fast> & \"slow\"", "sub")
        self.assertGreater(y, 16)
        cv.text(20, y + 20, "a<b & c>d", "label")
        svg, alt = cv.render("Alt text with <tags> & stuff")
        self.assertEqual(alt, "Alt text with <tags> & stuff")
        root = ET.fromstring(svg)
        self.assertEqual(root.get("role"), "img")
        self.assertEqual(root.get("aria-labelledby"), "F9-title F9-desc")
        self.assertEqual(root.find(SVG_NS + "title").text, "Decode <fast> & \"slow\"")
        self.assertEqual(root.find(SVG_NS + "desc").text, "Alt text with <tags> & stuff")
        txt = ["".join(t.itertext()) for t in root.iter(SVG_NS + "text")]
        self.assertIn("a<b & c>d", txt)
        self.assertEqual(SK.esc('<&>"'), "&lt;&amp;&gt;&quot;")
        with self.assertRaises(SK.LayoutError):
            SK.Canvas("article").render("")                       # alt text is required

    def test_title_more_than_two_lines_fails(self):
        cv = SK.Canvas("feed-1x1")
        with self.assertRaises(SK.LayoutError) as cm:
            cv.header("A very long takeaway title that keeps going and going well past two lines on a phone image")
        self.assertIn("title", str(cm.exception))

    def test_fixed_canvas_overflow_fails(self):
        cv = SK.Canvas("feed-1x1")
        cv.header("Short")
        with self.assertRaises(SK.LayoutError):
            cv.render("alt", content_bottom=600)
        svg, _ = SK.Canvas("feed-4x5").render("alt", content_bottom=100)
        root = ET.fromstring(svg)
        self.assertEqual((root.get("width"), root.get("height")), ("540", "675"))

    def test_marks_carry_titles(self):
        cv = SK.Canvas("article")
        cv.header("T")
        sc = SK.Linear(0, 100, 100, 600)
        y = cv.x_axis(sc, SK.linear_ticks(0, 100), 60, 200, label="decode (tok/s)")
        self.assertGreater(y, 200)
        cv.bar(100, 80, sc(50) - 100, 20, "var(--s1)", "bar tip", data={"series": "a"})
        cv.rep_dots([sc(40), sc(50), sc(60)], 90, 10, ["d1", "d2", "d3"])
        cv.ref_line(sc(80), 60, 200, "target 80")
        cv.ref_tick(sc(30), 90, 12, "floor (CLAIMED)")
        svg, _ = cv.render("alt")
        root = ET.fromstring(svg)
        kinds = {}
        for e in root.iter():
            k = e.get("data-kind")
            if k:
                kinds[k] = kinds.get(k, 0) + 1
                t = e.find(SVG_NS + "title")
                self.assertTrue(t is not None and t.text, e.attrib)
        self.assertEqual(kinds, {"bar": 1, "rep-dot": 3, "ref-line": 1, "ref-tick": 1})
        txt = " ".join("".join(t.itertext()) for t in root.iter(SVG_NS + "text"))
        for s in ("target 80", "floor (CLAIMED)", "decode (tok/s)", "100"):
            self.assertIn(s, txt)
        self.assertTrue(all(re.fullmatch(r"[\d.]+", c.get("r")) for c in root.iter(SVG_NS + "circle")))


if __name__ == "__main__":
    unittest.main()
