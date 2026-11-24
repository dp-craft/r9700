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
        self.assertEqual(root.find(f".//{SVG_NS}rect[@data-kind='bar']").get("data-provenance"), None)
        txt = " ".join("".join(t.itertext()) for t in root.iter(SVG_NS + "text"))
        for s in ("target 80", "floor (CLAIMED)", "decode (tok/s)", "100"):
            self.assertIn(s, txt)
        self.assertTrue(all(re.fullmatch(r"[\d.]+", c.get("r")) for c in root.iter(SVG_NS + "circle")))


class K4Primitives(unittest.TestCase):
    """Primitives added for the K4 forms and K5 derived marks."""

    def marks(self, svg):
        root = ET.fromstring(svg)
        out = {}
        for e in root.iter():
            k = e.get("data-kind")
            if k:
                t = e.find(SVG_NS + "title")
                self.assertTrue(t is not None and t.text, e.attrib)        # every mark has a tooltip
                out.setdefault(k, []).append(e)
        return root, out

    def test_inferred_marks_are_dashed_and_lighter(self):
        cv = SK.Canvas("article")
        cv.header("T")
        cv.bar(100, 80, 200, 20, "var(--s1)", "measured", data={"series": "a"})
        cv.bar(100, 110, 200, 20, "var(--s1)", "derived", inferred=True)
        cv.rep_dots([150, 160], 150, 8, ["d1", "d2"], hollow=True, color="var(--s1)")
        cv.polyline([(100, 200), (300, 180)], "var(--s1)", "model", dashed=True)
        cv.mean_tick(200, 150, 10, "mean 10")
        cv.dot(250, 150, "var(--s2)", "point", hollow=True)
        svg, _ = cv.render("alt")
        _, m = self.marks(svg)
        plain, inf = m["bar"]
        self.assertIsNone(plain.get("stroke-dasharray"))
        self.assertEqual(plain.get("data-provenance"), None)
        self.assertEqual(inf.get("data-provenance"), "INFERRED")
        self.assertTrue(inf.get("stroke-dasharray"))
        self.assertLess(float(inf.get("fill-opacity")), 1)
        for d in m["rep-dot"]:
            self.assertEqual(d.get("fill"), "var(--surface)")                # hollow
            self.assertEqual(d.get("stroke"), "var(--s1)")
        self.assertTrue(m["model-line"][0].get("stroke-dasharray"))
        self.assertEqual(len(m["mean-tick"]), 1)
        self.assertEqual(m["point"][0].get("fill"), "var(--surface)")

    def test_y_axis_and_legend(self):
        cv = SK.Canvas("article")
        y = cv.header("T")
        sc = SK.Linear(0, 40, 300, 200)
        cv.y_axis(sc, [0, 20, 40], 120, 600, label="seconds")
        y2 = cv.legend(y, [("swatch", "var(--grey)", "prompt"), ("dash", "var(--s1)", "model (INFERRED)"),
                           ("hollow", "var(--s2)", "cold"), ("solid", "var(--s2)", "warm")])
        self.assertGreater(y2, y)
        svg, _ = cv.render("alt")
        root = ET.fromstring(svg)
        txt = ["".join(t.itertext()) for t in root.iter(SVG_NS + "text")]
        for s in ("0", "20", "40", "seconds", "prompt", "model (INFERRED)", "cold", "warm"):
            self.assertIn(s, txt)

    def test_legend_wraps_and_respects_margin(self):
        cv = SK.Canvas("feed-1x1")
        y = cv.header("T")
        y2 = cv.legend(y, [("swatch", "var(--grey)", "reading the prompt (TTFT)"),
                           ("swatch", "var(--s1)", "generating 256 tokens"),
                           ("solid", "var(--ink)", "measured mean")])
        self.assertGreater(y2 - y, 2 * cv.size("label"))                   # needed more than one line
        cv.render("alt", y2)

    def test_overlapping_texts_are_a_layout_error(self):
        cv = SK.Canvas("article")
        cv.header("T")
        cv.text(100, 100, "110.2 tok/s", "value")
        cv.text(130, 102, "6.6x", "note")
        with self.assertRaises(SK.LayoutError) as cm:
            cv.render("alt")
        self.assertIn("overlaps", str(cm.exception))
        self.assertIn("110.2 tok/s", str(cm.exception))
        ok = SK.Canvas("article")
        ok.header("T")
        ok.text(100, 100, "110.2 tok/s", "value")
        ok.text(100, 100 + 14 * 1.3, "6.6x", "note")                        # next line: fine
        ok.render("alt")

    def test_text_on_a_reference_line_is_a_layout_error_and_clear_x_moves_it(self):
        # smoke 2026-11-24: F5's '174.5 tok/s' sat on the 200 tok/s reference line, which no text check saw
        cv = SK.Canvas("article")
        cv.header("T")
        cv.ref_line(300, 120, 200, "target")
        cv.text(280, 160, "174.5 tok/s", "value")
        with self.assertRaises(SK.LayoutError) as cm:
            cv.render("alt")
        self.assertIn("crossed by the reference line", str(cm.exception))
        ok = SK.Canvas("article")
        ok.header("T")
        ok.ref_line(300, 120, 200, "target")
        w = SK.text_w("174.5 tok/s", ok.size("value"))
        x = ok.clear_x(280, w, 145, 165)
        self.assertEqual(x, 304)
        self.assertEqual(ok.clear_x(320, w, 145, 165), 320)                # already clear
        self.assertEqual(ok.clear_x(280, w, 210, 230), 280)                # below the line's end
        ok.text(x, 160, "174.5 tok/s", "value")
        ok.render("alt")
        halo = SK.Canvas("article")                                          # a note on its own line under a bar
        halo.header("T")
        halo.ref_line(300, 120, 200, "target")
        halo.text(280, 160, "6.6x (INFERRED: 110.2 / 16.6)", "note", halo=True)
        svg, _ = halo.render("alt")
        self.assertIn('paint-order="stroke"', svg)

    def test_inferred_legend_swatch_is_lighter_and_dashed(self):
        cv = SK.Canvas("article")
        cv.header("T")
        cv.legend(80, [("swatch", "#123456", "measured"), ("swatch-inferred", "#123456", "derived")])
        rects = [p for p in cv.parts if p.startswith("<rect") and "#123456" in p]
        self.assertEqual(len(rects), 2)
        self.assertNotIn("stroke-dasharray", rects[0])
        self.assertIn(f'fill-opacity="{SK.INFERRED_OPACITY}"', rects[1])
        self.assertIn("stroke-dasharray", rects[1])

    def test_growing_canvas_never_crops_drawn_text(self):
        # review 2026-11-24 #13: a text drawn below the y handed to render() was cut off by the SVG height
        cv = SK.Canvas("article")
        cv.header("T")
        cv.text(100, 400, "drawn low", "note")
        svg, _ = cv.render("alt", 100)
        h = float(ET.fromstring(svg).get("height"))
        self.assertGreaterEqual(h, 400 + cv.size("note") * 0.25 + cv.m - 1)
        fixed = SK.Canvas("feed-1x1")                                          # a fixed canvas is unchanged
        fixed.header("T")
        self.assertEqual(ET.fromstring(fixed.render("alt", 100)[0]).get("height"), "540")


class FigureToolFixes(unittest.TestCase):
    """S5.4 figure review fixes (owner-approved 2026-11-24): reference marks out of the INFERRED style, solid mean
    ticks, a true minus in tick labels."""

    def marks(self, svg):
        out = {}
        for e in ET.fromstring(svg).iter():
            if e.get("data-kind"):
                out.setdefault(e.get("data-kind"), []).append(e)
        return out

    def test_reference_marks_are_thin_solid_ink2_never_the_inferred_style(self):
        cv = SK.Canvas("article")
        cv.header("T")
        cv.ref_line(300, 120, 200, "target 200 (CLAIMED)")
        cv.ref_tick(400, 160, 12, "floor (MEASURED)")
        m = self.marks(cv.render("alt")[0])
        for k in ("ref-line", "ref-tick"):
            e = m[k][0]
            self.assertIsNone(e.get("stroke-dasharray"), k)                 # dashed = INFERRED, refs are not data
            self.assertEqual(e.get("stroke"), "var(--ink2)", k)
            self.assertIsNone(e.get("data-provenance"), k)
            self.assertLess(float(e.get("stroke-width")), cv.p["stroke"] + 0.01, k)   # thin: never above a data stroke

    def test_ref_tick_label_goes_left_when_its_right_box_overlaps_a_drawn_text(self):
        cv = SK.Canvas("article")
        cv.header("T")
        cv.text(440, 160 - 12 - 3, "8.0", "value", what="printed value")   # a value where the label would go
        cv.ref_tick(400, 160, 12, "floor (CLAIMED)", left_if_overlap=True)  # in the way: left of the tick
        cv.ref_tick(400, 260, 12, "cap (CLAIMED)", left_if_overlap=True)    # nothing in the way: right
        svg = cv.render("alt")[0]
        labs = {t.text: t for t in ET.fromstring(svg).iter("{http://www.w3.org/2000/svg}text")}
        self.assertEqual(labs["floor (CLAIMED)"].get("text-anchor"), "end")
        self.assertLess(float(labs["floor (CLAIMED)"].get("x")), 400)
        self.assertEqual(labs["cap (CLAIMED)"].get("text-anchor"), "start")
        cv = SK.Canvas("article")                                            # without the flag: as before
        cv.header("T")
        cv.text(440, 160 - 12 - 3, "8.0", "value", what="printed value")
        cv.ref_tick(400, 160, 12, "floor (CLAIMED)")
        with self.assertRaises(SK.LayoutError):
            cv.render("alt")

    def test_mean_tick_is_solid_even_when_inferred(self):
        cv = SK.Canvas("article")
        cv.header("T")
        cv.mean_tick(200, 150, 10, "mean (INFERRED)", inferred=True)
        cv.mean_tick(300, 150, 10, "mean")
        a, b = self.marks(cv.render("alt")[0])["mean-tick"]
        self.assertIsNone(a.get("stroke-dasharray"))
        self.assertEqual(a.get("data-provenance"), "INFERRED")
        self.assertIsNone(b.get("stroke-dasharray"))
        self.assertIsNone(b.get("data-provenance"))

    def test_fmt_tick_prints_a_true_minus(self):
        self.assertEqual(SK.fmt_tick(-10), "−10")
        self.assertEqual(SK.fmt_tick(-2.5), "−2.5")
        self.assertEqual(SK.fmt_tick(-1500), "−1,500")
        self.assertEqual(SK.fmt_tick(0), "0")
        self.assertEqual(SK.fmt_tick(2.5), "2.5")


if __name__ == "__main__":
    unittest.main()
