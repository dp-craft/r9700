#!/usr/bin/env python3
"""Tests for figures.py on a synthetic campaign inside a git-initialised scratch repo under
bench/core/tmp/unit-figures/ (iron rule 19: never machine /tmp)."""
import contextlib
import copy
import hashlib
import io
import json
import os
import shutil
import subprocess
import sys
import unittest
import xml.etree.ElementTree as ET

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import figures as FG  # noqa: E402
import svgkit as SK  # noqa: E402

SCRATCH = os.path.join(HERE, "tmp", "unit-figures")
REPO = os.path.join(SCRATCH, "repo")
SVG_NS = "{http://www.w3.org/2000/svg}"
CAMP = "campaigns/perf/c1/results"
SRC_A = f"{CAMP}/arm-a/results.jsonl"
SRC_B = f"{CAMP}/arm-b/results.jsonl"
SPEC_DIR = os.path.join(REPO, "docs", "articles", "s9-test")

# the mean-vs-p50 trap: request means print differently from the aggregate p50 at 0.1 precision
DATA = {
    SRC_A: {"a-1000": [19.22, 14.22, 14.08], "a-2000": [10.0, 11.0, 12.5]},     # means 15.84 / 11.17
    SRC_B: {"b-1000": [113.78, 106.21, 110.51], "b-2000": [61.15, 70.19, 70.48]},  # 110.17 / 67.27
}
MEANS = {"A": {"1000": "15.8", "2000": "11.2"}, "B": {"1000": "110.2", "2000": "67.3"}}
P50S = {"A": {"1000": "14.2", "2000": "11.0"}, "B": {"1000": "110.5", "2000": "70.2"}}


def sh(*args, cwd=REPO):
    subprocess.run(["git", "-c", "user.name=t", "-c", "user.email=t@example.invalid", "-c", "commit.gpgsign=false",
                    "-c", "core.hooksPath=/dev/null", *args], cwd=cwd, check=True, capture_output=True)


def write(path, text):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text)


def rows_text(groups, extra_rows=()):
    out = []
    for lab, vals in groups.items():
        for i, v in enumerate(vals):
            out.append({"kind": "request", "label": lab, "rep": i, "decode_tok_s": v, "prompt_tokens": int(lab.split("-")[1]),
                        "flag": True})
        s = sorted(vals)
        out.append({"kind": "aggregate", "label": lab, "decode_tok_s_per_stream_p50": s[1]})
    out.extend(extra_rows)
    return "".join(json.dumps(r) + "\n" for r in out) + "not json, skipped\n"


def make_repo():
    shutil.rmtree(SCRATCH, ignore_errors=True)
    os.makedirs(REPO)
    sh("init", "-q")
    for rel, groups in DATA.items():
        write(os.path.join(REPO, rel), rows_text(groups))
    write(os.path.join(REPO, "README"), "scratch\n")
    sh("add", "-A")
    sh("commit", "-q", "-m", "init")
    # files that must be refused (left uncommitted on purpose)
    write(os.path.join(REPO, "campaigns/perf/c1/tmp/raw.jsonl"), rows_text(DATA[SRC_A]))
    write(os.path.join(REPO, "campaigns/perf/c1/var/state.jsonl"), rows_text(DATA[SRC_A]))
    write(os.path.join(REPO, f"{CAMP}/arm-new/results.jsonl"), rows_text(DATA[SRC_A]))
    write(os.path.join(SCRATCH, "outside", "rows.jsonl"), rows_text(DATA[SRC_A]))
    os.symlink(os.path.join(SCRATCH, "outside", "rows.jsonl"), os.path.join(REPO, CAMP, "escape.jsonl"))
    os.symlink(os.path.join(REPO, "campaigns/perf/c1/tmp"), os.path.join(REPO, CAMP, "linked"))


def base_spec(stat="mean", expect=None, feed=True, **panel_extra):
    pan = {"metric": "decode_tok_s", "stat": stat, "reps": "dots", "unit": "tok/s", "fmt": "{:.1f}", "label": "decode"}
    if stat == "aggregate_field":
        pan.pop("reps")
        pan["field"] = "decode_tok_s_per_stream_p50"
    pan.update(panel_extra)
    exp = copy.deepcopy(MEANS if expect is None else expect)
    fig = {
        "id": "F1", "form": "bars", "preset": "article",
        "title": "Synthetic decode A/B: 15.8 → 110.2 tok/s at 1k",
        "subtitle": "Mean of 3 requests (dots: each request)",
        "footer": "synthetic campaign c1 · 2 depths, no fit",
        "where": {"kind": "request"},
        "x": {"from_label": "-(\\d+)$", "name": "context (tokens)", "fmt": "{:,.0f}k", "scale": 0.001},
        "series": [{"name": "A default", "source": "a", "label_prefix": "a-", "color": "grey"},
                   {"name": "B flag", "source": "b", "label_prefix": "b-", "color": "accent1"}],
        "panels": [pan],
        "expect": {"decode_tok_s": {"A default": exp["A"], "B flag": exp["B"]}},
        "annotations": [{"panel": 0, "series": "B flag", "x": 1000, "text": "7.0× (INFERRED: 110.2 / 15.8)"}],
        "refs": [{"panel": 0, "value": 100, "label": "target 100 (CLAIMED)"}],
        "alt": "Horizontal bars at 1k and 2k tokens: A at 15.8 and 11.2, B at 110.2 and 67.3 tokens per second.",
    }
    if feed:
        fig["feed"] = {"preset": "feed-1x1", "x": [1000], "title": "Flag: decode 15.8 → 110.2 tok/s",
                       "subtitle": "synthetic, 1k context", "footer": "synthetic campaign c1",
                       "alt": "Two bars at 1k: A 15.8, B 110.2 tokens per second."}
    return {"article": "S9.9 test", "sources": {"a": SRC_A, "b": SRC_B}, "figures": [fig]}


def put_spec(spec, name="figures.json"):
    p = os.path.join(SPEC_DIR, name)
    write(p, json.dumps(spec, ensure_ascii=False, indent=1))
    return p


def rb(path):
    with open(path, "rb") as f:
        return f.read()


def rt(path):
    return rb(path).decode("utf-8")


def run_cli(*argv):
    err, out = io.StringIO(), io.StringIO()
    with contextlib.redirect_stderr(err), contextlib.redirect_stdout(out):
        rc = FG.main(list(argv))
    return rc, out.getvalue(), err.getvalue()


def svg_texts(path):
    root = ET.parse(path).getroot()
    return root, ["".join(t.itertext()) for t in root.iter(SVG_NS + "text")]


class FiguresTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        make_repo()
        cls.spec = put_spec(base_spec())
        cls.out = os.path.join(SPEC_DIR, "img")
        cls.rc, cls.stdout, cls.stderr = run_cli("render", "--spec", cls.spec)

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(SCRATCH, ignore_errors=True)

    def out_for(self, name):
        return os.path.join(SCRATCH, "out-" + name)

    # ---------------------------------------------------------------- happy path
    def test_mean_render_passes_and_writes_outputs(self):
        self.assertEqual(self.rc, 0, self.stderr)
        for f in ("F1.svg", "F1-feed.svg", "F1-table.md", "values.md", "sources.json"):
            self.assertTrue(os.path.exists(os.path.join(self.out, f)), f)
        for f in ("F1.svg", "F1-feed.svg"):
            root, _ = svg_texts(os.path.join(self.out, f))
            self.assertEqual(root.tag, SVG_NS + "svg")
            self.assertEqual(root.get("role"), "img")
            self.assertTrue(root.find(SVG_NS + "title").text)
            self.assertTrue(root.find(SVG_NS + "desc").text)
            self.assertIn("-title", root.get("aria-labelledby"))

    def test_every_printed_value_in_svg_and_values_md(self):
        _, tx = svg_texts(os.path.join(self.out, "F1.svg"))
        joined = "\n".join(tx)
        md = rt(os.path.join(self.out, "values.md"))
        lines = md.splitlines()
        for ser, src, pre in (("A", SRC_A, "a-"), ("B", SRC_B, "b-")):
            for x, printed in MEANS[ser].items():
                self.assertIn(f"{printed} tok/s", joined)
                row = [l for l in lines if l.startswith(f"| {printed} |")]
                self.assertEqual(len(row), 1, (printed, row))
                self.assertIn(f"`{src}`", row[0])
                self.assertIn(f"{pre}{x}", row[0])
                self.assertIn("MEASURED", row[0])
                self.assertIn("mean of 3 rows (kind=request)", row[0])
                self.assertIn(f"ok ({printed})", row[0])
        for t in ("7.0× (INFERRED: 110.2 / 15.8)", "target 100 (CLAIMED)"):
            self.assertIn(t, joined)
            self.assertTrue(any(l.startswith(f"| {t} |") and ("INFERRED" in l or "CLAIMED" in l) for l in lines), t)
        _, ftx = svg_texts(os.path.join(self.out, "F1-feed.svg"))
        self.assertIn("15.8 tok/s", ftx)
        self.assertIn("110.2 tok/s", ftx)
        self.assertNotIn("67.3 tok/s", ftx)                     # feed shows x=1000 only
        twin = rt(os.path.join(self.out, "F1-table.md"))
        self.assertIn("| 1k | 15.8 | 110.2 |", twin)
        self.assertIn("| 2k | 11.2 | 67.3 |", twin)

    def test_rep_dot_count_equals_request_rows(self):
        root, _ = svg_texts(os.path.join(self.out, "F1.svg"))
        dots = [c for c in root.iter(SVG_NS + "circle") if c.get("data-kind") == "rep-dot"]
        n_req = sum(len(v) for g in DATA.values() for v in g.values())
        self.assertEqual(len(dots), n_req)
        per = {}
        for d in dots:
            per[(d.get("data-series"), d.get("data-x"))] = per.get((d.get("data-series"), d.get("data-x")), 0) + 1
        self.assertEqual(set(per.values()), {3})
        self.assertEqual(len(per), 4)

    def test_every_mark_has_a_title(self):
        for f in ("F1.svg", "F1-feed.svg"):
            root, _ = svg_texts(os.path.join(self.out, f))
            marks = [e for e in root.iter() if e.get("data-kind")]
            self.assertTrue(marks)
            for e in marks:
                t = e.find(SVG_NS + "title")
                self.assertTrue(t is not None and t.text, (f, e.attrib))
            bars = [e for e in marks if e.get("data-kind") == "bar"]
            for b in bars:
                self.assertIn("mean of 3 rows", b.find(SVG_NS + "title").text)   # tooltip names the statistic

    def test_feed_fonts_margin_and_light_only(self):
        p = os.path.join(self.out, "F1-feed.svg")
        raw = rt(p)
        self.assertNotIn("@media", raw)
        root, _ = svg_texts(p)
        self.assertEqual((root.get("width"), root.get("height")), ("540", "540"))
        pre = SK.PRESETS["feed-1x1"]
        m, W, H = pre["margin"], pre["width"], pre["height"]
        lo = min(pre["mins"].values())
        for t in root.iter(SVG_NS + "text"):
            fs = float(t.get("font-size"))
            self.assertGreaterEqual(fs, lo, t.text)
            s = "".join(t.itertext())
            w = (SK.text_wb if t.get("font-weight") == "600" or t.get("class") == "t" else SK.text_w)(s, fs)
            x = float(t.get("x"))
            a = t.get("text-anchor")
            x0 = x - (w if a == "end" else w / 2 if a == "middle" else 0)
            self.assertGreaterEqual(x0, m - 0.5, s)
            self.assertLessEqual(x0 + w, W - m + 0.5, s)
            y = float(t.get("y"))
            self.assertGreaterEqual(y - fs * 0.8, m - 0.5, s)
            self.assertLessEqual(y + fs * 0.25, H - m + 0.5, s)
        titles = [t for t in root.iter(SVG_NS + "text") if t.get("class") == "t" and float(t.get("font-size")) >= 28]
        self.assertTrue(titles)

    def test_article_is_theme_aware_640(self):
        raw = rt(os.path.join(self.out, "F1.svg"))
        self.assertIn("prefers-color-scheme:dark", raw)
        root, _ = svg_texts(os.path.join(self.out, "F1.svg"))
        self.assertEqual(root.get("width"), "640")
        for t in root.iter(SVG_NS + "text"):
            self.assertGreaterEqual(float(t.get("font-size")), 14)

    def test_sources_json_sha256(self):
        src = json.loads(rt(os.path.join(self.out, "sources.json")))
        self.assertFalse(src["draft"])
        self.assertEqual(sorted(i["path"] for i in src["inputs"]), sorted([SRC_A, SRC_B]))
        for ent in src["inputs"]:
            raw = rb(os.path.join(REPO, ent["path"]))
            self.assertEqual(ent["sha256"], hashlib.sha256(raw).hexdigest())
            self.assertEqual(ent["git"], "tracked")
        self.assertEqual(src["spec"]["sha256"], hashlib.sha256(rb(self.spec)).hexdigest())
        self.assertEqual(src["spec"]["path"], "docs/articles/s9-test/figures.json")
        for o in src["outputs"]:
            raw = rb(os.path.join(self.out, o["path"]))
            self.assertEqual(o["sha256"], hashlib.sha256(raw).hexdigest(), o["path"])
        self.assertEqual(src["png"], [])

    def test_render_is_byte_stable(self):
        out = self.out_for("stable")
        rc, _, err = run_cli("render", "--spec", self.spec, "--out", out)
        self.assertEqual(rc, 0, err)
        for f in ("F1.svg", "F1-feed.svg", "values.md", "F1-table.md"):
            self.assertEqual(rb(os.path.join(out, f)), rb(os.path.join(self.out, f)), f)

    # ---------------------------------------------------------------- the p50 trap
    def test_mean_vs_p50_trap(self):
        sp = put_spec(base_spec(stat="aggregate_field"), "p50.json")
        out = self.out_for("p50")
        rc, _, err = run_cli("check", "--spec", sp)
        self.assertEqual(rc, 5, err)
        self.assertIn("expected '15.8', computed '14.2'", err)
        self.assertIn("decode_tok_s_per_stream_p50", err)
        rc, _, err = run_cli("render", "--spec", sp, "--out", out)
        self.assertEqual(rc, 5)
        self.assertFalse(os.path.exists(out))                   # nothing written
        # the median of the request rows lands on the same wrong values
        sp = put_spec(base_spec(stat="median"), "median.json")
        self.assertEqual(run_cli("check", "--spec", sp)[0], 5)
        # the mean passes (setUpClass) — and the aggregate field passes only against p50 expectations,
        # with the footer saying what it is
        sp = put_spec(base_spec(stat="aggregate_field", expect=P50S), "p50ok.json")
        rc, _, err = run_cli("render", "--spec", sp, "--out", out)
        self.assertEqual(rc, 0, err)
        _, tx = svg_texts(os.path.join(out, "F1.svg"))
        self.assertIn("aggregate rows (not a mean of requests)", " ".join(tx))
        self.assertIn("of the aggregate row", rt(os.path.join(out, "values.md")))

    # ---------------------------------------------------------------- refusals
    def test_tmp_var_escape_and_symlinks_refused(self):
        for rel, needle in (("campaigns/perf/c1/tmp/raw.jsonl", "tmp/"),
                            ("campaigns/perf/c1/var/state.jsonl", "var/"),
                            ("campaigns/perf/c1/results/./../tmp/raw.jsonl", "tmp/"),
                            ("../outside/rows.jsonl", "escapes"),
                            (f"{CAMP}/escape.jsonl", "outside the repo"),
                            (f"{CAMP}/linked/raw.jsonl", "into a tmp/")):
            with self.assertRaises(FG.SpecError, msg=rel) as cm:
                FG.resolve(REPO, rel)
            self.assertIn(needle, str(cm.exception), rel)
            spec = base_spec()
            spec["sources"]["a"] = rel
            sp = put_spec(spec, "refused.json")
            out = self.out_for("refused")
            rc, _, err = run_cli("render", "--spec", sp, "--out", out, "--draft")   # --draft never admits these
            self.assertEqual(rc, 2, (rel, err))
            self.assertFalse(os.path.exists(out))
        self.assertTrue(FG.resolve(REPO, f"{CAMP}/arm-a/results.jsonl")[0].endswith("results.jsonl"))

    def test_untracked_input_needs_draft(self):
        spec = base_spec()
        spec["sources"]["a"] = f"{CAMP}/arm-new/results.jsonl"
        sp = put_spec(spec, "untracked.json")
        out = self.out_for("untracked")
        rc, _, err = run_cli("render", "--spec", sp, "--out", out)
        self.assertEqual(rc, 2)
        self.assertIn("not committed (untracked)", err)
        self.assertFalse(os.path.exists(out))
        rc, _, err = run_cli("render", "--spec", sp, "--out", out, "--draft")
        self.assertEqual(rc, 0, err)
        self.assertIn("WARN DRAFT", err)
        self.assertTrue(json.loads(rt(os.path.join(out, "sources.json")))["draft"])
        self.assertIn("DRAFT render", rt(os.path.join(out, "values.md")))

    def test_modified_tracked_input_refused(self):
        p = os.path.join(REPO, SRC_B)
        orig = rt(p)
        try:
            write(p, orig + json.dumps({"kind": "note"}) + "\n")
            rc, _, err = run_cli("check", "--spec", self.spec)
            self.assertEqual(rc, 2)
            self.assertIn("not committed (modified)", err)
        finally:
            write(p, orig)
        self.assertEqual(run_cli("check", "--spec", self.spec)[0], 0)

    def test_check_writes_nothing(self):
        sp = put_spec(base_spec(), "checkonly.json")
        before = sorted(os.listdir(SPEC_DIR))
        rc, out, err = run_cli("check", "--spec", sp)
        self.assertEqual(rc, 0, err)
        self.assertIn("nothing written", out)
        self.assertEqual(sorted(os.listdir(SPEC_DIR)), before)

    # ---------------------------------------------------------------- spec and layout errors
    def test_spec_errors_exit_2(self):
        def broken(fn):
            s = base_spec()
            fn(s["figures"][0], s)
            return put_spec(s, "broken.json")
        cases = {
            "missing 'stat'": lambda f, s: f["panels"][0].pop("stat"),
            "unknown form": lambda f, s: f.update(form="paired_bars"),
            "unknown source": lambda f, s: f["series"][0].update(source="zz"),
            "unknown series": lambda f, s: f["expect"]["decode_tok_s"].update(Z={"1000": "1"}),
            "provenance": lambda f, s: f["annotations"][0].update(text="7.0×"),
            "K5": lambda f, s: f["panels"][0].update(derived="client_decode"),
            "unknown colour": lambda f, s: f["series"][0].update(color="red"),
            "printed text as a string": lambda f, s: f["expect"]["decode_tok_s"]["A default"].update({"1000": 15.8}),
            "one of 'from_label'": lambda f, s: f["x"].update(field="prompt_tokens"),
            "unknown stat": lambda f, s: f["panels"][0].update(stat="p50"),
            "not among the figure's x values": lambda f, s: f["feed"].update(x=[5000]),
            "panel(s)": lambda f, s: f["panels"].append(copy.deepcopy(f["panels"][0])),
            "unknown figure id": None,
        }
        for needle, fn in cases.items():
            if fn is None:
                rc, _, err = run_cli("check", "--spec", self.spec, "--only", "F7")
            else:
                rc, _, err = run_cli("check", "--spec", broken(fn))
            self.assertEqual(rc, 2, (needle, err))
            self.assertIn(needle, err, needle)

    def test_layout_error_names_label_and_short_labels(self):
        s = base_spec()
        s["figures"][0]["series"][1]["name"] = "B flag with a very long descriptive backend label"
        s["figures"][0]["expect"]["decode_tok_s"] = {"B flag with a very long descriptive backend label": MEANS["B"]}
        s["figures"][0]["annotations"][0]["series"] = "B flag with a very long descriptive backend label"
        sp = put_spec(s, "layout.json")
        rc, _, err = run_cli("check", "--spec", sp)
        self.assertEqual(rc, 6, err)
        self.assertIn("short_labels", err)
        self.assertIn("very long descriptive", err)
        s["figures"][0]["short_labels"] = {"B flag with a very long descriptive backend label": "B flag"}
        sp = put_spec(s, "layout.json")
        rc, _, err = run_cli("check", "--spec", sp)
        self.assertEqual(rc, 0, err)

    def test_png_flag_not_wired_yet(self):
        rc, _, err = run_cli("render", "--spec", self.spec, "--png", "--out", self.out_for("png"))
        self.assertEqual(rc, 2)
        self.assertIn("--png is not wired yet", err)
        self.assertFalse(os.path.exists(self.out_for("png")))

    def test_missing_expect_is_warned(self):
        s = base_spec()
        del s["figures"][0]["expect"]["decode_tok_s"]["B flag"]
        rc, _, err = run_cli("check", "--spec", put_spec(s, "noexpect.json"))
        self.assertEqual(rc, 0)
        self.assertIn("has no `expect` entry", err)

    # ---------------------------------------------------------------- row engine
    def test_row_engine_semantics(self):
        rows = [{"kind": "request", "label": "a-1", "c": 1, "v": 1.0}, {"kind": "request", "label": "b-1", "c": 2, "v": 3.0},
                {"kind": "aggregate", "label": "a-1", "v": 9.0}, {"kind": "request", "label": "a-2", "v": True}]
        self.assertEqual(len(FG.select_rows(rows, {"kind": "request"})), 3)
        self.assertEqual(len(FG.select_rows(rows, {"c": 1})), 1)          # str(1) == "1", as articles.py --where
        self.assertEqual(len(FG.select_rows(rows, {"c": "1"})), 1)
        self.assertEqual(len(FG.select_rows(rows, None, {"label": "a-"})), 3)
        self.assertEqual(list(FG.group_rows(rows)), ["a-1", "b-1", "a-2"])
        c = FG.compute_stat([{"v": 1.0, "rep": 0}, {"v": 2.0, "rep": 1}, {"v": True}, {"v": float("nan")}], "v", "mean")
        self.assertEqual((c["value"], c["n"], len(c["dots"])), (1.5, 2, 2))       # bool and NaN skipped
        self.assertEqual(FG.compute_stat([{"v": 1}, {"v": 5}, {"v": 2}], "v", "median")["value"], 2)
        rm = FG.compute_stat([{"rep": 0, "v": 1}, {"rep": 0, "v": 3}, {"rep": 1, "v": 10}], "v", "rep_mean")
        self.assertEqual((rm["value"], rm["n"], [d[1] for d in rm["dots"]]), (6.0, 2, [2.0, 10.0]))
        with self.assertRaises(FG.SpecError):
            FG.compute_stat([{"f": 1}, {"f": 2}], "v", "aggregate_field", field="f")   # two rows: ambiguous

    def test_x_from_field(self):
        s = base_spec(feed=False)
        s["figures"][0]["x"] = {"field": "prompt_tokens", "name": "prompt", "fmt": "{:,.0f}k", "scale": 0.001}
        rc, _, err = run_cli("check", "--spec", put_spec(s, "xfield.json"))
        self.assertEqual(rc, 0, err)


if __name__ == "__main__":
    unittest.main()
