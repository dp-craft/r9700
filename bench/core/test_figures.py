#!/usr/bin/env python3
"""Tests for figures.py on a synthetic campaign inside a git-initialised scratch repo under
bench/core/tmp/unit-figures/ (iron rule 19: never machine /tmp)."""
import contextlib
import copy
import hashlib
import io
import json
import math
import os
import re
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


# ---- K4/K5 fixtures: timing rows (two arms), cold/warm rows, categorical quality scores
SRC_C = f"{CAMP}/arm-c/results.jsonl"          # baseline arm, labels c-1000, c-2000
SRC_D = f"{CAMP}/arm-d/results.jsonl"          # flag arm, labels d-1000, d-2000
SRC_W = f"{CAMP}/coldwarm/results.jsonl"       # pf-cr1000, pf-cr2000, warm-cr1000, pf-cr1000-q8 (must stay out)
SRC_QO = "campaigns/quality/q1/results/scores_orig.jsonl"
SRC_QR = "campaigns/quality/q1/results/scores_regraded.jsonl"
GEN = 101                                      # generated tokens per request
TIMING = {   # label: (ttft_s per rep, generation seconds per rep, server decode_tok_s, prefill_tok_s)
    "c-1000": ([1.0, 1.0, 1.0], [10.0, 9.0, 11.0], [10.2, 9.8, 10.0], [1000, 1010, 990]),
    "c-2000": ([2.0, 2.2, 2.4], [12.5, 12.5, 12.5], [8.1, 7.9, 8.0], [900, 905, 895]),
    "d-1000": ([1.5, 1.5, 1.5], [2.0, 2.0, 2.0], [50.5, 49.5, 50.0], [800, 810, 790]),
    "d-2000": ([3.0, 3.0, 3.0], [4.0, 4.0, 4.0], [25.0, 25.0, 25.0], [700, 700, 700]),
}
COLDWARM = {"pf-cr1000": [10.0, 10.2, 9.8], "pf-cr2000": [20.0, 20.0, 20.0], "warm-cr1000": [1.0, 1.1, 0.9, 1.0],
            "pf-cr1000-q8": [5.0, 5.0, 5.0]}
SCORES = {   # config: {rep: [task scores]}
    "orig": {"cfg-a": {0: [0.2, 0.3], 1: [0.25, 0.35]}, "cfg-b": {0: [0.1, 0.2], 1: [0.3, 0.2]}},
    "regraded": {"cfg-a": {0: [0.7, 0.8], 1: [0.75, 0.75]}, "cfg-b": {0: [0.6, 0.6], 1: [0.7, 0.7]}},
}


def timing_text(prefix):
    out = []
    for lab, (tt, gt, dec, pf) in TIMING.items():
        if not lab.startswith(prefix):
            continue
        for i in range(3):
            out.append({"kind": "request", "label": lab, "rep": i, "ttft_s": tt[i], "total_s": round(tt[i] + gt[i], 6),
                        "gen_tokens": GEN, "decode_tok_s": dec[i], "prefill_tok_s": pf[i]})
        out.append({"kind": "aggregate", "label": lab, "decode_tok_s_per_stream_p50": sorted(dec)[1]})
    return "".join(json.dumps(r) + "\n" for r in out)


def coldwarm_text():
    out = []
    for lab, vals in COLDWARM.items():
        for i, v in enumerate(vals):
            out.append({"kind": "request", "label": lab, "rep": i, "ttft_s": v,
                        "prefix_mode": "shared" if lab.startswith("warm") else "unique"})
    return "".join(json.dumps(r) + "\n" for r in out)


def scores_text(which):
    out = []
    for cfg, reps in SCORES[which].items():
        for rep, vals in reps.items():
            for t, v in enumerate(vals):
                out.append({"config": cfg, "task_id": f"t{t}", "rep": rep, "score": v})
    return "".join(json.dumps(r) + "\n" for r in out)


def make_repo():
    shutil.rmtree(SCRATCH, ignore_errors=True)
    os.makedirs(REPO)
    sh("init", "-q")
    for rel, groups in DATA.items():
        write(os.path.join(REPO, rel), rows_text(groups))
    write(os.path.join(REPO, SRC_C), timing_text("c-"))
    write(os.path.join(REPO, SRC_D), timing_text("d-"))
    write(os.path.join(REPO, SRC_W), coldwarm_text())
    write(os.path.join(REPO, SRC_QO), scores_text("orig"))
    write(os.path.join(REPO, SRC_QR), scores_text("regraded"))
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
        for t in ("7.0× (INFERRED: 110.2 / 15.8)", "target 100 (CLAIMED)"):   # values.md: the strict tags
            self.assertIn(FG.reader(t), joined)                                # the figure: the plain words
            self.assertTrue(any(l.startswith(f"| {t} |") and ("INFERRED" in l or "CLAIMED" in l) for l in lines), t)
        self.assertIn("7.0× (derived: 110.2 / 15.8)", joined)
        self.assertIn("target 100 (claimed)", joined)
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
            "unknown form": lambda f, s: f.update(form="pie"),
            "unknown source": lambda f, s: f["series"][0].update(source="zz"),
            "unknown series": lambda f, s: f["expect"]["decode_tok_s"].update(Z={"1000": "1"}),
            "provenance": lambda f, s: f["annotations"][0].update(text="7.0×"),
            "unknown derived": lambda f, s: f["panels"][0].update(derived="no_such_series"),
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

    def test_rounding_half_even_default_and_half_up_option(self):
        self.assertEqual(FG.fmt_value("{:,.0f}", 3678.5), "3,678")                 # Python: exact tie to even
        self.assertEqual(FG.fmt_value("{:,.0f}", 3678.5, "half_up"), "3,679")      # as a reader rounds the row
        self.assertEqual(FG.fmt_value("{:.1f}", 15.85, "half_up"), "15.9")         # repr 15.85, binary 15.8499…
        self.assertEqual(FG.fmt_value("{:.1f}", 15.85), "15.8")
        self.assertEqual(FG.fmt_value("{:.1f}×", 6.6193, "half_up"), "6.6×")
        self.assertEqual(FG.fmt_value("{:g}", 2.5, "half_up"), "2.5")             # not fixed-point: unchanged
        s = base_spec()
        s["rounding"] = "nearest"
        rc, _, err = run_cli("check", "--spec", put_spec(s, "rounding.json"))
        self.assertEqual(rc, 2, err)
        self.assertIn("rounding", err)

    def test_x_from_field(self):
        s = base_spec(feed=False)
        s["figures"][0]["x"] = {"field": "prompt_tokens", "name": "prompt", "fmt": "{:,.0f}k", "scale": 0.001}
        rc, _, err = run_cli("check", "--spec", put_spec(s, "xfield.json"))
        self.assertEqual(rc, 0, err)


# ==================================================================== K4 forms, K5 derived series, --png
NO_BROWSER = os.environ.get("FIGURES_NO_BROWSER") == "1"
TWO_ARMS = [{"name": "base", "source": "c", "label_prefix": "c-", "color": "grey"},
            {"name": "flag", "source": "d", "label_prefix": "d-", "color": "accent1"}]
XK = {"from_label": "-(\\d+)$", "name": "context (tokens)", "fmt": "{:,.0f}k", "scale": 0.001}


def spec_of(*figs):
    return {"article": "S9.9 forms", "figures": list(figs),
            "sources": {"c": SRC_C, "d": SRC_D, "w": SRC_W, "qo": SRC_QO, "qr": SRC_QR}}


def fig_paired(**kw):
    f = {"id": "P1", "form": "paired_bars", "preset": "article",
         "title": "Flag: decode 10.0 → 50.0 tok/s at 1k, prefill cost beside",
         "subtitle": "Mean of 3 requests (dots: each request)", "footer": "synthetic campaign c1 · 2 depths, no fit",
         "where": {"kind": "request"}, "x": dict(XK), "series": copy.deepcopy(TWO_ARMS),
         "panels": [{"metric": "decode_tok_s", "stat": "mean", "reps": "dots", "fmt": "{:.1f}", "unit": "tok/s",
                     "label": "decode"},
                    {"metric": "prefill_tok_s", "stat": "mean", "reps": "dots", "fmt": "{:,.0f}", "unit": "tok/s",
                     "label": "prefill"}],
         "expect": {"decode_tok_s": {"base": {"1000": "10.0", "2000": "8.0"}, "flag": {"1000": "50.0", "2000": "25.0"}},
                    "prefill_tok_s": {"base": {"1000": "1,000", "2000": "900"}, "flag": {"1000": "800", "2000": "700"}}},
         "annotations": [{"panel": 0, "series": "flag", "x": 1000, "derive": {"fn": "ratio", "of": ["flag", "base"]},
                          "fmt": "{:.1f}×", "text": "{value} (INFERRED: {a} / {b})", "expect": "5.0×"}],
         "refs": [{"panel": 0, "series": "base", "x": 1000, "value": 8, "label": "floor 8 (CLAIMED)"}],
         "alt": "Paired bars at 1k and 2k: base 10.0 and 8.0, flag 50.0 and 25.0 tokens per second; prefill beside.",
         "feed": {"preset": "feed-1x1", "x": [1000], "panels": [0], "title": "Flag: decode 10.0 → 50.0 tok/s",
                  "subtitle": "synthetic, 1k context", "footer": "synthetic campaign c1",
                  "alt": "Two bars at 1k: base 10.0, flag 50.0 tokens per second."}}
    f.update(kw)
    return f


def fig_dumbbell(**kw):
    f = {"id": "D1", "form": "dumbbell_pair", "preset": "article",
         "title": "Prefix cache: time to first token 10.00 → 1.00 s at 1k",
         "subtitle": "Mean of 3 cold and 4 warm requests (dots: each request)", "footer": "synthetic campaign c1",
         "where": {"kind": "request"}, "x": {"from_label": "cr(\\d+)$", "name": "prompt", "fmt": "{:,.0f}k",
                                              "scale": 0.001},
         "series": [{"name": "cold", "source": "w", "labels": ["pf-cr1000", "pf-cr2000"], "color": "accent1"},
                    {"name": "warm", "source": "w", "labels": ["warm-cr1000"], "color": "accent1"}],
         "panels": [{"metric": "ttft_s", "stat": "mean", "fmt": "{:.2f}", "unit": "s", "label": "time to first token",
                     "reps": "dots"}],
         "expect": {"ttft_s": {"cold": {"1000": "10.00", "2000": "20.00"}, "warm": {"1000": "1.00"}}},
         "delta": {"fn": "ratio", "of": ["cold", "warm"], "fmt": "{:.1f}×", "text": "{value} (INFERRED)",
                   "expect": {"1000": "10.0×"}},
         "missing_text": "cold only",
         "alt": "Dumbbells: at 1k cold 10.00 s to warm 1.00 s; at 2k cold only, 20.00 s.",
         "feed": {"preset": "feed-4x5", "x": [1000], "title": "Prefix cache: 10.00 → 1.00 s",
                  "footer": "synthetic campaign c1", "alt": "Cold 10.00 s, warm 1.00 s at 1k."}}
    f.update(kw)
    return f


def fig_scores(**kw):
    f = {"id": "Q1", "form": "dumbbell_pair", "preset": "article",
         "title": "Same answers, two graders: 27.5 → 75.0 on cfg-a",
         "footer": "synthetic quality campaign q1", "x": {"group": "config", "name": "cell"},
         "series": [{"name": "voided", "source": "qo", "color": "accent6"},
                    {"name": "clean", "source": "qr", "color": "accent2"}],
         "panels": [{"metric": "score", "stat": "rep_mean", "scale": 100, "domain": [0, 100], "fmt": "{:.1f}",
                     "label": "score (0–100)", "reps": "dots"}],
         "expect": {"score": {"voided": {"cfg-a": "27.5", "cfg-b": "20.0"}, "clean": {"cfg-a": "75.0", "cfg-b": "65.0"}}},
         "delta": {"fn": "difference", "of": ["clean", "voided"], "fmt": "+{:.1f}", "text": "{value} pts (INFERRED)",
                   "expect": {"cfg-a": "+47.5", "cfg-b": "+45.0"}},
         "alt": "Two cells: cfg-a 27.5 to 75.0, cfg-b 20.0 to 65.0 on a 0 to 100 axis."}
    f.update(kw)
    return f


def fig_strip(**kw):
    f = {"id": "S1", "form": "dot_strip", "preset": "article",
         "title": "Base arm decodes 10.07 / 8.00 tok/s by the client clock",
         "footer": "synthetic campaign c1 · 2 depths, no fit", "where": {"kind": "request"}, "x": dict(XK),
         "series": [{"name": "base", "source": "c", "label_prefix": "c-", "color": "accent2"}],
         "panels": [{"derived": "client_decode", "stat": "mean", "reps": "dots", "fmt": "{:.2f}", "unit": "tok/s",
                     "label": "client-clock decode"}],
         "expect": {"client_decode": {"base": {"1000": "10.07", "2000": "8.00"}}},
         "refs": [{"panel": 0, "value": 9, "label": "target 9 tok/s (CLAIMED)"}],
         "alt": "Dot strip, two rows: means 10.07 and 8.00 tokens per second, a target line at 9.",
         "feed": {"preset": "feed-1x1", "title": "Client-clock decode", "footer": "synthetic c1",
                  "alt": "Means 10.07 and 8.00."}}
    f.update(kw)
    return f


def fig_split(**kw):
    f = {"id": "T1", "form": "stacked_split", "preset": "article",
         "title": "Where a request's time goes: 11.0 → 3.5 s at 1k",
         "footer": "synthetic campaign c1", "where": {"kind": "request"}, "x": dict(XK),
         "series": copy.deepcopy(TWO_ARMS),
         "panels": [{"metric": "ttft_s", "stat": "mean", "fmt": "{:.1f}", "unit": "s", "label": "prompt (TTFT)",
                     "color": "grey"},
                    {"derived": "gen_time", "stat": "mean", "fmt": "{:.1f}", "unit": "s", "label": "generation",
                     "color": "accent1"}],
         "total": {"metric": "total_s", "stat": "mean", "fmt": "{:.1f}", "unit": "s",
                   "expect": {"base": {"1000": "11.0", "2000": "14.7"}, "flag": {"1000": "3.5", "2000": "7.0"}}},
         "expect": {"ttft_s": {"base": {"1000": "1.0", "2000": "2.2"}, "flag": {"1000": "1.5", "2000": "3.0"}},
                    "gen_time": {"base": {"1000": "10.0", "2000": "12.5"}, "flag": {"1000": "2.0", "2000": "4.0"}}},
         "alt": "Stacked bars: totals 11.0 vs 3.5 s at 1k and 14.7 vs 7.0 s at 2k.",
         "feed": {"preset": "feed-4x5", "x": [1000], "title": "11.0 → 3.5 s at 1k", "footer": "synthetic c1",
                  "alt": "Totals 11.0 and 3.5 s."}}
    f.update(kw)
    return f


def fig_cross(**kw):
    cross = {"fn": "crossing", "panel": "model", "of": ["base", "flag"]}
    f = {"id": "X1", "form": "crossing", "preset": "article",
         "title": "The flag pays once a reply passes about 7 tokens at 1k, 10 at 2k",
         "footer": "Lines are INFERRED (constant decode rate); dots are MEASURED means of 3 requests",
         "where": {"kind": "request"}, "x": dict(XK), "series": copy.deepcopy(TWO_ARMS),
         "panels": [{"id": "model", "derived": "rate_model", "stat": "mean", "n": [1, GEN], "fmt": "{:.2f}",
                     "unit": "s", "label": "request time"},
                    {"metric": "total_s", "stat": "mean", "fmt": "{:.1f}", "unit": "s", "label": "measured total"}],
         "expect": {"total_s": {"base": {"1000": "11.0", "2000": "14.7"}, "flag": {"1000": "3.5", "2000": "7.0"}}},
         "annotations": [{"x": 1000, "derive": dict(cross), "fmt": "{:.0f}", "text": "pays after ~{value} tokens",
                          "expect": "7"},
                         {"x": 2000, "derive": dict(cross), "fmt": "{:.0f}", "text": "pays after ~{value} tokens",
                          "expect": "10"}],
         "alt": "Two panels of request time against reply length; crossings at about 7 and 10 tokens."}
    f.update(kw)
    return f


def assert_inside_preset(tc, path):
    """Every text of a feed SVG: font >= preset minimum, box inside the safe margin (recomputed from the SVG)."""
    root, _ = svg_texts(path)
    pre = SK.PRESETS[root.get("data-preset")]
    tc.assertNotIn("@media", rt(path))
    m, W, H = pre["margin"], pre["width"], pre["height"]
    tc.assertEqual((int(root.get("width")), int(root.get("height"))), (W, H))
    for t in root.iter(SVG_NS + "text"):
        fs = float(t.get("font-size"))
        tc.assertGreaterEqual(fs, min(pre["mins"].values()), t.text)
        s = "".join(t.itertext())
        w = (SK.text_wb if t.get("font-weight") == "600" or t.get("class") == "t" else SK.text_w)(s, fs)
        x, a = float(t.get("x")), t.get("text-anchor")
        x0 = x - (w if a == "end" else w / 2 if a == "middle" else 0)
        tc.assertGreaterEqual(x0, m - 0.5, s)
        tc.assertLessEqual(x0 + w, W - m + 0.5, s)
        y = float(t.get("y"))
        tc.assertGreaterEqual(y - fs * 0.8, m - 0.5, s)
        tc.assertLessEqual(y + fs * 0.25, H - m + 0.5, s)


class FormsTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        make_repo()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(SCRATCH, ignore_errors=True)

    def render(self, fig, name):
        sp = put_spec(spec_of(fig), f"{name}.json")
        out = os.path.join(SCRATCH, "out-" + name)
        rc, so, err = run_cli("render", "--spec", sp, "--out", out)
        self.assertEqual(rc, 0, err)
        return sp, out, err

    def marks(self, path):
        root, tx = svg_texts(path)
        kinds = {}
        for e in root.iter():
            if e.get("data-kind"):
                t = e.find(SVG_NS + "title")
                self.assertTrue(t is not None and t.text, (path, e.attrib))
                kinds.setdefault(e.get("data-kind"), []).append(e)
        return kinds, tx

    def coverage(self, sp):
        """Every printed text of every variant is in values.md (strict tags) and in an SVG text element (plain words);
        no upper-case provenance tag reaches an SVG text."""
        D, rendered = FG.build(sp)
        md = FG.values_md(D, rendered)
        for F, outs in rendered:
            for v, _, printed in outs:
                tx = " | ".join(v["texts"])
                self.assertTrue(printed)
                self.assertIsNone(FG.TAG_RE.search(tx), (v["uid"], tx))
                for p in printed:
                    self.assertIn(p["text"], md, (v["uid"], p))
                    self.assertIn(FG.reader(p["text"]), tx, (v["uid"], p))
        return md

    # ---------------------------------------------------------------- paired_bars
    def test_paired_bars_two_panels_dots_ref_tick_ratio(self):
        sp, out, err = self.render(fig_paired(), "paired")
        k, tx = self.marks(os.path.join(out, "P1.svg"))
        self.assertEqual(len(k["bar"]), 8)                                   # 2 panels x 2 series x 2 x
        self.assertEqual(len(k["rep-dot"]), 24)                              # one per request row
        self.assertEqual(len(k["ref-tick"]), 1)
        joined = " | ".join(tx)
        for t in ("10.0", "8.0", "50.0", "25.0", "1,000", "900", "800", "700", "floor 8 (claimed)",
                  "5.0× (derived: 50.0 / 10.0)", "decode (tok/s)", "prefill (tok/s)"):
            self.assertIn(t, joined)
        md = self.coverage(sp)
        row = [l for l in md.splitlines() if l.startswith("| 5.0× (INFERRED: 50.0 / 10.0) |")]
        self.assertEqual(len(row), 1, md)
        self.assertIn("INFERRED", row[0])
        self.assertIn("ratio", row[0])
        self.assertIn("ok (5.0×)", row[0])
        assert_inside_preset(self, os.path.join(out, "P1-feed.svg"))
        fk, ftx = self.marks(os.path.join(out, "P1-feed.svg"))
        self.assertEqual(len(fk["bar"]), 2)
        self.assertNotIn("900", " ".join(ftx))                               # feed: decode panel, 1k only

    def test_ratio_annotation_mismatch_exit_5(self):
        f = fig_paired()
        f["annotations"][0]["expect"] = "5.1×"
        sp = put_spec(spec_of(f), "ratio-bad.json")
        out = os.path.join(SCRATCH, "out-ratio-bad")
        rc, _, err = run_cli("render", "--spec", sp, "--out", out)
        self.assertEqual(rc, 5, err)
        self.assertIn("expected '5.1×', computed '5.0×'", err)
        self.assertIn("ratio", err)
        self.assertFalse(os.path.exists(out))
        f["annotations"][0].pop("expect")                                    # unchecked: allowed, but warned
        rc, _, err = run_cli("check", "--spec", put_spec(spec_of(f), "ratio-noexp.json"))
        self.assertEqual(rc, 0, err)
        self.assertIn("no `expect`", err)
        f["annotations"][0]["text"] = "ratio is big"                         # no {value}: spec error
        rc, _, err = run_cli("check", "--spec", put_spec(spec_of(f), "ratio-novalue.json"))
        self.assertEqual(rc, 2, err)
        self.assertIn("{value}", err)

    def test_written_number_in_annotation_is_warned(self):
        f = fig_paired()
        f["annotations"] = [{"panel": 0, "series": "flag", "x": 1000, "text": "5.0× (INFERRED: 50.0 / 10.0)"}]
        rc, _, err = run_cli("check", "--spec", put_spec(spec_of(f), "ratio-written.json"))
        self.assertEqual(rc, 0, err)
        self.assertIn("as written in the spec", err)

    def test_inferred_panel_drawn_lighter_dashed_and_tagged(self):
        f = fig_paired(feed=None)
        f.pop("feed")
        f["panels"] = [f["panels"][0], {"id": "step", "derived": "step_ms", "of": "decode_tok_s", "stat": "mean",
                                        "reps": "dots",
                                        "fmt": "{:.0f}", "unit": "ms", "label": "time per step",
                                        "constant": {"base": {"value": 2.0, "provenance": "INFERRED", "source": "doc §3"},
                                                     "flag": {"value": 3.0, "provenance": "INFERRED", "source": "doc §3"}}}]
        f["expect"] = {"decode_tok_s": f["expect"]["decode_tok_s"],
                       "step": {"base": {"1000": "200", "2000": "250"}, "flag": {"1000": "60", "2000": "120"}}}
        sp, out, _ = self.render(f, "inferred")
        k, tx = self.marks(os.path.join(out, "P1.svg"))
        inf = [b for b in k["bar"] if b.get("data-provenance") == "INFERRED"]
        self.assertEqual(len(inf), 4)
        for b in inf:
            self.assertTrue(b.get("stroke-dasharray"))
            self.assertLess(float(b.get("fill-opacity")), 1)
        dots = [d for d in k["rep-dot"] if d.get("data-provenance") == "INFERRED"]
        self.assertEqual(len(dots), 12)                                      # per-row derived values: hollow
        joined = " | ".join(tx)
        self.assertIn("time per step (ms) · derived", joined)
        self.assertIn("INFERRED", rt(os.path.join(out, "values.md")))
        md = rt(os.path.join(out, "values.md"))
        self.assertIn("1000 × 2 (INFERRED, doc §3)", md)
        self.assertIn(FG.INFERRED_NOTE, " ".join(tx))                       # footer note added (one key, all forms)
        bad = copy.deepcopy(f)
        bad["panels"][1]["constant"]["base"].pop("source")
        rc, _, err = run_cli("check", "--spec", put_spec(spec_of(bad), "const-nosource.json"))
        self.assertEqual(rc, 2, err)
        self.assertIn("source", err)

    # ---------------------------------------------------------------- dumbbell_pair
    def test_dumbbell_cold_warm(self):
        sp, out, _ = self.render(fig_dumbbell(), "dumbbell")
        k, tx = self.marks(os.path.join(out, "D1.svg"))
        self.assertEqual(len(k["point-from"]), 2)
        self.assertEqual(len(k["point-to"]), 1)
        self.assertEqual(k["point-from"][0].get("fill"), "var(--surface)")  # hollow = from (cold)
        self.assertNotEqual(k["point-to"][0].get("fill"), "var(--surface)")
        self.assertEqual(len(k["connector"]), 1)
        self.assertEqual(len(k["rep-dot"]), 3 + 3 + 4)                     # q8 label excluded by `labels`
        joined = " | ".join(tx)
        for t in ("10.00 → 1.00 s", "10.0× (derived)", "20.00 s", "cold only", "cold", "warm"):
            self.assertIn(t, joined)
        self.assertNotIn("5.00", joined)
        self.coverage(sp)
        assert_inside_preset(self, os.path.join(out, "D1-feed.svg"))
        # delta mismatch -> 5
        f = fig_dumbbell()
        f["delta"]["expect"]["1000"] = "13.7×"
        rc, _, err = run_cli("check", "--spec", put_spec(spec_of(f), "dumbbell-bad.json"))
        self.assertEqual(rc, 5, err)
        self.assertIn("expected '13.7×', computed '10.0×'", err)
        # a label_prefix would pull in pf-cr1000-q8, whose label has no x: refused, not silently dropped
        f = fig_dumbbell()
        f["series"][0] = {"name": "cold", "source": "w", "label_prefix": "pf-cr", "color": "accent1"}
        rc, _, err = run_cli("check", "--spec", put_spec(spec_of(f), "dumbbell-prefix.json"))
        self.assertEqual(rc, 2, err)
        self.assertIn("pf-cr1000-q8", err)
        f = fig_dumbbell(series=fig_dumbbell()["series"][:1])
        rc, _, err = run_cli("check", "--spec", put_spec(spec_of(f), "dumbbell-one.json"))
        self.assertEqual(rc, 2, err)
        self.assertIn("exactly 2 series", err)

    def test_dumbbell_categorical_scores_0_100(self):
        sp, out, _ = self.render(fig_scores(), "scores")
        k, tx = self.marks(os.path.join(out, "Q1.svg"))
        self.assertEqual(len(k["point-from"]), 2)
        self.assertEqual(len(k["point-to"]), 2)
        self.assertEqual(len(k["rep-dot"]), 8)                               # per-rep means, 2 reps x 2 states x 2
        joined = " | ".join(tx)
        for t in ("cfg-a", "cfg-b", "27.5 → 75.0", "20.0 → 65.0", "+47.5 pts (derived)", "+45.0 pts (derived)",
                  "100", "score (0–100)"):
            self.assertIn(t, joined)
        md = self.coverage(sp)
        self.assertIn("mean of 2 per-rep means", md)
        self.assertIn("×100", md)

    # ---------------------------------------------------------------- dot_strip
    def test_dot_strip_mean_tick_ref_line_client_decode(self):
        sp, out, _ = self.render(fig_strip(), "strip")
        k, tx = self.marks(os.path.join(out, "S1.svg"))
        self.assertEqual(len(k["rep-dot"]), 6)
        self.assertTrue(all(d.get("data-provenance") == "INFERRED" for d in k["rep-dot"]))
        self.assertEqual(len(k["mean-tick"]), 2)
        self.assertEqual(len(k["ref-line"]), 1)
        joined = " | ".join(tx)
        for t in ("10.07 tok/s", "8.00 tok/s", "target 9 tok/s (claimed)", "1k", "2k"):
            self.assertIn(t, joined)
        md = self.coverage(sp)
        self.assertIn("(gen_tokens − 1) / (total_s − ttft_s)", md)
        assert_inside_preset(self, os.path.join(out, "S1-feed.svg"))

    # ---------------------------------------------------------------- stacked_split
    def test_stacked_split_totals(self):
        sp, out, _ = self.render(fig_split(), "split")
        k, tx = self.marks(os.path.join(out, "T1.svg"))
        self.assertEqual(len(k["segment"]), 8)                               # 2 segments x 2 series x 2 x
        joined = " | ".join(tx)
        for t in ("11.0 s", "14.7 s", "3.5 s", "7.0 s", "prompt (TTFT)", "generation"):
            self.assertIn(t, joined)
        self.coverage(sp)
        assert_inside_preset(self, os.path.join(out, "T1-feed.svg"))
        f = fig_split()
        f["total"]["expect"]["base"]["1000"] = "11.1"
        rc, _, err = run_cli("check", "--spec", put_spec(spec_of(f), "split-bad.json"))
        self.assertEqual(rc, 5, err)
        f = fig_split()
        f["total"]["metric"] = "prefill_tok_s"                               # segments do not add up to it
        f["total"].pop("expect")
        rc, _, err = run_cli("check", "--spec", put_spec(spec_of(f), "split-sum.json"))
        self.assertEqual(rc, 2, err)
        self.assertIn("do not add up", err)

    # ---------------------------------------------------------------- crossing
    def test_crossing_model_lines(self):
        sp, out, _ = self.render(fig_cross(), "cross")
        k, tx = self.marks(os.path.join(out, "X1.svg"))
        self.assertEqual(len(k["model-line"]), 4)
        self.assertTrue(all(l.get("stroke-dasharray") for l in k["model-line"]))
        self.assertEqual(len(k["crossing"]), 2)
        self.assertEqual(len(k["point"]), 4)                                 # measured means at n = 101
        joined = " | ".join(tx)
        for t in ("pays after ~7 tokens (derived)", "pays after ~10 tokens (derived)", "11.0 s", "3.5 s",
                  "14.7 s", "7.0 s"):
            self.assertIn(t, joined)
        md = self.coverage(sp)
        self.assertIn("T(n) = TTFT + (n − 1) / decode", md)
        f = fig_cross()
        f["annotations"][0]["expect"] = "6"
        rc, _, err = run_cli("check", "--spec", put_spec(spec_of(f), "cross-bad.json"))
        self.assertEqual(rc, 5, err)
        self.assertIn("expected '6', computed '7'", err)


class DerivedTest(unittest.TestCase):
    """The K5 registry, called directly on rows."""

    def rows(self, lab):
        tt, gt, dec, pf = TIMING[lab]
        return [{"label": lab, "rep": i, "ttft_s": tt[i], "total_s": tt[i] + gt[i], "gen_tokens": GEN,
                 "decode_tok_s": dec[i]} for i in range(3)]

    def test_registry_names(self):
        for n in ("client_decode", "gen_time", "step_ms", "rate_model", "ratio", "difference", "pct_change",
                  "crossing"):
            self.assertIn(n, FG.DERIVED)
            self.assertTrue(FG.DERIVED[n].formula)

    def test_cell_series(self):
        r = self.rows("c-1000")
        c = FG.DERIVED["client_decode"].fn(r, {"stat": "mean"}, "base")
        self.assertAlmostEqual(c["value"], (10 + 100 / 9 + 100 / 11) / 3)
        self.assertEqual(len(c["dots"]), 3)
        self.assertAlmostEqual(FG.DERIVED["gen_time"].fn(r, {"stat": "mean"}, "base")["value"], 10.0)
        self.assertAlmostEqual(FG.DERIVED["gen_time"].fn(r, {"stat": "max"}, "base")["value"], 11.0)
        pan = {"stat": "mean", "of": "decode_tok_s",
               "constant": {"base": {"value": 2.0, "provenance": "INFERRED", "source": "doc"}}}
        s = FG.DERIVED["step_ms"].fn(r, pan, "base")
        self.assertAlmostEqual(s["value"], 200.0)
        self.assertIn("1000 × 2", s["stat_text"])
        pan["of"] = "client_decode"
        self.assertAlmostEqual(FG.DERIVED["step_ms"].fn(r, pan, "base")["value"],
                               2000 / ((10 + 100 / 9 + 100 / 11) / 3))
        m = FG.DERIVED["rate_model"].fn(r, {"stat": "mean", "n": [1, GEN]}, "base")
        b = (10 + 100 / 9 + 100 / 11) / 3
        self.assertAlmostEqual(m["model"]["a"], 1.0)
        self.assertAlmostEqual(m["model"]["b"], b)
        self.assertAlmostEqual(m["value"], 1.0 + (GEN - 1) / b)
        with self.assertRaises(FG.SpecError):
            FG.DERIVED["step_ms"].fn(r, {"stat": "mean"}, "base")          # no constant

    def test_pair_series(self):
        sp = put_spec(spec_of(fig_cross(), fig_paired()), "pairs.json")
        make_repo() if not os.path.exists(os.path.join(REPO, SRC_C)) else None
        D = FG.load(sp)
        X, P = D["figures"]
        b = (10 + 100 / 9 + 100 / 11) / 3
        cr = FG.DERIVED["crossing"].fn(X, 0, ["base", "flag"], 1000)
        self.assertAlmostEqual(cr["value"], 1 + 0.5 / (1 / b - 1 / 50))
        cr2 = FG.DERIVED["crossing"].fn(X, 0, ["base", "flag"], 2000)
        self.assertAlmostEqual(cr2["value"], 1 + 0.8 / (1 / 8 - 1 / 25))
        self.assertAlmostEqual(FG.DERIVED["ratio"].fn(P, 0, ["flag", "base"], 1000)["value"], 5.0)
        self.assertAlmostEqual(FG.DERIVED["difference"].fn(P, 0, ["flag", "base"], 1000)["value"], 40.0)
        self.assertAlmostEqual(FG.DERIVED["pct_change"].fn(P, 1, ["flag", "base"], 1000)["value"], -20.0)
        with self.assertRaises(FG.SpecError):
            FG.DERIVED["crossing"].fn(P, 0, ["base", "flag"], 1000)         # not a rate_model panel

    @classmethod
    def setUpClass(cls):
        make_repo()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(SCRATCH, ignore_errors=True)


class ReviewFixesTest(unittest.TestCase):
    """The review of 2026-11-24 (59-opus-review-figure-tools): a figure never prints or omits something silently.
    A spec item the form cannot draw, a value it cannot place or an input it does not use is a spec error."""

    @classmethod
    def setUpClass(cls):
        make_repo()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(SCRATCH, ignore_errors=True)

    def rc_of(self, fig, name, *extra, cmd="check"):
        rc, _, err = run_cli(cmd, "--spec", put_spec(spec_of(fig), f"rv-{name}.json"), *extra)
        return rc, err

    def refused(self, fig, name, needle):
        rc, err = self.rc_of(fig, name)
        self.assertEqual(rc, 2, (name, err))
        self.assertIn(needle, err, name)

    # ---- 1: items a form does not draw are refused, per form
    def test_01_items_the_form_does_not_draw_are_refused(self):
        note = {"panel": 0, "series": "base", "x": 1000, "text": "note (MEASURED)"}
        tick = {"panel": 0, "series": "base", "x": 1000, "value": 9, "label": "tick (CLAIMED)"}
        line = {"panel": 0, "value": 40, "label": "line 40 (CLAIMED)"}
        ratio = {"panel": 0, "x": 1000, "derive": {"fn": "ratio", "of": ["cold", "warm"]}, "fmt": "{:.1f}×",
                 "text": "{value} (INFERRED)", "expect": "10.0×"}
        self.refused(fig_strip(annotations=[note]), "strip-note", "dot_strip does not draw a written annotation")
        self.refused(fig_strip(refs=[tick]), "strip-tick", "dot_strip does not draw a reference tick")
        self.refused(fig_dumbbell(annotations=[ratio]), "dumb-ratio", "dumbbell_pair does not draw a derived annotation")
        self.refused(fig_dumbbell(refs=[line]), "dumb-line", "dumbbell_pair does not draw a reference line")
        self.assertEqual(self.rc_of(fig_split(annotations=[note]), "split-note")[0], 0)   # drawn since 2026-11-24
        self.refused(fig_split(annotations=[ratio]), "split-ratio", "'of' must name two series")
        self.refused(fig_split(refs=[line]), "split-line", "stacked_split does not draw a reference line")
        self.refused(fig_cross(annotations=fig_cross()["annotations"] + [note]), "cross-note",
                     "crossing does not draw a written annotation")
        self.refused(fig_cross(refs=[line]), "cross-line", "crossing does not draw a reference line")
        dup = fig_cross()
        dup["annotations"].append(copy.deepcopy(dup["annotations"][0]))
        self.refused(dup, "cross-dup", "two crossing annotations at x 1000")
        # form-specific panel keys the form does not use
        f = fig_split()
        f["panels"][1]["reps"] = "dots"
        self.refused(f, "split-reps", "stacked_split does not use panel key 'reps'")
        f = fig_cross()
        f["panels"][0]["domain"] = [0, 30]
        self.refused(f, "cross-domain", "crossing does not use panel key 'domain'")
        f = fig_paired()
        f["panels"][0]["color"] = "accent2"
        self.refused(f, "paired-color", "paired_bars does not use panel key 'color'")
        f = fig_strip()
        f["panels"][0]["reps"] = "none"
        self.refused(f, "strip-repsnone", "dot_strip always draws the dots")
        self.refused(fig_paired(missing_text="gone"), "paired-missing", "'missing_text' belongs to the dumbbell_pair")
        f = fig_paired()
        f["x"]["labels"] = {"1000": "one"}
        self.refused(f, "paired-xlabels", "x.labels is for a categorical x")
        # what paired_bars draws still passes
        line1 = {"panel": 1, "value": 300, "label": "line (CLAIMED)"}
        rc, err = self.rc_of(fig_paired(refs=[tick, line1], annotations=fig_paired()["annotations"] + [note]),
                             "paired-all")
        self.assertEqual(rc, 0, err)

    def test_01_post_draw_completeness_guard(self):
        """Belt and braces: if a form accepted an item and did not draw it, build() refuses (exit 2)."""
        fs = FG.FORMS["dot_strip"]
        saved = fs.items
        fs.items = saved | {"written annotation"}
        try:
            note = {"panel": 0, "series": "base", "x": 1000, "text": "note (MEASURED)"}
            rc, err = self.rc_of(fig_strip(annotations=[note]), "guard")
        finally:
            fs.items = saved
        self.assertEqual(rc, 2, err)
        self.assertIn("is not drawn", err)
        self.assertIn("note (MEASURED)", err)

    # ---- 2: an annotation or a ref tick at an x the figure does not have
    def test_02_item_x_not_in_figure_is_refused(self):
        note = {"panel": 0, "series": "base", "x": 1001, "text": "lost note (MEASURED)"}
        self.refused(fig_paired(annotations=[note]), "typox-note", "x 1001 is not an x of the figure")
        tick = {"panel": 0, "series": "base", "x": 1001, "value": 9, "label": "lost tick (CLAIMED)"}
        self.refused(fig_paired(refs=[tick]), "typox-tick", "x 1001 is not an x of the figure")
        f = fig_paired()
        f["x"]["values"] = [2000]
        f["feed"]["x"] = [2000]
        for k in ("decode_tok_s", "prefill_tok_s"):
            for s in f["expect"][k].values():
                s.pop("1000")
        self.refused(f, "xvals-derived", "x 1000 is not an x of the figure")
        # a ref tick on a series with no rows at that x would be skipped with the missing bar: refused
        g = fig_paired()
        g["series"][0]["label_prefix"] = "c-2"
        for k in ("decode_tok_s", "prefill_tok_s"):
            g["expect"][k]["base"].pop("1000")
        g["annotations"] = []
        self.refused(g, "tick-norows", "has no value at x 1000")
        # hiding an annotated x in the feed is fine
        h = fig_paired(annotations=fig_paired()["annotations"] + [dict(note, x=2000, text="2k note (MEASURED)")])
        rc, err = self.rc_of(h, "feed-hides")
        self.assertEqual(rc, 0, err)

    # ---- 3: negative values in a zero-based bar form
    def test_03_negative_bar_values_refused(self):
        f = fig_paired()
        f["panels"][0]["scale"] = -1
        f["expect"].pop("decode_tok_s")
        self.refused(f, "neg-bars", "use dot_strip")
        g = fig_split()
        g.pop("total")
        g["panels"][0]["scale"] = -1
        g["expect"].pop("ttft_s")
        self.refused(g, "neg-split", "use dot_strip")
        s = fig_strip()                                      # a dot strip may go below zero
        s["panels"][0]["scale"] = -1
        s["expect"] = {"client_decode": {"base": {"1000": "-10.07", "2000": "-8.00"}}}
        s["refs"] = [{"panel": 0, "value": -9, "label": "target -9 tok/s (CLAIMED)"}]
        s["alt"] = "Dot strip, two rows: means -10.07 and -8.00, a target line at -9."
        s["feed"]["alt"] = "Means -10.07 and -8.00."
        rc, err = self.rc_of(s, "neg-strip")
        self.assertEqual(rc, 0, err)

    # ---- 4: --only rewrites values.md/sources.json: it needs --out
    def test_04_only_needs_out(self):
        sp = put_spec(spec_of(fig_paired(), fig_strip()), "rv-two.json")
        img = os.path.join(SPEC_DIR, "img-two")
        rc, _, err = run_cli("render", "--spec", sp, "--out", img)
        self.assertEqual(rc, 0, err)
        before = {n: rb(os.path.join(img, n)) for n in os.listdir(img)}
        rc, _, err = run_cli("render", "--spec", sp, "--only", "P1")
        self.assertEqual(rc, 2, err)
        self.assertIn("--only", err)
        self.assertIn("--out", err)
        self.assertFalse(os.path.exists(os.path.join(SPEC_DIR, "img")))         # the default out: untouched
        self.assertEqual({n: rb(os.path.join(img, n)) for n in os.listdir(img)}, before)
        rc, _, err = run_cli("render", "--spec", sp, "--only", "P1", "--out", os.path.join(SCRATCH, "out-only"))
        self.assertEqual(rc, 0, err)
        self.assertEqual(run_cli("check", "--spec", sp, "--only", "P1")[0], 0)

    # ---- 5: stale outputs are removed; the SVG path is staged too
    def test_05_stale_outputs_removed(self):
        out = os.path.join(SCRATCH, "out-stale")
        rc, _, err = run_cli("render", "--spec", put_spec(spec_of(fig_paired(), fig_strip()), "rv-st1.json"),
                             "--out", out)
        self.assertEqual(rc, 0, err)
        for n in ("P1-2x.png", "P1-feed-1080x1350.png"):     # PNGs of an earlier --png run
            write(os.path.join(out, n), "png")
        write(os.path.join(out, "hand-made.svg"), "<svg/>")  # not ours: kept
        f = fig_paired()
        f.pop("feed")
        rc, so, err = run_cli("render", "--spec", put_spec(spec_of(f), "rv-st2.json"), "--out", out)
        self.assertEqual(rc, 0, err)
        self.assertEqual(sorted(os.listdir(out)),
                         ["P1-table.md", "P1.svg", "hand-made.svg", "sources.json", "values.md"])
        self.assertIn("removed stale", so)
        self.assertIn("S1.svg", so)
        src = json.loads(rt(os.path.join(out, "sources.json")))
        self.assertEqual(sorted(o["path"] for o in src["outputs"]), ["P1-table.md", "P1.svg"])

    def test_05_write_failure_leaves_out_untouched(self):
        out = os.path.join(SCRATCH, "out-oserror")
        orig = FG.values_md

        def boom(*a, **k):
            raise OSError(28, "No space left on device")
        FG.values_md = boom
        try:
            rc, _, err = run_cli("render", "--spec", put_spec(spec_of(fig_paired()), "rv-oserr.json"), "--out", out)
        finally:
            FG.values_md = orig
        self.assertEqual(rc, 1, err)
        self.assertIn("nothing written", err)
        self.assertFalse(os.path.exists(out))
        d = os.path.join(HERE, "tmp")
        self.assertEqual([n for n in os.listdir(d) if n.startswith("figures-stage-")], [])

    # ---- 6: a cell pooling request and aggregate rows
    def test_06_mixed_kind_rows_refused(self):
        s = base_spec()
        s["figures"][0].pop("where")
        s["figures"][0]["panels"][0]["metric"] = "prompt_tokens"
        s["figures"][0].pop("expect")
        rc, _, err = run_cli("check", "--spec", put_spec(s, "rv-nowhere.json"))
        self.assertEqual(rc, 2, err)
        self.assertIn("mixes kind=", err)
        self.assertIn("where", err)

    # ---- 7: rep_mean over rows without the rep field
    def test_07_rep_mean_missing_rep_field(self):
        f = fig_scores()
        f["panels"][0]["rep_field"] = "seed"
        self.refused(f, "repmissing", "no 'seed'")
        with self.assertRaises(FG.SpecError):
            FG.compute_stat([{"v": 1.0}, {"v": 2.0}], "v", "rep_mean", rep_field="seed")

    # ---- 8: a bar form starts at zero
    def test_08_bar_domain_must_include_zero(self):
        f = fig_paired()
        f["panels"][0]["domain"] = [5, 60]
        self.refused(f, "dom-bars", "domain must start at or below 0")
        g = fig_split()
        g["panels"][0]["domain"] = [1, 20]
        self.refused(g, "dom-split", "domain must start at or below 0")
        q = fig_scores()
        q["panels"][0]["domain"] = [10, 100]                # a dumbbell may zoom
        rc, err = self.rc_of(q, "dom-dumb")
        self.assertEqual(rc, 0, err)

    # ---- 9: stat n with dots
    def test_09_n_with_dots_refused(self):
        f = fig_paired()
        f["panels"][0]["stat"] = "n"
        f["expect"].pop("decode_tok_s")
        self.refused(f, "nstat", "stat 'n' counts rows")
        g = fig_strip()                                      # dot_strip always draws its dots
        g["panels"][0].pop("reps")
        g["panels"][0]["stat"] = "n"
        g["expect"] = {}
        self.refused(g, "nstat-strip", "stat 'n' counts rows")

    # ---- 10: a series that matches no row
    def test_10_series_without_rows_refused(self):
        f = fig_paired()
        f["series"][1]["label_prefix"] = "zz-"
        f["expect"] = {}
        f["annotations"] = []
        self.refused(f, "noseries", "series 'flag' matches no row")

    # ---- 11: wrong JSON types are spec errors, not tracebacks
    def test_11_bad_types_exit_2(self):
        cases = {
            "where": lambda f: f.update(where="kind=request"),
            "x": lambda f: f.update(x="label"),
            "series[0]": lambda f: f["series"].__setitem__(0, "base"),
            "panels[0]": lambda f: f["panels"].__setitem__(0, "decode_tok_s"),
            "feed": lambda f: f.update(feed="feed-1x1"),
            "annotations": lambda f: f.update(annotations={"x": 1000}),
            "refs[0]": lambda f: f.update(refs=[5]),
            "prefix": lambda f: f.update(prefix=["c-"]),
            "expect": lambda f: f.update(expect=["10.0"]),
            "short_labels": lambda f: f.update(short_labels=["a"]),
        }
        for needle, fn in cases.items():
            f = fig_paired()
            fn(f)
            rc, err = self.rc_of(f, "badtype")
            self.assertEqual(rc, 2, (needle, err))
            self.assertIn(needle, err, needle)
        rc, _, err = run_cli("check", "--spec", put_spec({"sources": {"c": SRC_C}, "figures": ["P1"]}, "rv-bt.json"))
        self.assertEqual(rc, 2, err)

    # ---- 12: two x values printing the same text
    def test_12_x_text_collision_refused(self):
        f = fig_paired()
        f["x"]["scale"] = 0.0001                             # 1000 -> "0k", 2000 -> "0k"
        self.refused(f, "xcollide", "print the same x text")
        g = fig_paired(short_labels={"1k": "k", "2k": "k"})
        self.refused(g, "xcollide-short", "print the same x text")


def text_boxes(path):
    """[(text, x0, x1, x_attr, anchor, y)] of every <text> in an SVG (the svgkit width estimate)."""
    root, _ = svg_texts(path)
    out = []
    for t in root.iter(SVG_NS + "text"):
        s = "".join(t.itertext())
        fs = float(t.get("font-size"))
        w = (SK.text_wb if t.get("font-weight") == "600" or t.get("class") == "t" else SK.text_w)(s, fs)
        x, a = float(t.get("x")), t.get("text-anchor")
        x0 = x - (w if a == "end" else w / 2 if a == "middle" else 0)
        out.append((s, x0, x0 + w, x, a, float(t.get("y"))))
    return out


class FigureToolFixesTest(unittest.TestCase):
    """The S5.4 figure review (64-opus-facts / 65-opus-reader, fixes owner-approved 2026-11-24): reference marks
    out of the INFERRED style, one INFERRED key, a value column beside rep dots, stacked_split annotations,
    crossing axis titles and legend from the spec, a true minus."""

    @classmethod
    def setUpClass(cls):
        make_repo()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(SCRATCH, ignore_errors=True)

    def render(self, fig, name):
        sp = put_spec(spec_of(fig), f"fx-{name}.json")
        out = os.path.join(SCRATCH, "out-fx-" + name)
        rc, _, err = run_cli("render", "--spec", sp, "--out", out)
        self.assertEqual(rc, 0, err)
        return sp, out

    def rc_of(self, fig, name):
        rc, _, err = run_cli("check", "--spec", put_spec(spec_of(fig), f"fx-{name}.json"))
        return rc, err

    def kinds(self, path):
        root, tx = svg_texts(path)
        k = {}
        for e in root.iter():
            if e.get("data-kind"):
                k.setdefault(e.get("data-kind"), []).append(e)
        return k, tx

    # ---- 1: reference marks, the INFERRED convention and its key
    def test_1_refs_solid_and_print_their_provenance(self):
        f = fig_strip(refs=[{"panel": 0, "value": 9, "label": "target 9 tok/s", "provenance": "CLAIMED"}])
        sp, out = self.render(f, "ref-prov")
        k, tx = self.kinds(os.path.join(out, "S1.svg"))
        self.assertIsNone(k["ref-line"][0].get("stroke-dasharray"))          # not the INFERRED (dashed) style
        self.assertEqual(k["ref-line"][0].get("stroke"), "var(--ink2)")
        self.assertIn("target 9 tok/s (claimed)", tx)                         # provenance printed, as a plain word
        md = rt(os.path.join(out, "values.md"))
        self.assertTrue(any(l.startswith("| target 9 tok/s (CLAIMED) |") for l in md.splitlines()), md)
        # a label that already carries its tag is printed as written (no second tag)
        _, out = self.render(fig_strip(), "ref-tagged")
        _, tx = self.kinds(os.path.join(out, "S1.svg"))
        self.assertIn("target 9 tok/s (claimed)", tx)
        self.assertFalse(any("(claimed) (claimed)" in t for t in tx))
        # an INFERRED ref is no longer drawn in the INFERRED style, so its label carries the tag too
        g = fig_paired(refs=[{"panel": 0, "series": "base", "x": 1000, "value": 8, "label": "floor 8",
                              "provenance": "INFERRED"}])
        _, out = self.render(g, "ref-inf")
        k, tx = self.kinds(os.path.join(out, "P1.svg"))
        self.assertIn("floor 8 (derived)", tx)
        self.assertIsNone(k["ref-tick"][0].get("stroke-dasharray"))
        self.assertEqual(k["ref-tick"][0].get("stroke"), "var(--ink2)")

    def test_1_one_inferred_key_for_every_form(self):
        note = FG.INFERRED_NOTE
        self.assertEqual(note, "dashed or hollow marks = derived (computed, not measured)")
        for word in ("dashed", "hollow", "derived"):
            self.assertIn(word, note)
        self.assertNotIn("dashed/lighter =", note)                           # the old key covered dashed refs
        inf = fig_paired()
        inf.pop("feed")
        inf["panels"] = [inf["panels"][0], {"id": "step", "derived": "step_ms", "of": "decode_tok_s", "stat": "mean",
                                            "fmt": "{:.0f}", "unit": "ms", "label": "time per step",
                                            "constant": {"value": 2.0, "provenance": "INFERRED", "source": "doc"}}]
        inf["expect"] = {"decode_tok_s": inf["expect"]["decode_tok_s"]}
        cross = fig_cross(footer="synthetic campaign c1")
        for fig, name in ((fig_strip(), "S1"), (inf, "P1"), (fig_split(), "T1"), (cross, "X1")):
            _, out = self.render(fig, f"key-{name}")
            _, tx = self.kinds(os.path.join(out, f"{name}.svg"))
            self.assertIn(note, " ".join(tx), name)

    def test_1_dot_strip_mean_ticks_solid_dots_hollow(self):
        _, out = self.render(fig_strip(), "ticks")
        k, _ = self.kinds(os.path.join(out, "S1.svg"))
        for t in k["mean-tick"]:
            self.assertIsNone(t.get("stroke-dasharray"))
            self.assertEqual(t.get("data-provenance"), "INFERRED")
        self.assertTrue(all(d.get("fill") == "var(--surface)" for d in k["rep-dot"]))

    def test_1_measured_rep_dots_are_never_hollow(self):
        _, out = self.render(fig_dumbbell(), "dumb-dots")
        k, _ = self.kinds(os.path.join(out, "D1.svg"))
        for d in k["rep-dot"]:
            self.assertNotEqual(d.get("fill"), "var(--surface)")             # hollow = INFERRED in every form
            self.assertIsNone(d.get("data-provenance"))
        self.assertEqual(k["point-from"][0].get("fill"), "var(--surface)")   # the from/to state markers stay

    # ---- 2: printed values beside rep dots and reference lines
    def column(self, path, texts):
        b = {t[0]: t for t in text_boxes(path)}
        got = [b[t] for t in texts]
        self.assertEqual(len({(t[3], t[4]) for t in got}), 1, got)           # one value column: same x, same anchor
        return min(t[1] for t in got)

    def test_2_dot_strip_values_in_a_column_right_of_dots_and_refs(self):
        _, out = self.render(fig_strip(), "col-strip")
        p = os.path.join(out, "S1.svg")
        k, _ = self.kinds(p)
        left = self.column(p, ["10.07 tok/s", "8.00 tok/s"])
        line_x = float(k["ref-line"][0].get("x1"))
        far = max(float(d.get("cx")) + float(d.get("r")) for d in k["rep-dot"] + k["mean-tick"]
                  if d.get("cx")) if k["rep-dot"] else 0
        self.assertGreater(left, line_x)
        self.assertGreater(left, far)
        _, fout = self.render(fig_strip(), "col-strip-feed")
        self.column(os.path.join(fout, "S1-feed.svg"), ["10.07 tok/s", "8.00 tok/s"])

    def test_2_paired_bars_values_in_a_column_when_the_panel_has_dots(self):
        _, out = self.render(fig_paired(), "col-paired")
        p = os.path.join(out, "P1.svg")
        k, _ = self.kinds(p)
        left = self.column(p, ["10.0", "8.0", "50.0", "25.0"])
        dots = [d for d in k["rep-dot"] if d.get("data-panel") == "decode_tok_s"]
        self.assertGreater(left, max(float(d.get("cx")) + float(d.get("r")) for d in dots))
        self.column(p, ["1,000", "900", "800", "700"])

    def test_2_paired_bars_without_dots_keeps_bar_end_labels_unless_a_ref_crosses(self):
        f = fig_paired()
        f["panels"][1].pop("reps")                                           # prefill: no dots, no refs
        _, out = self.render(f, "col-nodots")
        p = os.path.join(out, "P1.svg")
        k, _ = self.kinds(p)
        b = {t[0]: t for t in text_boxes(p)}
        for v, s, x in (("1,000", "base", "1000"), ("700", "flag", "2000")):
            bar = [e for e in k["bar"] if e.get("data-panel") == "prefill_tok_s" and e.get("data-series") == s
                   and e.get("data-x") == x][0]
            self.assertAlmostEqual(b[v][1], float(bar.get("x")) + float(bar.get("width")) + 6, delta=0.2)
        g = fig_paired(refs=[{"panel": 0, "value": 12, "label": "line 12 (CLAIMED)"}], annotations=[])
        g["panels"] = [dict(g["panels"][0])]
        g["panels"][0].pop("reps")
        g["expect"] = {"decode_tok_s": g["expect"]["decode_tok_s"]}
        g["feed"]["panels"] = [0]
        _, out = self.render(g, "col-refcross")
        p = os.path.join(out, "P1.svg")
        k, _ = self.kinds(p)
        left = self.column(p, ["10.0 tok/s", "8.0 tok/s", "50.0 tok/s", "25.0 tok/s"])
        self.assertGreater(left, float(k["ref-line"][0].get("x1")))
        # review 68 #1: a line in the 6 px between a bar end and its value (50.0 bar, line at 50.5) also switches the
        # panel to the column; the value never lands on the far side of a line it is below
        g["refs"] = [{"panel": 0, "value": 50.5, "label": "line 50.5 (CLAIMED)"}]
        _, out = self.render(g, "col-refgap")
        p = os.path.join(out, "P1.svg")
        k, _ = self.kinds(p)
        left = self.column(p, ["10.0 tok/s", "8.0 tok/s", "50.0 tok/s", "25.0 tok/s"])
        self.assertGreater(left, float(k["ref-line"][0].get("x1")))

    # ---- 3: stacked_split annotations
    def split_note(self, **kw):
        a = {"panel": 0, "series": "flag", "x": 1000, "derive": {"fn": "difference", "of": ["flag", "base"]},
             "fmt": "+{:.2f} s", "text": "{value} prompt", "expect": "+0.50 s"}
        a.update(kw)
        return a

    def test_3_stacked_split_draws_annotations(self):
        written = {"panel": 0, "series": "base", "x": 2000, "text": "slowest prompt (MEASURED)"}
        f = fig_split(annotations=[self.split_note(), written])
        sp, out = self.render(f, "split-note")
        joined = " | ".join(self.kinds(os.path.join(out, "T1.svg"))[1])
        self.assertIn("+0.50 s prompt (derived)", joined)
        self.assertIn("slowest prompt (measured)", joined)
        md = rt(os.path.join(out, "values.md"))
        row = [l for l in md.splitlines() if l.startswith("| +0.50 s prompt (INFERRED) |")]
        self.assertEqual(len(row), 1, md)
        self.assertIn("ok (+0.50 s)", row[0])
        self.assertIn("difference", row[0])
        assert_inside_preset(self, os.path.join(out, "T1-feed.svg"))
        _, ftx = self.kinds(os.path.join(out, "T1-feed.svg"))
        self.assertIn("+0.50 s prompt (derived)", " | ".join(ftx))
        rc, err = self.rc_of(fig_split(annotations=[self.split_note(expect="+0.40 s")]), "split-bad")
        self.assertEqual(rc, 5, err)
        self.assertIn("expected '+0.40 s', computed '+0.50 s'", err)
        for bad, needle in (({"series": "nope"}, "unknown series 'nope'"), ({"panel": 5}, "panel 5 out of range"),
                            ({"x": 1500}, "x 1500 is not an x of the figure"),
                            ({"derive": {"fn": "ratio", "of": ["flag", "nope"]}}, "'of' must name two series")):
            rc, err = self.rc_of(fig_split(annotations=[self.split_note(**bad)]), "split-badref")
            self.assertEqual(rc, 2, (bad, err))
            self.assertIn(needle, err, bad)
        rc, err = self.rc_of(fig_split(annotations=[{"panel": 0, "series": "base", "x": 1000, "text": "no tag"}]),
                             "split-noprov")
        self.assertEqual(rc, 2, err)
        self.assertIn("provenance", err)
        rc, err = self.rc_of(fig_split(refs=[{"panel": 0, "value": 5, "label": "line (CLAIMED)"}]), "split-ref")
        self.assertEqual(rc, 2, err)                                          # refs: still not drawn by the form

    # ---- 4: crossing axis titles and legend from the spec
    def test_4_crossing_titles_and_legend(self):
        _, out = self.render(fig_cross(), "cross-default")
        tx = self.kinds(os.path.join(out, "X1.svg"))[1]
        self.assertIn("request time (s)", tx)                                 # y title, default from label + unit
        self.assertIn("generated tokens n", tx)                               # x title, no formula hardcoded
        self.assertFalse(any("T(n) =" in t for t in tx), tx)
        self.assertIn("base (estimate, derived)", tx)
        self.assertIn("flag (estimate, derived)", tx)
        self.assertFalse(any("model" in t for t in tx), tx)
        f = fig_cross()
        f["panels"][0].update(y_title="time per request (s)", n_title="reply length (tokens)", line_label="fitted line")
        _, out = self.render(f, "cross-spec")
        tx = self.kinds(os.path.join(out, "X1.svg"))[1]
        for t in ("time per request (s)", "reply length (tokens)", "base (fitted line, derived)"):
            self.assertIn(t, tx)
        self.assertNotIn("request time (s)", tx)
        g = fig_cross()
        g["panels"][1]["y_title"] = "x"
        rc, err = self.rc_of(g, "cross-p1")
        self.assertEqual(rc, 2, err)
        self.assertIn("y_title", err)
        h = fig_paired()
        h["panels"][0]["n_title"] = "n"
        rc, err = self.rc_of(h, "paired-ntitle")
        self.assertEqual(rc, 2, err)
        self.assertIn("does not use panel key 'n_title'", err)

    # ---- 5: a true minus in printed values; expect accepts either minus
    def test_5_true_minus(self):
        self.assertEqual(FG.fmt_value("{:.1f}%", -13.82), "−13.8%")
        self.assertEqual(FG.fmt_value("{:.1f}%", -13.85, "half_up"), "−13.9%")
        self.assertEqual(FG.fmt_value("{:g}", 1e-05), "1e-05")                # an exponent keeps its hyphen
        self.assertEqual(FG.fmt_value("{:g}", -1e-05), "−1e-05")
        self.assertEqual(FG.fmt_value("{:.1f}", 13.8), "13.8")
        pct = {"panel": 1, "series": "flag", "x": 1000, "derive": {"fn": "pct_change", "of": ["flag", "base"]},
               "fmt": "{:.1f}%", "text": "{value} (INFERRED)"}
        for want in ("-20.0%", "−20.0%"):                                # both minus signs match
            f = fig_paired(annotations=[dict(pct, expect=want)])
            sp, out = self.render(f, "minus")
            tx = self.kinds(os.path.join(out, "P1.svg"))[1]
            self.assertIn("−20.0% (derived)", tx)
            self.assertFalse(any("-20.0" in t for t in tx))
        rc, err = self.rc_of(fig_paired(annotations=[dict(pct, expect="-21.0%")]), "minus-bad")
        self.assertEqual(rc, 5, err)
        s = fig_strip()                                                      # a negative cell and its expect
        s["panels"][0]["scale"] = -1
        s["expect"] = {"client_decode": {"base": {"1000": "-10.07", "2000": "−8.00"}}}
        s["refs"] = [{"panel": 0, "value": -9, "label": "target (CLAIMED)"}]
        _, out = self.render(s, "minus-cells")
        tx = self.kinds(os.path.join(out, "S1.svg"))[1]
        self.assertIn("−10.07 tok/s", tx)
        self.assertIn("−8.00 tok/s", tx)
        self.assertTrue(any(t.startswith("−") for t in tx if t.replace("−", "").replace(",", "").isdigit()))

    # ---- review 68 of these fixes (VERDICT minor, owner-approved): #2-#8
    def test_r2_ref_tick_label_stays_out_of_the_value_column(self):
        g = fig_paired(refs=[{"panel": 0, "series": "flag", "x": 2000, "value": 48, "label": "floor 48 (CLAIMED)"}])
        g.pop("feed")                                  # a tick near the axis maximum on a dots (column) panel
        _, out = self.render(g, "tick-col")
        p = os.path.join(out, "P1.svg")
        k, _ = self.kinds(p)
        b = {t[0]: t for t in text_boxes(p)}
        tick_x = float(k["ref-tick"][0].get("x1"))
        lab = b["floor 48 (claimed)"]
        self.assertEqual(lab[4], "end")                # placed left of its tick, not into the column
        self.assertLess(lab[2], tick_x)
        col_left = min(b[t][1] for t in ("10.0", "8.0", "50.0", "25.0"))
        self.assertLess(lab[2], col_left)

    def test_r3_ref_and_note_tags_agree_with_the_provenance_key(self):
        for name, ref in (("clash", {"label": "target 9 (CLAIMED)", "provenance": "MEASURED"}),
                          ("two-tags", {"label": "INFERRED from MEASURED rows: 9"})):
            rc, err = self.rc_of(fig_strip(refs=[dict(ref, panel=0, value=9)]), f"tag-{name}")
            self.assertEqual(rc, 2, (name, err))
            self.assertIn("one provenance", err, name)
        rc, err = self.rc_of(fig_strip(refs=[{"panel": 0, "value": 9, "label": "unCLAIMED target"}]), "tag-word")
        self.assertEqual(rc, 2, err)                   # a tag counts only as a whole word
        self.assertIn("needs its provenance", err)
        note = {"panel": 0, "series": "base", "x": 1000, "text": "floor (CLAIMED)", "provenance": "MEASURED"}
        rc, err = self.rc_of(fig_paired(annotations=[note]), "tag-note")
        self.assertEqual(rc, 2, err)
        self.assertIn("one provenance", err)
        _, out = self.render(fig_strip(refs=[{"panel": 0, "value": 9, "label": "INFERRED from the counters: 9"}]),
                             "tag-one")
        tx = self.kinds(os.path.join(out, "S1.svg"))[1]
        self.assertIn("derived from the counters: 9", tx)       # one tag, named: printed with its plain word
        self.assertFalse(any("(derived)" in t or "INFERRED" in t for t in tx), tx)
        md = rt(os.path.join(out, "values.md"))
        row = [l for l in md.splitlines() if l.startswith("| INFERRED from the counters: 9 |")]
        self.assertEqual(len(row), 1, md)
        self.assertIn("INFERRED", row[0].split("|", 2)[2])
        # the plain words count as tags too: the one-provenance rule fires for a mismatching plain word
        for name, ref in (("plain-clash", {"label": "target 9 (claimed)", "provenance": "MEASURED"}),
                          ("plain-two", {"label": "derived from measured rows: 9"}),
                          ("mixed-two", {"label": "INFERRED from measured rows: 9"})):
            rc, err = self.rc_of(fig_strip(refs=[dict(ref, panel=0, value=9)]), f"tag-{name}")
            self.assertEqual(rc, 2, (name, err))
            self.assertIn("one provenance", err, name)
        note = {"panel": 0, "series": "base", "x": 1000, "text": "floor (measured)", "provenance": "CLAIMED"}
        rc, err = self.rc_of(fig_paired(annotations=[note]), "tag-plain-note")
        self.assertEqual(rc, 2, err)
        self.assertIn("one provenance", err)
        self.assertIn("plain word measured", err)
        # a label naming its tag by the plain word gets no second tag; a whole word only ("unmeasured" names none)
        _, out = self.render(fig_strip(refs=[{"panel": 0, "value": 9, "label": "target 9 (claimed)",
                                              "provenance": "CLAIMED"}]), "tag-plain-ok")
        tx = self.kinds(os.path.join(out, "S1.svg"))[1]
        self.assertIn("target 9 (claimed)", tx)
        self.assertFalse(any("(claimed) (claimed)" in t for t in tx), tx)
        rc, err = self.rc_of(fig_strip(refs=[{"panel": 0, "value": 9, "label": "unmeasured target"}]), "tag-plain-word")
        self.assertEqual(rc, 2, err)
        self.assertIn("needs its provenance", err)

    # ---- plain provenance words for readers (owner 2026-12-03); the strict tags stay in values.md and attributes
    def test_plain_words_on_the_figure_strict_tags_in_values_md(self):
        self.assertEqual(FG.PLAIN, {"MEASURED": "measured", "INFERRED": "derived", "CLAIMED": "claimed"})
        self.assertEqual(FG.reader("x (INFERRED: a / b) · CLAIMED, MEASURED; unCLAIMED"),
                         "x (derived: a / b) · claimed, measured; unCLAIMED")
        f = fig_paired(title="Decode with the flag (MEASURED)", subtitle="bars MEASURED, ratio INFERRED",
                       footer="synthetic campaign c1 · ratios are INFERRED",
                       alt="Paired bars, MEASURED: base 10.0 and 8.0, flag 50.0 and 25.0 tokens per second.")
        sp, out = self.render(f, "plain")
        for name in ("P1.svg", "P1-feed.svg"):
            raw = rt(os.path.join(out, name))
            # what a reader sees: no upper-case tag outside data-provenance attributes and the author's alt (<desc>)
            seen = re.sub(r'data-provenance="[A-Z]+"', "", re.sub(r"<desc[^>]*>.*?</desc>", "", raw, flags=re.S))
            self.assertIsNone(FG.TAG_RE.search(seen), (name, FG.TAG_RE.findall(seen)))
        root, tx = svg_texts(os.path.join(out, "P1.svg"))
        joined = " | ".join(tx)
        self.assertIn("5.0× (derived: 50.0 / 10.0)", joined)              # a derived annotation: (derived)
        self.assertIn("floor 8 (claimed)", joined)                       # a CLAIMED reference: (claimed)
        self.assertIn("Decode with the flag (measured)", joined)         # spec texts: the plain word in place
        self.assertIn("bars measured, ratio derived", joined)
        self.assertIn("ratios are derived", " ".join(tx))
        self.assertEqual(root.find(SVG_NS + "title").text, "Decode with the flag (measured)")
        self.assertIn("MEASURED:", root.find(SVG_NS + "desc").text)      # the alt text stays as written
        tips = " ".join(t.text or "" for t in root.iter(SVG_NS + "title"))
        self.assertIn("measured", tips)                                  # tooltips print the plain word too
        self.assertIsNone(FG.TAG_RE.search(tips.replace(root.find(SVG_NS + "title").text, "")), tips)
        md = rt(os.path.join(out, "values.md"))                          # strict: the upper-case tags
        for t in ("| 5.0× (INFERRED: 50.0 / 10.0) |", "| floor 8 (CLAIMED) |", "| MEASURED |", "| INFERRED |"):
            self.assertIn(t, md)
        self.assertNotIn("(derived", md)
        twin = rt(os.path.join(out, "P1-table.md"))                      # embedded for readers: plain words
        self.assertIn("5.0× (derived: 50.0 / 10.0) | derived |", twin)
        self.assertIsNone(FG.TAG_RE.search(twin), twin)
        self.assertIn("| 5.0× (INFERRED: 50.0 / 10.0) | INFERRED |", md)  # values.md keeps its own twin strict
        src = rt(os.path.join(out, "sources.json"))
        self.assertNotIn("derived", src.replace('"derived"', ""))        # sources.json: nothing folded

    def test_plain_words_expect_and_appended_tags(self):
        # an expect written with the upper-case tag still matches (both sides compared as the reader sees them)
        self.assertTrue(FG.same_printed("5.0× INFERRED", "5.0× INFERRED"))
        self.assertTrue(FG.same_printed("5.0× INFERRED", "5.0× derived"))
        self.assertTrue(FG.same_printed("-1.0 (CLAIMED)", "−1.0 (claimed)"))
        self.assertFalse(FG.same_printed("5.0× CLAIMED", "5.0× derived"))
        ann = {"panel": 0, "series": "flag", "x": 1000, "derive": {"fn": "ratio", "of": ["flag", "base"]},
               "fmt": "{:.1f}× INFERRED", "text": "{value}"}
        for want in ("5.0× INFERRED", "5.0× derived"):
            rc, err = self.rc_of(fig_paired(annotations=[dict(ann, expect=want)]), "plain-expect")
            self.assertEqual(rc, 0, (want, err))
        rc, err = self.rc_of(fig_paired(annotations=[dict(ann, expect="5.1× INFERRED")]), "plain-expect-bad")
        self.assertEqual(rc, 5, err)
        _, out = self.render(fig_paired(annotations=[dict(ann, expect="5.0× INFERRED")]), "plain-expect-r")
        tx = self.kinds(os.path.join(out, "P1.svg"))[1]
        self.assertIn("5.0× derived", tx)                                # named once: no " (derived)" appended
        # a derived text naming its tag by either spelling gets no second tag; without one, " (derived)" is added
        for text, shown in (("{value} derived from {a} / {b}", "5.0× derived from 50.0 / 10.0"),
                            ("{value} faster", "5.0× faster (derived)")):
            a = {"panel": 0, "series": "flag", "x": 1000, "derive": {"fn": "ratio", "of": ["flag", "base"]},
                 "fmt": "{:.1f}×", "text": text, "expect": "5.0×"}
            _, out = self.render(fig_paired(annotations=[a]), "plain-append")
            self.assertIn(shown, self.kinds(os.path.join(out, "P1.svg"))[1])

    def dumbbell_derived(self):
        f = fig_dumbbell(series=copy.deepcopy(TWO_ARMS), x=dict(XK),
                         panels=[{"derived": "client_decode", "stat": "mean", "fmt": "{:.1f}", "unit": "tok/s",
                                  "label": "client decode", "reps": "dots"}],
                         expect={"client_decode": {"base": {"1000": "10.1"}, "flag": {"1000": "50.0"}}})
        for k in ("delta", "missing_text", "feed"):
            f.pop(k)
        return f

    def test_r4_dumbbell_inferred_markers_are_tagged(self):
        _, out = self.render(self.dumbbell_derived(), "dumb-inf")
        k, tx = self.kinds(os.path.join(out, "D1.svg"))
        for kind in ("point-from", "point-to", "rep-dot"):
            self.assertTrue(k[kind] and all(e.get("data-provenance") == "INFERRED" for e in k[kind]), kind)
        self.assertEqual(k["point-from"][0].get("fill"), "var(--surface)")    # the state encoding is kept
        self.assertNotEqual(k["point-to"][0].get("fill"), "var(--surface)")
        self.assertTrue(all(d.get("fill") == "var(--surface)" for d in k["rep-dot"]))
        self.assertTrue(any(t.endswith("· derived") for t in tx), tx)
        _, out = self.render(fig_dumbbell(), "dumb-meas")
        k, _ = self.kinds(os.path.join(out, "D1.svg"))
        for kind in ("point-from", "point-to"):
            self.assertTrue(all(e.get("data-provenance") is None for e in k[kind]), kind)

    def test_r5_unknown_keys_in_annotations_and_refs_exit_2(self):
        cases = (("ann", fig_split(annotations=[dict(self.split_note(), expext="+0.40 s")]), "'expext'"),
                 ("derive", fig_split(annotations=[self.split_note(derive={"fn": "difference", "of": ["flag", "base"],
                                                                          "pannel": 0})]), "'pannel'"),
                 ("written", fig_paired(annotations=[{"panel": 0, "series": "base", "x": 1000,
                                                      "text": "slow (MEASURED)", "expect": "slow"}]), "'expect'"),
                 ("ref", fig_strip(refs=[{"panel": 0, "value": 9, "label": "t (CLAIMED)", "provenence": "CLAIMED"}]),
                  "'provenence'"))
        for name, fig, needle in cases:
            rc, err = self.rc_of(fig, f"keys-{name}")
            self.assertEqual(rc, 2, (name, err))
            self.assertIn("unknown key", err, name)
            self.assertIn(needle, err, name)
        tick = {"panel": 0, "series": "base", "x": 1000, "value": 8, "label": "floor", "provenance": "CLAIMED",
                "source": "doc"}                       # every documented key still passes
        rc, err = self.rc_of(fig_paired(refs=[tick]), "keys-ok")
        self.assertEqual(rc, 0, err)

    def test_r6_a_literal_plus_before_a_negative_value(self):
        self.assertEqual(FG.fmt_value("+{:.2f} s", -0.5), "−0.50 s")       # not "+−0.50 s"
        self.assertEqual(FG.fmt_value("+{:.2f} s", 0.5), "+0.50 s")
        self.assertEqual(FG.fmt_value("{:+.2f} s", -0.5), "−0.50 s")
        self.assertEqual(FG.fmt_value("{:+.2f} s", 0.5), "+0.50 s")
        self.assertTrue(FG.same_printed("-13.8%", "−13.8%"))
        self.assertTrue(FG.same_printed("−13.8%", "−13.8%"))
        self.assertTrue(FG.same_printed("1e-05", "1e-05"))
        self.assertTrue(FG.same_printed("-1e-05", "−1e-05"))
        self.assertFalse(FG.same_printed("x−5.0", "x-5.0"))   # a hyphen left in the printed text is not a minus
        note = self.split_note(derive={"fn": "difference", "of": ["base", "flag"]}, series="base", expect="-0.50 s")
        _, out = self.render(fig_split(annotations=[note]), "plus-minus")
        tx = self.kinds(os.path.join(out, "T1.svg"))[1]
        self.assertIn("−0.50 s prompt (derived)", tx)

    def test_r7_crossing_without_a_measured_panel_tags_its_y_title(self):
        f = fig_cross(footer="synthetic campaign c1")
        f["panels"] = [f["panels"][0]]
        f.pop("expect")
        _, out = self.render(f, "cross-only")
        tx = self.kinds(os.path.join(out, "X1.svg"))[1]
        self.assertIn("request time (s) · derived", tx)
        f["panels"][0]["y_title"] = "time per request (s)"
        _, out = self.render(f, "cross-only-title")
        self.assertIn("time per request (s) · derived", self.kinds(os.path.join(out, "X1.svg"))[1])
        _, out = self.render(fig_cross(), "cross-meas")          # measured dots share the axis: no tag
        tx = self.kinds(os.path.join(out, "X1.svg"))[1]
        self.assertIn("request time (s)", tx)
        self.assertFalse(any("· derived" in t for t in tx), tx)

    def test_r8_short_labels_of_a_negative_x(self):
        f = fig_paired(short_labels={"-1k": "neg1", "-2k": "neg2"})
        f["x"] = dict(XK, scale=-0.001)
        f["feed"]["short_labels"] = {"-1k": "m1"}
        _, out = self.render(f, "short-minus")
        tx = self.kinds(os.path.join(out, "P1.svg"))[1]
        self.assertIn("neg1", tx)
        self.assertIn("neg2", tx)
        self.assertIn("m1", self.kinds(os.path.join(out, "P1-feed.svg"))[1])


# ---- K6 `lines`: a synthetic depth curve with a hand-computable power law
SRC_L = f"{CAMP}/lines/results.jsonl"
LX = [1000, 2000, 4000, 8000]
RES = [0.05, -0.05, -0.05, 0.05]               # residuals in ln y, orthogonal to 1 and log2(x / 1000)
LINES = {                                      # series prefix -> per-x mean value
    "p": [100 * 2 ** (-0.5 * u) * math.exp(e) for u, e in enumerate(RES)],   # exponent −0.5 exactly
    "q": [40.0, 45.0, 55.0, 60.0],             # crosses p once, between 2k and 4k
    "s": [10.0, 9.0, 8.0, 7.0],                # always below q: no crossing
    "z": [50.0, 40.0, 60.0, 50.0],             # crosses q three times
}
# least squares on (ln x, ln y): slope −0.5 exactly; SS_tot = 5 (0.5 ln 2)² + 4 (0.05)², SS_res = 4 (0.05)²
R2_HAND = 5 * (0.5 * math.log(2)) ** 2 / (5 * (0.5 * math.log(2)) ** 2 + 4 * 0.05 ** 2)    # 0.98362…


def lines_text():
    out = []
    for pre, vals in LINES.items():
        for x, v in zip(LX, vals):
            for i, d in enumerate((-1.0, 0.0, 1.0)):    # three reps, mean = v
                out.append({"kind": "request", "label": f"{pre}-{x}", "rep": i, "decode_tok_s": v + d,
                            "prefill_tok_s": 10 * v + d})
    return "".join(json.dumps(r) + "\n" for r in out)


def lines_series(*pres):
    col = {"p": "accent1", "q": "accent3", "s": "accent2", "z": "accent5"}
    return [{"name": p.upper(), "source": "l", "label_prefix": f"{p}-", "color": col[p]} for p in pres]


def fig_lines(**kw):
    f = {"id": "L1", "form": "lines", "preset": "article", "x_scale": "log",
         "title": "Synthetic depth curve: P falls as x to the −0.50, Q rises",
         "subtitle": "Mean of 3 requests per depth (dots: each request)", "footer": "synthetic campaign c1 · 4 depths",
         "where": {"kind": "request"}, "x": dict(XK), "series": lines_series("p", "q"),
         "panels": [{"metric": "decode_tok_s", "stat": "mean", "fmt": "{:.1f}", "unit": "tok/s", "label": "decode",
                     "reps": "dots", "values": "ends",
                     "fit": {"fn": "power_law", "series": ["P"], "expect": {"P": {"exponent": "−0.50", "r2": "0.98"}}}}],
         "expect": {"decode_tok_s": {"P": {"1000": "105.1", "2000": "67.3", "4000": "47.6", "8000": "37.2"},
                                     "Q": {"1000": "40.0", "2000": "45.0", "4000": "55.0", "8000": "60.0"}}},
         "annotations": [{"panel": 0, "derive": {"fn": "line_crossing", "of": ["P", "Q"]}, "fmt": "{:.1f}k",
                          "text": "cross ~{value}", "expect": "3.4k"}],
         "alt": "Two lines on a log x axis from 1k to 8k: P 105.1 to 37.2, exponent −0.50, R² 0.98; Q 40.0 to 60.0; "
                "they cross at about 3.4k.",
         "feed": {"preset": "feed-4x5", "title": "P falls as x to the −0.50", "footer": "synthetic c1",
                  "alt": "P 105.1 to 37.2, Q 40.0 to 60.0, crossing near 3.4k."}}
    f.update(kw)
    return f


class LinesTest(unittest.TestCase):
    """K6 `lines` (owner-approved 2026-12-03): numeric x on a named scale, direct end labels, printed values,
    power-law fit with projection, line_crossing, references, every printed value expect-checked."""

    @classmethod
    def setUpClass(cls):
        make_repo()
        write(os.path.join(REPO, SRC_L), lines_text())
        sh("add", "-A", SRC_L)
        sh("commit", "-q", "-m", "lines rows")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(SCRATCH, ignore_errors=True)

    def spec(self, *figs):
        return {"article": "S9.9 lines", "figures": list(figs), "sources": {"l": SRC_L, "c": SRC_C, "d": SRC_D}}

    def render(self, fig, name):
        sp = put_spec(self.spec(fig), f"ln-{name}.json")
        out = os.path.join(SCRATCH, "out-ln-" + name)
        rc, _, err = run_cli("render", "--spec", sp, "--out", out)
        self.assertEqual(rc, 0, err)
        return sp, out, err

    def rc_of(self, fig, name, cmd="check"):
        rc, _, err = run_cli(cmd, "--spec", put_spec(self.spec(fig), f"ln-{name}.json"))
        return rc, err

    def refused(self, fig, name, needle, code=2):
        rc, err = self.rc_of(fig, name)
        self.assertEqual(rc, code, (name, err))
        self.assertIn(needle, err, name)

    def kinds(self, path):
        root, tx = svg_texts(path)
        k = {}
        for e in root.iter():
            if e.get("data-kind"):
                k.setdefault(e.get("data-kind"), []).append(e)
        return k, tx

    def coverage(self, sp):
        D, rendered = FG.build(sp)
        md = FG.values_md(D, rendered)
        for F, outs in rendered:
            for v, _, printed in outs:
                tx = " | ".join(v["texts"])
                self.assertIsNone(FG.TAG_RE.search(tx), (v["uid"], tx))
                for p in printed:
                    self.assertIn(p["text"], md, (v["uid"], p))
                    self.assertIn(FG.reader(p["text"]), tx, (v["uid"], p))
        return D, md

    # ---------------------------------------------------------------- validation
    def test_spec_validation_of_the_new_keys(self):
        def bad(name, needle, **kw):
            f = fig_lines()
            for k, v in kw.items():
                if v is None:
                    f.pop(k)
                else:
                    f[k] = v
            self.refused(f, name, needle)
        bad("no-scale", "x_scale", x_scale=None)
        bad("bad-scale", "x_scale", x_scale="sqrt")
        bad("cat-x", "numeric x", x={"group": "label"})
        f = fig_paired(x_scale="log")
        self.refused(f, "bars-scale", "'x_scale' belongs to the lines form")
        for key, val, needle in (("values", "some", "values must be"), ("y_scale", "ln", "y_scale must be"),
                                 ("fit", {"fn": "exp"}, "power_law"),
                                 ("fit", {"fn": "power_law", "seires": ["P"]}, "unknown key(s) ['seires']"),
                                 ("fit", {"fn": "power_law", "series": ["X"]}, "distinct series"),
                                 ("fit", {"fn": "power_law", "expect": {"P": {"slope": "−0.50"}}}, "exponent / r2"),
                                 ("fit", {"fn": "power_law", "expect": {"P": {"projected": "25.0"}}}, "needs project_to"),
                                 ("fit", {"fn": "power_law", "text": "{series}: {exponent}"}, "{r2}"),
                                 ("fit", {"fn": "power_law", "project_to": -5}, "project_to must be")):
            f = fig_lines()
            f["panels"][0][key] = val
            self.refused(f, f"pan-{key}-{needle[:6]}", needle)
        f = fig_paired()
        f["panels"][0]["values"] = "ends"
        self.refused(f, "bars-values", "does not use panel key 'values'")
        f = fig_lines()                                   # a line_crossing computes its x: an x key is refused
        f["annotations"][0]["x"] = 1000
        self.refused(f, "lc-x", "unknown key(s) ['x']")
        f = fig_paired()                                  # other forms do not draw a line crossing
        f["annotations"] = [{"panel": 0, "derive": {"fn": "line_crossing", "of": ["base", "flag"]},
                             "text": "x {value}"}]
        self.refused(f, "lc-bars", "does not draw a line crossing annotation")
        f = fig_dumbbell()
        f["delta"]["fn"] = "line_crossing"
        rc, _, err = run_cli("check", "--spec", put_spec(spec_of(f), "ln-lc-delta.json"))
        self.assertEqual(rc, 2, err)
        self.assertIn("line_crossing belongs to an annotation of a lines figure", err)
        f = fig_lines(refs=[{"panel": 0, "series": "P", "x": 1000, "value": 50, "label": "t (CLAIMED)"}])
        self.refused(f, "ref-tick", "lines does not draw a reference tick")
        f = fig_lines(refs=[{"panel": 0, "x": 3000, "value": 50, "label": "t (CLAIMED)"}])
        self.refused(f, "marker-value", "unknown key(s) ['value'] for a x marker")
        f = fig_lines(refs=[{"panel": 0, "x": 3000, "label": "window"}])
        self.refused(f, "marker-prov", "needs its provenance")
        f = fig_lines(form="heatmap")                     # lines is implemented, no longer a "later" item
        rc, err = self.rc_of(f, "heatmap")
        self.assertEqual(rc, 2, err)
        self.assertIn("'lines'", err)
        self.assertIn("(heatmap, table are later work items K7–K8)", err)

    # ---------------------------------------------------------------- renders
    def test_log_render_end_labels_values_fit_crossing(self):
        sp, out, _ = self.render(fig_lines(), "log")
        k, tx = self.kinds(os.path.join(out, "L1.svg"))
        self.assertEqual(len(k["line"]), 2)
        self.assertTrue(all(not l.get("stroke-dasharray") for l in k["line"]))          # measured: solid
        self.assertEqual(len(k["point"]), 8)                                            # a marker at every x
        self.assertTrue(all(p.get("fill") != "var(--surface)" for p in k["point"]))     # solid
        self.assertEqual(len(k["rep-dot"]), 24)
        self.assertEqual(len(k["fit-line"]), 1)
        self.assertEqual(k["fit-line"][0].get("data-provenance"), "INFERRED")
        self.assertTrue(k["fit-line"][0].get("stroke-dasharray"))
        self.assertEqual(len(k["crossing"]), 1)
        self.assertEqual(len(k["crossing-point"]), 1)
        joined = " | ".join(tx)
        for t in ("P 37.2", "Q 60.0", "105.1", "40.0", "cross ~3.4k (derived)",
                  "P: exponent −0.50 · R² 0.98 (derived)", "decode (tok/s)", "context (tokens) · log scale",
                  "1k", "2k", "4k", "8k"):
            self.assertIn(t, joined)
        self.assertIn(FG.INFERRED_NOTE, " ".join(tx))                                 # the footer key (wrapped)
        for t in ("67.3", "47.6", "45.0", "55.0"):                                     # values "ends" only
            self.assertNotIn(t, tx)
        D, md = self.coverage(sp)
        rows = md.splitlines()
        exp_row = [l for l in rows if l.startswith("| −0.50 |")]
        self.assertEqual(len(exp_row), 1, md)
        for t in ("INFERRED", "power-law fit", "fit range 1k–8k", "ok (−0.50)"):
            self.assertIn(t, exp_row[0])
        self.assertTrue(any(l.startswith("| 0.98 |") and "ok (0.98)" in l for l in rows))
        cr = [l for l in rows if l.startswith("| cross ~3.4k (INFERRED) |")]
        self.assertEqual(len(cr), 1)
        self.assertIn("ok (3.4k)", cr[0])
        twin = rt(os.path.join(out, "L1-table.md"))
        self.assertIn("| 1k | 105.1 | 40.0 |", twin)
        self.assertIn("power_law exponent", twin)
        assert_inside_preset(self, os.path.join(out, "L1-feed.svg"))
        fk, _ = self.kinds(os.path.join(out, "L1-feed.svg"))
        self.assertEqual(len(fk["point"]), 8)

    def test_linear_two_panels_all_values(self):
        f = fig_lines(x_scale="linear", annotations=[], expect={})
        f["panels"][0]["values"] = "all"
        f["panels"][0].pop("fit")
        f["panels"].append({"metric": "prefill_tok_s", "stat": "mean", "fmt": "{:,.0f}", "unit": "tok/s",
                            "label": "prefill", "values": "none"})
        f["alt"] = "Two panels, linear x: decode P 105.1 to 37.2 and Q 40.0 to 60.0; prefill below."
        f["feed"] = {"preset": "feed-1x1", "panels": [0], "series": ["P"], "x": [1000, 8000],
                     "title": "P on a linear axis", "footer": "synthetic c1", "alt": "P 105.1 to 37.2."}
        sp, out, _ = self.render(f, "linear")
        k, tx = self.kinds(os.path.join(out, "L1.svg"))
        self.assertEqual(len(k["line"]), 4)
        joined = " | ".join(tx)
        for t in ("105.1", "67.3", "47.6", "P 37.2", "40.0", "45.0", "55.0", "Q 60.0", "prefill (tok/s)",
                  "context (tokens)", "0k", "8k"):                   # nice linear ticks through x.fmt
            self.assertIn(t, joined)
        self.assertNotIn("log scale", joined)
        self.assertIn("P", tx)                                       # values "none": the end label is the name
        self.assertNotIn("1,051", joined)
        self.coverage(sp)
        assert_inside_preset(self, os.path.join(out, "L1-feed.svg"))
        fk, ftx = self.kinds(os.path.join(out, "L1-feed.svg"))
        self.assertEqual(len(fk["line"]), 1)
        self.assertEqual(len(fk["point"]), 2)

    def test_log_y_axis(self):
        f = fig_lines()
        f["panels"][0]["y_scale"] = "log"
        f["panels"][0].pop("reps")
        f["annotations"][0]["expect"] = "3.3k"           # log y moves the crossing: 3.4k on a linear y
        sp, out, _ = self.render(f, "logy")
        _, tx = self.kinds(os.path.join(out, "L1.svg"))
        self.assertIn("decode (tok/s) · log scale", tx)
        self.assertIn("10", tx)
        self.assertIn("100", tx)
        D = FG.load(sp)                                  # the crossing is interpolated in the drawn (log) y
        it = [i for i in D["figures"][0]["items"] if i.get("fn") == "line_crossing"][0]
        p2, p4, q2, q4 = LINES["p"][1], LINES["p"][2], 45.0, 55.0
        d0, d1 = math.log10(p2) - math.log10(q2), math.log10(p4) - math.log10(q4)
        self.assertAlmostEqual(it["value"], 2000 * 2 ** (d0 / (d0 - d1)), places=6)

    # ---------------------------------------------------------------- fit
    def test_fit_exponent_and_r2_against_a_hand_computed_case(self):
        a, b, r2 = FG.power_law_fit(list(zip(LX, LINES["p"])))
        self.assertAlmostEqual(b, -0.5, places=12)
        self.assertAlmostEqual(r2, R2_HAND, places=12)
        self.assertAlmostEqual(a * 1000 ** b, 100.0, places=9)
        D = FG.load(put_spec(self.spec(fig_lines()), "ln-fit.json"))
        its = {i["role"]: i for i in D["figures"][0]["items"] if i["kind"] == "fit"}
        self.assertAlmostEqual(its["exponent"]["value"], -0.5, places=9)   # from the per-x means of 3 rows
        self.assertAlmostEqual(its["r2"]["value"], R2_HAND, places=9)
        self.assertEqual((its["exponent"]["printed"], its["r2"]["printed"]), ("−0.50", "0.98"))
        f = fig_lines()
        f["panels"][0]["fit"]["exponent_fmt"] = "{:.3f}"
        f["panels"][0]["fit"]["r2_fmt"] = "{:.4f}"
        f["panels"][0]["fit"]["expect"] = {"P": {"exponent": "-0.500", "r2": f"{R2_HAND:.4f}"}}
        rc, err = self.rc_of(f, "fit-fmt")
        self.assertEqual(rc, 0, err)

    def test_fit_under_four_points_is_refused(self):
        f = fig_lines(annotations=[])
        f["x"]["values"] = [1000, 2000, 4000]
        f["expect"] = {}
        self.refused(f, "fit-3", "a power-law fit needs at least 4 (iron rule 16")
        self.assertIn("has 3 x value(s)", self.rc_of(f, "fit-3")[1])

    def test_project_to(self):
        f = fig_lines(annotations=[])
        f["panels"][0]["fit"]["project_to"] = 16000
        f["panels"][0]["fit"]["expect"]["P"]["projected"] = "25.0"   # the fitted line: 100 · 2^(−0.5 · 4)
        f["alt"] = "P 105.1 to 37.2, exponent −0.50, R² 0.98, projected 25.0 at 16k; Q 40.0 to 60.0."
        sp, out, _ = self.render(f, "proj")
        k, tx = self.kinds(os.path.join(out, "L1.svg"))
        self.assertEqual(len(k["projection-line"]), 1)
        self.assertEqual(k["projection-line"][0].get("data-provenance"), "INFERRED")
        self.assertEqual(k["projected-point"][0].get("fill"), "var(--surface)")         # hollow
        joined = " | ".join(tx)
        self.assertIn("P 25.0 (derived)", joined)                    # the end label carries the projected value
        self.assertIn("37.2", tx)                                     # the last measured value beside its marker
        self.assertIn("16k", tx)
        self.assertIn("power-law fit over 1k–8k, projected to 16k", joined)    # footer forced to state the range
        _, md = self.coverage(sp)
        row = [l for l in md.splitlines() if l.startswith("| 25.0 (INFERRED) |")]
        self.assertEqual(len(row), 1, md)
        for t in ("INFERRED beyond the fit range 1k–8k", "2× past the deepest fitted x", "ok (25.0)"):
            self.assertIn(t, row[0])
        g = copy.deepcopy(f)                                        # a footer naming the range is not extended
        g["footer"] = "synthetic campaign c1 · fit 1k–8k, projection INFERRED"
        _, out2, _ = self.render(g, "proj-footer")
        _, tx2 = self.kinds(os.path.join(out2, "L1.svg"))
        self.assertNotIn("projected to 16k", " | ".join(tx2))
        g = copy.deepcopy(f)
        g["panels"][0]["fit"]["project_to"] = 8000
        g["panels"][0]["fit"]["expect"]["P"].pop("projected")
        self.refused(g, "proj-inside", "must lie beyond the fit range")
        g = copy.deepcopy(f)
        g["panels"][0]["fit"]["expect"]["P"]["projected"] = "24.9"
        self.refused(g, "proj-bad", "expected '24.9', computed '25.0'", code=5)

    # ---------------------------------------------------------------- crossing
    def test_line_crossing_found_and_not_found(self):
        D = FG.load(put_spec(self.spec(fig_lines()), "ln-lc.json"))
        it = [i for i in D["figures"][0]["items"] if i.get("fn") == "line_crossing"][0]
        p2, p4 = LINES["p"][1], LINES["p"][2]
        t = (p2 - 45.0) / ((p2 - 45.0) - (p4 - 55.0))              # linear y, log x between 2k and 4k
        self.assertAlmostEqual(it["value"], 2000 * 2 ** t, places=6)
        self.assertEqual(it["bracket"], (2000, 4000))
        self.assertEqual(it["printed"], "3.4k")
        self.assertIn("changes sign between x 2000 and 4000", it["formula"])
        f = fig_lines(series=lines_series("p", "q") + lines_series("s"))
        f["alt"] = "P, Q and S against x."
        f["annotations"][0]["derive"]["of"] = ["Q", "S"]
        self.refused(f, "lc-none", "do not cross inside the measured range x 1k–8k")
        f = fig_lines(series=lines_series("p", "q", "z"))
        f["annotations"][0]["derive"]["of"] = ["Q", "Z"]
        self.refused(f, "lc-many", "cross 3 times")
        f = fig_lines()
        f["annotations"][0]["expect"] = "3.3k"
        self.refused(f, "lc-bad", "expected '3.3k', computed '3.4k'", code=5)

    def test_expect_mismatch_exit_5(self):
        f = fig_lines()
        f["panels"][0]["fit"]["expect"]["P"]["exponent"] = "−0.49"
        self.refused(f, "fit-bad", "expected '−0.49', computed '−0.50'", code=5)
        self.assertIn("power-law fit", self.rc_of(f, "fit-bad")[1])
        f = fig_lines()
        f["expect"]["decode_tok_s"]["P"]["8000"] = "37.3"
        out = os.path.join(SCRATCH, "out-ln-bad")
        rc, _, err = run_cli("render", "--spec", put_spec(self.spec(f), "ln-cell-bad.json"), "--out", out)
        self.assertEqual(rc, 5, err)
        self.assertFalse(os.path.exists(out))

    # ---------------------------------------------------------------- references
    def test_x_marker_and_horizontal_reference(self):
        f = fig_lines(refs=[{"panel": 0, "x": 3000, "label": "3k window", "provenance": "CLAIMED"},
                            {"panel": 0, "value": 30, "label": "floor 30 tok/s (CLAIMED)"}])
        f.pop("feed")                                     # on the phone the label crosses the x marker: exit 6
        rc, err = self.rc_of(fig_lines(refs=f["refs"]), "refs-feed")
        self.assertEqual(rc, 6, err)
        self.assertIn("reference label 'floor 30 tok/s (CLAIMED)' collides", err)
        sp, out, _ = self.render(f, "refs")
        k, tx = self.kinds(os.path.join(out, "L1.svg"))
        self.assertEqual(len(k["ref-line"]), 1)                       # the vertical x marker
        self.assertEqual(len(k["ref-hline"]), 1)
        for e in k["ref-line"] + k["ref-hline"]:
            self.assertEqual(e.get("stroke"), "var(--ink2)")
            self.assertIsNone(e.get("stroke-dasharray"))              # never the INFERRED style
        self.assertIn("3k window (claimed)", tx)
        self.assertIn("floor 30 tok/s (claimed)", tx)
        _, md = self.coverage(sp)
        self.assertTrue(any(l.startswith("| 3k window (CLAIMED) |") and "CLAIMED" in l for l in md.splitlines()))
        self.assertTrue(any(l.startswith("| floor 30 tok/s (CLAIMED) |") for l in md.splitlines()))

    # ---------------------------------------------------------------- layout, stability
    def test_layout_error_names_the_end_label(self):
        f = fig_lines()
        f.pop("feed")
        f["short_labels"] = {"Q": "Q, the series with a very long descriptive name for the end label"}
        rc, err = self.rc_of(f, "layout")
        self.assertEqual(rc, 6, err)
        self.assertIn("end label", err)
        self.assertIn("short_labels", err)
        f = fig_lines()                                   # a feed too small for two panels and a long title
        f["panels"].append({"metric": "prefill_tok_s", "stat": "mean", "fmt": "{:,.0f}", "label": "prefill"})
        f["feed"] = {"preset": "feed-1x1", "title": "A long feed title that wraps onto two lines here",
                     "subtitle": "and a subtitle that also takes two full lines on the small phone canvas, really",
                     "footer": "synthetic c1", "alt": "P and Q."}
        rc, err = self.rc_of(f, "layout-feed")
        self.assertEqual(rc, 6, err)
        self.assertIn("px per plot is left", err)

    def test_render_is_byte_stable(self):
        f = fig_lines(refs=[{"panel": 0, "x": 3000, "label": "3k window", "provenance": "CLAIMED"}])
        f["panels"][0]["fit"]["project_to"] = 16000
        sp = put_spec(self.spec(f), "ln-stable.json")
        outs = []
        for n in ("a", "b"):
            out = os.path.join(SCRATCH, f"out-ln-stable-{n}")
            rc, _, err = run_cli("render", "--spec", sp, "--out", out)
            self.assertEqual(rc, 0, err)
            outs.append(out)
        for name in ("L1.svg", "L1-feed.svg", "L1-table.md", "values.md"):
            self.assertEqual(rb(os.path.join(outs[0], name)), rb(os.path.join(outs[1], name)), name)


# ==================================================================== source objects (owner-approved 2026-12-04)
SRC_WL = "campaigns/workers/w1/results/summary.jsonl"     # local arms: no label, `arm` = <task>.<preset>[.<rep>]
SRC_WH = "campaigns/workers/w1/results/arms-haiku/ledger.jsonl"   # haiku arms: `arm` = <task>.haiku, duration_ms
WL_ROWS = [{"arm": "t1.P0", "preset": "P0", "rep": "", "wall_s": 10.0},
           {"arm": "t1.P2", "preset": "P2", "rep": "", "wall_s": 99.0},
           {"arm": "t1.P0.r2", "preset": "P0", "rep": "r2", "wall_s": 77.0},
           {"arm": "t2.P0", "preset": "P0", "rep": "", "wall_s": 40.0}]
WH_ROWS = [{"arm": "t1.haiku", "duration_ms": 35000}, {"arm": "t2.haiku", "duration_ms": 60000},
           {"arm": "t3.haiku", "duration_ms": 5000}]


def jsonl(rows):
    return "".join(json.dumps(r) + "\n" for r in rows)


def fig_pairs(**kw):
    f = {"id": "W1", "form": "dumbbell_pair", "preset": "article", "title": "Session time: local against Haiku",
         "footer": "synthetic campaign w1", "x": {"group": "pair", "name": "task", "values": ["t1", "t2"]},
         "series": [{"name": "local", "source": "wl", "where": {"preset": "P0", "rep": ""}, "color": "accent1"},
                    {"name": "Haiku", "source": "wh", "metric": "duration_ms", "scale": 0.001, "color": "accent3"}],
         "panels": [{"metric": "wall_s", "stat": "mean", "fmt": "{:.1f}", "unit": "s", "label": "session time"}],
         "expect": {"wall_s": {"local": {"t1": "10.0", "t2": "40.0"}, "Haiku": {"t1": "35.0", "t2": "60.0"}}},
         "delta": {"fn": "ratio", "of": ["Haiku", "local"], "fmt": "{:.2f}×", "text": "{value} (INFERRED)",
                   "expect": {"t1": "3.50×", "t2": "1.50×"}},
         "alt": "Two tasks: t1 10.0 s local against 35.0 s Haiku (3.50×), t2 40.0 against 60.0 s (1.50×)."}
    f.update(kw)
    return f


WKEYS = {"wl": {"path": SRC_WL, "keys": {"pair": {"field": "arm", "regex": "^(.+)\\.P0$"},
                                         "label": {"field": "arm"}}},
         "wh": {"path": SRC_WH, "keys": {"pair": {"field": "arm", "regex": "^(.+)\\.haiku$"},
                                         "label": {"field": "arm"}}}}


class SourcesTest(unittest.TestCase):
    """Source objects: derived row keys (field or file name, regex), per-series where / metric / scale."""

    @classmethod
    def setUpClass(cls):
        make_repo()
        write(os.path.join(REPO, SRC_WL), jsonl(WL_ROWS))
        write(os.path.join(REPO, SRC_WH), jsonl(WH_ROWS))
        sh("add", "-A")
        sh("commit", "-q", "-m", "source-object fixtures")

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(SCRATCH, ignore_errors=True)

    def spec(self, fig, sources=None):
        return {"article": "S9.9 sources", "figures": [fig], "sources": copy.deepcopy(sources or WKEYS)}

    def run_spec(self, spec, name, cmd="check"):
        sp = put_spec(spec, f"src-{name}.json")
        args = [cmd, "--spec", sp] + (["--out", os.path.join(SCRATCH, "out-src-" + name)] if cmd == "render" else [])
        rc, _, err = run_cli(*args)
        return rc, err, sp

    def refused(self, spec, name, needle, code=2):
        rc, err, _ = self.run_spec(spec, name)
        self.assertEqual(rc, code, (name, err))
        self.assertIn(needle, err, name)

    # ---------------------------------------------------------------- keys + series where/metric/scale
    def test_keys_pair_rows_of_two_files_with_series_metric_and_scale(self):
        rc, err, sp = self.run_spec(self.spec(fig_pairs()), "pairs", "render")
        self.assertEqual(rc, 0, err)
        D, rendered = FG.build(sp)
        F = D["figures"][0]
        c = F["cells"][(0, "Haiku", "t1")]
        self.assertAlmostEqual(c["value"], 35.0)
        self.assertEqual(c["labels"], ["t1.haiku"])                       # label derived from `arm`
        self.assertIn("of `duration_ms` ×0.001", c["stat_text"])          # values.md names the field and the scale
        loc = F["cells"][(0, "local", "t1")]
        self.assertEqual(loc["labels"], ["t1.P0"])                        # P2 and the r2 rep are not pooled
        self.assertEqual(loc["n"], 1)
        self.assertIn("preset=P0", loc["stat_text"])
        self.assertNotIn((0, "local", "t3"), F["cells"])                  # t3 has no local row
        md = FG.values_md(D, rendered)
        self.assertIn("mean of 1 rows of `duration_ms` ×0.001", md)
        src = json.loads(rt(os.path.join(SCRATCH, "out-src-pairs", "sources.json")))
        rec = {i["id"]: i for i in src["inputs"]}
        self.assertEqual(rec["wh"]["keys"]["pair"]["regex"], "^(.+)\\.haiku$")
        self.assertEqual(rec["wh"]["sha256"], hashlib.sha256(rb(os.path.join(REPO, SRC_WH))).hexdigest())

    def test_string_source_record_is_unchanged(self):
        D, _ = FG.build(put_spec(spec_of(fig_paired()), "src-plain.json"))
        self.assertEqual(sorted(D["inputs"]["c"]), ["git", "id", "path", "sha256"])

    def test_key_from_file_name(self):
        src = copy.deepcopy(WKEYS)
        src["wh"]["keys"]["engine"] = {"file": "name", "regex": "^(\\w+)\\.jsonl$"}
        D, _ = FG.build(put_spec(self.spec(fig_pairs(), src), "src-file.json"))
        self.assertEqual({r.get("engine") for r in D["rows"]["wh"]}, {"ledger"})
        src["wh"]["keys"]["where_from"] = {"file": "path"}
        D, _ = FG.build(put_spec(self.spec(fig_pairs(), src), "src-file2.json"))
        self.assertEqual(D["rows"]["wh"][0]["where_from"], SRC_WH)

    def test_key_errors_exit_2(self):
        def bad(name, needle, **src_wl):
            src = copy.deepcopy(WKEYS)
            src["wl"].update(src_wl)
            self.refused(self.spec(fig_pairs(), src), name, needle)
        bad("overwrite", "never overwrites", keys={"arm": {"field": "preset"}})
        bad("both", "exactly one of 'field'", keys={"k": {"field": "arm", "file": "name"}})
        bad("filekind", "file must be", keys={"k": {"file": "stem"}})
        bad("groups", "has 2 groups", keys={"k": {"field": "arm", "regex": "(a)(b)"}})
        bad("badrx", "regex is not valid", keys={"k": {"field": "arm", "regex": "("}})
        bad("unknownkey", "unknown key(s) ['regexp']", keys={"k": {"field": "arm", "regexp": "x"}})
        bad("unknownsrc", "unknown key(s) ['paht']", paht="x")
        src = copy.deepcopy(WKEYS)
        src["wl"] = {"keys": {}}
        self.refused(self.spec(fig_pairs(), src), "nopath", "exactly one of 'path'")
        src["wl"] = {"path": SRC_WL, "format": "csv"}
        self.refused(self.spec(fig_pairs(), src), "fmt", "format 'csv'")
        src["wl"] = {"path": "campaigns/workers/w1/tmp/x.jsonl"}
        self.refused(self.spec(fig_pairs(), src), "tmp", "tmp/ segment")

    def test_rows_without_the_group_field_are_refused(self):
        f = fig_pairs()
        del f["series"][0]["where"]                   # P2 and rep rows have no `pair`: they would pool under "None"
        self.refused(self.spec(f), "nogroup", "have no field 'pair'")

    def test_series_metric_scale_where_validation(self):
        f = fig_pairs()
        f["series"][1]["scale"] = 0
        self.refused(self.spec(f), "scale0", "scale must be a non-zero number")
        f = fig_pairs()
        f["series"][1]["where"] = ["x"]
        self.refused(self.spec(f), "wherelist", "must be an object")
        f = fig_pairs()                                # review 09 #7 (probe bothscale.json): no silent ×1000 ×1000
        f["panels"][0]["scale"] = 1000
        self.refused(self.spec(f), "bothscale", "a series 'scale' and the panel's 'scale' would multiply")
        f = fig_paired(series=[dict(TWO_ARMS[0], metric="ttft_s"), TWO_ARMS[1]])
        self.refused(spec_of(f), "twopanels", "needs a one-panel figure")
        f = fig_strip(series=[dict(fig_strip()["series"][0], metric="ttft_s")])
        self.refused(spec_of(f), "derived", "panel 0 is derived")

    def test_series_where_selects_rows_in_a_numeric_x_figure(self):
        f = fig_paired(panels=[fig_paired()["panels"][0]], feed=None)
        del f["feed"]
        f["series"] = [dict(TWO_ARMS[0], where={"rep": "0"}), TWO_ARMS[1]]
        f["expect"] = {"decode_tok_s": {"base": {"1000": "10.2", "2000": "8.1"}, "flag": {"1000": "50.0", "2000": "25.0"}}}
        f["annotations"][0]["expect"] = "4.9×"           # 50.0 / 10.2: the base cell is the one rep-0 row
        rc, err, sp = self.run_spec(spec_of(f), "swhere")
        self.assertEqual(rc, 0, err)
        c = FG.build(sp)[0]["figures"][0]["cells"][(0, "base", 1000)]
        self.assertEqual((c["n"], c["stat_text"]), (1, "mean of 1 rows (kind=request, rep=0)"))
        f = fig_split(series=[dict(TWO_ARMS[0], where={"rep": "0"}), TWO_ARMS[1]])   # the total reads the same rows
        f["total"]["expect"]["base"]["2000"] = "14.5"                                 # rep 0: 2.0 + 12.5
        f["expect"]["ttft_s"]["base"]["2000"] = "2.0"
        rc, err, _ = self.run_spec(spec_of(f), "swhere-split")
        self.assertEqual(rc, 0, err)

    # ---------------------------------------------------------------- glob + whole-file JSON + dot_strip interval
    def kl_fig(self, **kw):
        f = {"id": "K1", "form": "dot_strip", "preset": "article", "title": "KL divergence per run",
             "footer": "synthetic campaign k1", "where": {"kind": "kld"},
             "x": {"group": "run", "name": "run", "values": ["q8", "q4", "mx"],
                   "labels": {"q8": "Q8 repeat", "q4": "Q4", "mx": "MXFP4"}},
             "series": [{"name": "KL", "source": "kld", "color": "accent1"}],
             "panels": [{"metric": "kl", "stat": "mean", "reps": "dots", "fmt": "{:.4f}", "label": "KL (nats/token)",
                         "interval": {"lo": "ci95.0", "hi": "ci95.1"}}],
             "expect": {"kl": {"KL": {"q8": "0.0018 (0.0007–0.0033)", "q4": "0.0164 (0.0095–0.0251)",
                                      "mx": "0.0575 (0.0424–0.0745)"}}},
             "alt": "Three runs: Q8 repeat 0.0018, Q4 0.0164, MXFP4 0.0575, each with its 95% interval."}
        f.update(kw)
        return f

    KLSRC = {"kld": {"glob": "campaigns/perf/k1/results/*/kldf2-*.json", "format": "json",
                     "keys": {"run": {"file": "name", "regex": "^kldf2-(.+)\\.json$"}}}}

    @classmethod
    def kl_files(cls):
        files = {"campaigns/perf/k1/results/r1/kldf2-q8.json": {"kind": "kld", "kl": 0.00178, "ci95": [0.00071, 0.00331]},
                 "campaigns/perf/k1/results/r1/kldf2-q4.json": {"kind": "kld", "kl": 0.01641, "ci95": [0.00949, 0.02512],
                                                                "per_pos": {"median": 0.0004}},
                 "campaigns/perf/k1/results/r2/kldf2-mx.json": {"kind": "kld", "kl": 0.057516, "ci95": [0.042422, 0.074537]}}
        for rel, obj in files.items():
            write(os.path.join(REPO, rel), json.dumps(obj, indent=1))  # pretty-printed: not JSONL
        write(os.path.join(REPO, "campaigns/perf/k1/results/arr.json"),
              json.dumps([{"kind": "kld", "run": "z1", "kl": 0.5}, {"kind": "kld", "run": "z2", "kl": 0.7}], indent=1))
        sh("add", "-A")
        sh("commit", "-q", "-m", "kld fixtures")
        return files

    def test_glob_json_interval_render_and_provenance(self):
        files = self.kl_files()
        rc, err, sp = self.run_spec(self.spec(self.kl_fig(), self.KLSRC), "kl", "render")
        self.assertEqual(rc, 0, err)
        out = os.path.join(SCRATCH, "out-src-kl")
        src = json.loads(rt(os.path.join(out, "sources.json")))["inputs"][0]
        self.assertEqual(src["glob"], self.KLSRC["kld"]["glob"])
        self.assertEqual({f["path"]: f["sha256"] for f in src["files"]},     # every globbed file, hashed
                         {rel: hashlib.sha256(rb(os.path.join(REPO, rel))).hexdigest() for rel in files})
        D, rendered = FG.build(sp)
        c = D["figures"][0]["cells"][(0, "KL", "mx")]
        self.assertEqual(c["source"], "campaigns/perf/k1/results/r2/kldf2-mx.json")   # the cell's own file
        self.assertEqual((c["lo"], c["hi"]), (0.042422, 0.074537))
        self.assertIn("interval `ci95.0`–`ci95.1` of the row", c["stat_text"])
        q4 = [r for r in D["rows"]["kld"] if r["run"] == "q4"][0]
        self.assertAlmostEqual(q4["per_pos.median"], 0.0004)                    # nested values by dotted key
        self.assertEqual(q4["ci95"], [0.00949, 0.02512])                         # the top-level key stays
        root, tx = svg_texts(os.path.join(out, "K1.svg"))
        iv = [e for e in root.iter() if e.get("data-kind") == "interval"]
        self.assertEqual(len(iv), 3)
        self.assertTrue(all(e.find(SVG_NS + "title") is not None for e in iv))
        self.assertIn("0.0575 (0.0424–0.0745)", tx)
        md = FG.values_md(D, rendered)
        self.assertIn("kldf2-q4.json", md)
        self.assertIn("| 0.057516 (0.042422–0.074537) |", md)                 # raw value and raw bounds

    def test_glob_refuses_a_committed_match_deleted_from_the_working_tree(self):   # review 09 #1
        self.kl_files()
        rel = "campaigns/perf/k1/results/r2/kldf2-mx.json"
        full = os.path.join(REPO, rel)
        saved = rb(full)
        os.remove(full)                                # status " D": the glob would silently lose the mx cell
        try:
            self.refused(self.spec(self.kl_fig(), self.KLSRC), "deleted",
                         f"REFUSED source 'kld' {rel}: committed and matched by glob")
            f = self.kl_fig(x={"group": "run", "name": "run"}, expect={})
            rc, _, err = run_cli("check", "--draft", "--spec", put_spec(self.spec(f, self.KLSRC), "src-deleted-d.json"))
            self.assertEqual(rc, 0, err)
            self.assertIn(f"DRAFT: source 'kld' {rel} matches the glob but is deleted (uncommitted)", err)
        finally:
            with open(full, "wb") as fh:
                fh.write(saved)
        rc, err, _ = self.run_spec(self.spec(self.kl_fig(), self.KLSRC), "restored")
        self.assertEqual(rc, 0, err)

    def test_glob_cell_from_two_files_is_refused_unless_pool_files(self):   # review 09 #2 (probe collide.json)
        for rel, kl in (("r1/kldf2-a.json", 0.01), ("r2/kldf2-a.json", 0.05), ("r1/kldf2-b.json", 0.02)):
            write(os.path.join(REPO, "campaigns/perf/k2/results", rel), json.dumps({"kind": "kld", "kl": kl}))
        sh("add", "-A")
        sh("commit", "-q", "-m", "a rerun: two files derive run=a")
        src = {"kld": {"glob": "campaigns/perf/k2/results/*/kldf2-*.json", "format": "json",
                       "keys": {"run": {"file": "name", "regex": "^kldf2-(.+)\\.json$"}}}}
        f = self.kl_fig(x={"group": "run", "name": "run"}, expect={"kl": {"KL": {"a": "0.030", "b": "0.020"}}},
                        panels=[{"metric": "kl", "stat": "mean", "reps": "dots", "fmt": "{:.3f}"}])
        self.refused(self.spec(f, src), "pool", "x a: the cell pools rows of 2 files of glob source 'kld' "
                     "(campaigns/perf/k2/results/r1/kldf2-a.json, campaigns/perf/k2/results/r2/kldf2-a.json)")
        pooled = copy.deepcopy(src)
        pooled["kld"]["pool_files"] = True               # the opt-in: a cross-file mean on purpose
        rc, err, sp = self.run_spec(self.spec(f, pooled), "pool-on")
        self.assertEqual(rc, 0, err)
        self.assertEqual(FG.build(sp)[0]["inputs"]["kld"]["pool_files"], True)   # recorded in sources.json
        one = copy.deepcopy(src)                         # the remedy: a key from the file's path picks one rerun
        one["kld"]["keys"]["rerun"] = {"file": "path", "regex": "/results/(r\\d)/"}
        f["series"][0]["where"] = {"rerun": "r2"}
        f["expect"] = {"kl": {"KL": {"a": "0.050"}}}
        rc, err, _ = self.run_spec(self.spec(f, one), "pool-where")
        self.assertEqual(rc, 0, err)
        for name, bad in (("poolfalse", {"pool_files": False}), ("poolpath", {"path": "x.json", "pool_files": True})):
            s = copy.deepcopy(src)
            s["kld"].update(bad)
            if "path" in bad:
                del s["kld"]["glob"]
            self.refused(self.spec(f, s), name, "pool_files is true or absent, on a 'glob' source only")

    def test_glob_under_a_repo_path_with_glob_characters(self):   # review 09 #10
        root = os.path.join(SCRATCH, "re[1]po")
        write(os.path.join(root, "a", "x.json"), "{}")
        self.assertEqual([rel for _, rel in FG.expand_glob(root, "s", "./a/*.json")], ["a/x.json"])

    def test_json_array_and_errors(self):
        self.kl_files()
        src = {"arr": {"path": "campaigns/perf/k1/results/arr.json", "format": "json"}}
        f = self.kl_fig(x={"group": "run", "name": "run"}, series=[{"name": "KL", "source": "arr"}],
                        panels=[{"metric": "kl", "stat": "mean", "reps": "dots", "fmt": "{:.1f}"}],
                        expect={"kl": {"KL": {"z1": "0.5", "z2": "0.7"}}})
        rc, err, _ = self.run_spec(self.spec(f, src), "arr")
        self.assertEqual(rc, 0, err)
        write(os.path.join(REPO, "campaigns/perf/k1/results/bad.json"), "[1, 2]")
        write(os.path.join(REPO, "campaigns/perf/k1/results/coll.json"),
              json.dumps({"kind": "kld", "run": "c", "kl": 1, "a": {"b": 2}, "a.b": 3}))
        sh("add", "-A")
        sh("commit", "-q", "-m", "bad json")
        for name, rel, needle in (("notobj", "bad.json", "an object (one row) or an array of objects"),
                                  ("coll", "coll.json", "collides with a stored field")):
            self.refused(self.spec(f, {"arr": {"path": f"campaigns/perf/k1/results/{rel}", "format": "json"}}),
                         name, needle)
        self.refused(self.spec(f, {"arr": {"path": "campaigns/perf/k1/results/arr.json"}}),   # read as JSONL
                     "asjsonl", "arr.json:2: not valid JSON")
        for name, pat, needle in (("nomatch", "campaigns/perf/k1/results/*/none-*.json", "matches no file"),
                                  ("dotdot", "../x/*.json", "without '..'"),
                                  ("tmpglob", "campaigns/perf/c1/tmp/*.jsonl", "tmp/ segment")):
            self.refused(self.spec(f, {"arr": {"glob": pat, "format": "json"}}), name, needle)
        write(os.path.join(REPO, "campaigns/perf/k1/results/r2/kldf2-new.json"), json.dumps({"kind": "kld", "kl": 1}))
        try:                                           # an uncommitted file that the glob matches is refused
            self.refused(self.spec(self.kl_fig(), self.KLSRC), "uncommitted", "not committed (untracked)")
        finally:
            os.remove(os.path.join(REPO, "campaigns/perf/k1/results/r2/kldf2-new.json"))

    def test_interval_checks(self):
        self.kl_files()
        f = self.kl_fig()
        f["expect"]["kl"]["KL"]["mx"] = "0.0575 (0.0424–0.0746)"
        self.refused(self.spec(f, self.KLSRC), "ivexpect", "expected '0.0575 (0.0424–0.0746)'", code=5)
        f = self.kl_fig()
        f["panels"][0]["interval"]["text"] = "{value} [{lo}]"
        self.refused(self.spec(f, self.KLSRC), "ivtext", "must contain {value}, {lo} and {hi}")
        f = self.kl_fig()
        f["panels"][0]["interval"]["text"] = "{value}, 95% interval {lo} to {hi}"
        f["expect"] = {"kl": {"KL": {"mx": "0.0575, 95% interval 0.0424 to 0.0745"}}}
        rc, err, _ = self.run_spec(self.spec(f, self.KLSRC), "ivtext2")
        self.assertEqual(rc, 0, err)
        for name, text in (("ivkey", "{value} ({lo}–{hi}) {x}"), ("ivindex", "{value} ({lo}–{hi}) {0}"),
                           ("ivbrace", "{value} ({lo}–{hi}) }")):   # review 09 #5 (probe ivbadtext.json): exit 2
            f = self.kl_fig()
            f["panels"][0]["interval"]["text"] = text
            self.refused(self.spec(f, self.KLSRC), name, "does not format with {value}, {lo} and {hi} only")
        for name, where in (("ivneg-series", "series"), ("ivneg-panel", "panel")):   # review 09 #6 (probe ivneg.json)
            f = self.kl_fig(expect={"kl": {"KL": {"mx": "−0.0575 (−0.0745–−0.0424)"}}})   # bounds stay lo <= hi
            (f["series"][0] if where == "series" else f["panels"][0])["scale"] = -1
            rc, err, sp = self.run_spec(self.spec(f, self.KLSRC), name)
            self.assertEqual(rc, 0, (name, err))
            self.assertNotIn("outside its interval", err)
            c = FG.build(sp)[0]["figures"][0]["cells"][(0, "KL", "mx")]
            self.assertEqual((c["lo"], c["hi"]), (-0.074537, -0.042422))
        f = self.kl_fig(expect={})                     # review 09 #11: the outside-interval warning
        f["panels"][0]["interval"] = {"lo": "ci95.1", "hi": "ci95.1"}
        rc, err, _ = self.run_spec(self.spec(f, self.KLSRC), "ivoutside")
        self.assertEqual(rc, 0, err)
        self.assertIn("x mx: the value 0.057516 lies outside its interval 0.074537–0.074537", err)
        f = self.kl_fig()
        f["panels"][0]["interval"] = {"lo": "ci95.0"}
        self.refused(self.spec(f, self.KLSRC), "ivshape", "interval must be")
        f = self.kl_fig()
        f["panels"][0]["interval"]["hi"] = "kind"
        self.refused(self.spec(f, self.KLSRC), "ivnum", "needs numeric")
        f = self.kl_fig(x={"group": "kind", "name": "kind"}, expect={})   # three rows in one cell
        self.refused(self.spec(f, self.KLSRC), "ivrows-files", "the cell pools rows of 3 files")
        self.refused(self.spec(f, {"kld": dict(self.KLSRC["kld"], pool_files=True)}), "ivrows", "the cell has 3 rows")
        f = fig_paired()
        f["panels"][0]["interval"] = {"lo": "ttft_s", "hi": "total_s"}
        self.refused(spec_of(f), "ivform", "does not use panel key 'interval'")

    # ---------------------------------------------------------------- md_table: a table in a committed report
    REPORT = "docs/findings/t/report.md"
    REPORT_MD = "\n".join([
        "# Report", "", "## 3. Results", "", "### 3.1 Prefill", "",
        "```", "## 3.2 Fake heading in a fence", "| a | b |", "|---|---|", "| 1 | 2 |", "```", "",
        "| arm | 1k | 2k | 4k | 8k |", "|---|---:|---:|---:|---:|",
        "| **base** | 1,000 | 707.1 | 500 | 353.6 |", "| flag | 2,000.0 | 1,414.2 | | |", "",
        "Text between the tables.", "",
        "| arm | exponent | R² | proj. 16k |", "|---|---|---|---|", "| base | **−0.500** | 1.000 | ~250 |", "",
        "### 3.2 Decode", "", "| arm | 1k |", "|---|---|", "| base | 9 |", ""]) + "\n"

    def md_src(self, **kw):
        s = {"path": self.REPORT, "format": "md_table", "heading": "3.1 Prefill", "table": 0, "provenance": "MEASURED",
             "melt": {"columns": ["1k", "2k", "4k", "8k"], "name": "depth", "value": "prefill"},
             "keys": {"label": {"field": "depth"}}}
        s.update(kw)
        return {"md": s}

    def md_fig(self, **kw):
        f = {"id": "M1", "form": "lines", "preset": "article", "x_scale": "log", "title": "Prefill against depth",
             "footer": "synthetic report §3.1", "x": {"from_label": "(\\d+)k$", "name": "depth", "fmt": "{:.0f}k"},
             "series": [{"name": "base", "source": "md", "where": {"arm": "base"}, "color": "accent1"},
                        {"name": "flag", "source": "md", "where": {"arm": "flag"}, "color": "accent3"}],
             "panels": [{"metric": "prefill", "stat": "mean", "fmt": "{:,.1f}", "unit": "tok/s", "values": "none",
                         "fit": {"fn": "power_law", "series": ["base"],
                                 "expect": {"base": {"exponent": "−0.50", "r2": "1.00"}}}}],
             "expect": {"prefill": {"base": {"1": "1,000.0", "2": "707.1", "4": "500.0", "8": "353.6"},
                                    "flag": {"1": "2,000.0", "2": "1,414.2"}}},
             "alt": "Two lines from 1k to 8k: base 1,000.0 to 353.6 (exponent −0.50, R² 1.00), flag 2,000.0 to 1,414.2."}
        f.update(kw)
        return f

    def commit_report(self):
        write(os.path.join(REPO, self.REPORT), self.REPORT_MD)
        sh("add", "-A")
        sh("commit", "-q", "-m", "report")

    def test_md_table_rows_cells_and_melt(self):
        raw = self.REPORT_MD.encode()
        rows = FG.parse_md_table(raw, "r.md", "3.1 Prefill", 0)
        self.assertEqual(rows[0], {"arm": "base", "1k": 1000, "2k": 707.1, "4k": 500, "8k": 353.6})
        self.assertEqual(rows[1]["8k"], "")
        self.assertEqual(FG.parse_md_table(raw, "r.md", "3.1 Prefill", 1),      # "~250", an approximation, stays text
                         [{"arm": "base", "exponent": -0.5, "R²": 1.0, "proj. 16k": "~250"}])
        m = FG.parse_md_table(raw, "r.md", "3.1 Prefill", 0, {"columns": ["1k", "8k"], "name": "d", "value": "v"})
        self.assertEqual(m, [{"arm": "base", "2k": 707.1, "4k": 500, "d": "1k", "v": 1000},
                             {"arm": "base", "2k": 707.1, "4k": 500, "d": "8k", "v": 353.6},
                             {"arm": "flag", "2k": 1414.2, "4k": "", "d": "1k", "v": 2000.0}])   # empty cell: no row
        self.assertEqual(FG.parse_md_table(raw, "r.md", "3.2 Decode", 0), [{"arm": "base", "1k": 9}])
        self.assertEqual([FG.md_value(v) for v in ("1,2", "−3", "`7`", "*x*", "12,345.5")], ["1,2", -3, 7, "x", 12345.5])
        for args, needle in ((("3.2 Fake heading in a fence", 0), "found 0 times"),
                             (("3.1 Prefill", 2), "the section has 2 table(s)"),
                             (("3.3", 0), "found 0 times")):
            with self.assertRaises(FG.SpecError) as e:
                FG.parse_md_table(raw, "r.md", *args)
            self.assertIn(needle, str(e.exception))
        bad = b"## H\n\n| a | b |\n|---|---|\n| 1 |\n"
        with self.assertRaises(FG.SpecError) as e:
            FG.parse_md_table(bad, "r.md", "H", 0)
        self.assertIn("row 1 has 1 cells, the header 2", str(e.exception))
        dup = b"## H\n\n## H\n"
        with self.assertRaises(FG.SpecError) as e:
            FG.parse_md_table(dup, "r.md", "H", 0)
        self.assertIn("found 2 times", str(e.exception))
        with self.assertRaises(FG.SpecError) as e:
            FG.parse_md_table(raw, "r.md", "3.1 Prefill", 0, {"columns": ["16k"], "name": "d", "value": "v"})
        self.assertIn("melt columns ['16k']", str(e.exception))

    def test_md_table_parser_hardening(self):          # review 09 #8 (probe_md.py)
        md = b"## H\n\na | b\n--|--\n1 | 2\n\n| a | b |\n|---|---|\n| 3 | 4 |\n"   # was: idx 0 read the 2nd table
        with self.assertRaises(FG.SpecError) as e:
            FG.parse_md_table(md, "r.md", "H", 0)
        self.assertIn("a table without leading pipes ('--|--')", str(e.exception))
        md = b"## H\n\n~~~\n## H\n~~~\n| a |\n|---|\n| 1 |\n"                     # a heading in a ~~~ fence
        self.assertEqual(FG.parse_md_table(md, "r.md", "H", 0), [{"a": 1}])
        md = b"## H\n\n<!--\n| a |\n|---|\n| 9 |\n-->\n\n| a |\n|---|\n| 1 |\n"    # a commented-out table
        self.assertEqual(FG.parse_md_table(md, "r.md", "H", 0), [{"a": 1}])
        md = b"<!-- ## H -->\n## H\n\n| a |\n|---|\n| 2 |\n"                        # a commented-out heading
        self.assertEqual(FG.parse_md_table(md, "r.md", "H", 0), [{"a": 2}])
        vals = ("2**10", "１２", "١٢", "**−0.294**", "__1__", "`1,000`", "*_5_*", "1`2`")   # review 09 #9
        self.assertEqual([FG.md_value(v) for v in vals], ["210", "１２", "١٢", -0.294, 1, 1000, 5, "12"])

    def test_md_table_lines_figure_with_fit_and_provenance(self):
        self.commit_report()
        rc, err, sp = self.run_spec(self.spec(self.md_fig(), self.md_src()), "md", "render")
        self.assertEqual(rc, 0, err)
        D, rendered = FG.build(sp)
        c = D["figures"][0]["cells"][(0, "base", 8)]
        self.assertEqual(c["source"], f"{self.REPORT} § 3.1 Prefill, table 0 (0-based)")   # review 09 #4
        self.assertEqual(c["labels"], ["8k"])
        src = json.loads(rt(os.path.join(SCRATCH, "out-src-md", "sources.json")))["inputs"][0]
        self.assertEqual((src["path"], src["format"], src["heading"], src["table"]),
                         (self.REPORT, "md_table", "3.1 Prefill", 0))
        self.assertEqual(src["sha256"], hashlib.sha256(self.REPORT_MD.encode()).hexdigest())
        self.assertIn(f"`{self.REPORT} § 3.1 Prefill, table 0 (0-based)`", FG.values_md(D, rendered))
        s = self.md_src(table=1, melt={"columns": ["exponent", "proj. 16k"], "name": "what", "value": "v"})
        s["md"]["keys"] = {"label": {"field": "what"}}       # a text cell ("~250") is never a value
        f = self.md_fig(x={"group": "label", "name": "what"}, form="paired_bars", x_scale=None)
        del f["x_scale"]
        f.update(series=[{"name": "base", "source": "md"}], expect={},
                 panels=[{"metric": "v", "stat": "mean", "fmt": "{:.2f}"}])
        self.refused(self.spec(f, s), "mdtext", "no numeric `v` in the selected rows")

    def test_md_table_provenance_and_statistic_text(self):   # review 09 #3
        self.commit_report()
        rc, err, sp = self.run_spec(self.spec(self.md_fig(), self.md_src()), "mdprov")
        self.assertEqual(rc, 0, err)
        D, rendered = FG.build(sp)
        c = D["figures"][0]["cells"][(0, "base", 8)]
        self.assertEqual((c["provenance"], c["stat_text"]), ("MEASURED", "as printed in the report table (arm=base)"))
        self.assertEqual(D["inputs"]["md"]["provenance"], "MEASURED")        # recorded in sources.json
        md = FG.values_md(D, rendered)
        self.assertIn("as printed in the report table (arm=base)", md)
        self.assertNotIn("mean of 1 rows", md)
        f = self.md_fig(where={"arm": "flag"})        # review 09 #11: a series where wins over the figure's on a key
        rc, err, _ = self.run_spec(self.spec(f, self.md_src()), "mdoverride")
        self.assertEqual(rc, 0, err)                  # the expect still reads base's own rows for series base
        s = self.md_src(table=1, provenance="INFERRED", melt={"columns": ["exponent"], "name": "what", "value": "v"})
        s["md"]["keys"] = {"label": {"field": "what"}}       # the exponent column is a fit: INFERRED, not MEASURED
        f = self.md_fig(x={"group": "label", "name": "what"}, form="dot_strip", expect={},
                        series=[{"name": "base", "source": "md"}], panels=[{"metric": "v", "stat": "mean", "fmt": "{:.2f}"}])
        del f["x_scale"]
        D, rendered = FG.build(put_spec(self.spec(f, s), "src-mdprov-inf.json"))
        c = D["figures"][0]["cells"][(0, "base", "exponent")]
        self.assertEqual((c["printed"], c["provenance"]), ("−0.50", "INFERRED"))
        self.assertIn("| as printed in the report table (all rows) | 1 | -0.5 | -0.5 | INFERRED |",
                      FG.values_md(D, rendered))
        f2 = self.md_fig(series=[{"name": "all", "source": "md", "color": "accent1"}], expect={})   # base + flag rows
        f2["panels"][0].pop("fit")
        self.refused(self.spec(f2, self.md_src()), "mdtworows", "a report-table cell is one printed value; the cell has 2")
        for name, kw, needle in (("mdnoprov", {"provenance": None}, "md_table needs 'provenance'"),
                                 ("mdbadprov", {"provenance": "measured"}, "md_table needs 'provenance'")):
            src = self.md_src(**kw)
            if kw["provenance"] is None:
                del src["md"]["provenance"]
            self.refused(self.spec(self.md_fig(), src), name, needle)
        self.refused(self.spec(self.md_fig(), {"md": {"path": SRC_WL, "provenance": "MEASURED"}}), "provjsonl",
                     "['provenance'] belong to format md_table")

    def test_md_table_source_text_backticks_in_the_heading(self):   # review 09 #4: the values.md code span holds
        rep = "docs/findings/t/ticks.md"
        write(os.path.join(REPO, rep), "# R\n\n## 5.1 The `--kv` flag\n\n| arm | 1k |\n|---|---|\n| base | 9 |\n")
        sh("add", "-A")
        sh("commit", "-q", "-m", "report with backticks in a heading")
        s = {"md": {"path": rep, "format": "md_table", "heading": "5.1 The `--kv` flag", "provenance": "MEASURED",
                    "melt": {"columns": ["1k"], "name": "depth", "value": "prefill"}, "keys": {"label": {"field": "depth"}}}}
        f = self.md_fig(series=[{"name": "base", "source": "md", "color": "accent1"}],
                        expect={"prefill": {"base": {"1": "9.0"}}}, alt="One point: base 9.0 at 1k.")
        f["panels"][0].pop("fit")
        D, rendered = FG.build(put_spec(self.spec(f, s), "src-ticks.json"))
        self.assertEqual(D["figures"][0]["cells"][(0, "base", 1)]["source"], f"{rep} § 5.1 The --kv flag, table 0 (0-based)")
        self.assertIn(f"| `{rep} § 5.1 The --kv flag, table 0 (0-based)` |", FG.values_md(D, rendered))

    def test_md_table_spec_errors(self):
        self.commit_report()
        f = self.md_fig()
        for name, kw, needle in (("mdglob", {"glob": "docs/findings/t/*.md"}, "give 'path', not 'glob'"),
                                 ("nohead", {"heading": ""}, "md_table needs 'heading'"),
                                 ("tableneg", {"table": -1}, "table must be an integer >= 0"),
                                 ("meltshape", {"melt": {"columns": "1k"}}, "melt must be"),
                                 ("meltname", {"melt": {"columns": ["1k"], "name": "arm", "value": "v"}},
                                  "must be new fields"),
                                 ("nohit", {"heading": "3.9 None"}, "found 0 times")):
            s = self.md_src(**kw)
            if "glob" in kw:
                del s["md"]["path"]
            self.refused(self.spec(f, s), name, needle)
        self.refused(self.spec(f, {"md": {"path": SRC_WL, "heading": "x"}}), "mdkeys", "belong to format md_table")
        write(os.path.join(REPO, self.REPORT), self.REPORT_MD + "\nedited\n")
        try:
            self.refused(self.spec(f, self.md_src()), "mddirty", "not committed (modified)")
        finally:
            write(os.path.join(REPO, self.REPORT), self.REPORT_MD)


class PngTest(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        make_repo()

    @classmethod
    def tearDownClass(cls):
        shutil.rmtree(SCRATCH, ignore_errors=True)

    def stage_leftovers(self):
        d = os.path.join(HERE, "tmp")
        return [n for n in os.listdir(d) if n.startswith("figures-stage-")] if os.path.isdir(d) else []

    def test_png_prereq_missing_exit_3_writes_nothing(self):
        sp = put_spec(spec_of(fig_paired()), "png-prereq.json")
        out = os.path.join(SCRATCH, "out-png-prereq")
        saved = os.environ.get("CHROME")
        os.environ["CHROME"] = os.path.join(SCRATCH, "no-such-chrome")
        try:
            rc, _, err = run_cli("render", "--spec", sp, "--out", out, "--png")
        finally:
            if saved is None:
                os.environ.pop("CHROME")
            else:
                os.environ["CHROME"] = saved
        self.assertEqual(rc, 3, err)
        self.assertIn("svg2png: CHROME=", err)
        self.assertFalse(os.path.exists(out))

    def test_png_render_failure_no_partial_output(self):
        sp = put_spec(spec_of(fig_paired()), "png-fail.json")
        out = os.path.join(SCRATCH, "out-png-fail")
        S = FG.svg2png
        orig = (S.check_prereqs, S.render)

        def boom(*a, **k):
            raise S.RenderError("svg2png: margin check failed (40 px edge band, surface #fcfcfb): right band")
        S.check_prereqs, S.render = (lambda env=None: {"chrome": "x"}), boom
        try:
            rc, _, err = run_cli("render", "--spec", sp, "--out", out, "--png")
        finally:
            S.check_prereqs, S.render = orig
        self.assertEqual(rc, 4, err)
        self.assertIn("margin check failed", err)
        self.assertFalse(os.path.exists(out))
        self.assertEqual(self.stage_leftovers(), [])

    @unittest.skipIf(NO_BROWSER, "browser tests disabled by FIGURES_NO_BROWSER=1")
    def test_png_end_to_end(self):
        f = fig_paired(article_png=True)
        sp = put_spec(spec_of(f), "png-e2e.json")
        out = os.path.join(SCRATCH, "out-png-e2e")
        rc, so, err = run_cli("render", "--spec", sp, "--out", out, "--png")
        self.assertEqual(rc, 0, err)
        import svg2png as S
        feed = os.path.join(out, "P1-feed-1080x1080.png")
        art = os.path.join(out, "P1-2x.png")
        self.assertEqual(S.parse_ihdr(rb(feed)[:33])[:2] + (S.parse_ihdr(rb(feed)[:33])[3],), (1080, 1080, 2))
        root, _ = svg_texts(os.path.join(out, "P1.svg"))
        self.assertEqual(S.parse_ihdr(rb(art)[:33])[:2], (1280, 2 * int(root.get("height"))))
        src = json.loads(rt(os.path.join(out, "sources.json")))
        self.assertEqual(sorted(p["png"] for p in src["png"]), ["P1-2x.png", "P1-feed-1080x1080.png"])
        for p in src["png"]:
            self.assertEqual(p["png_sha256"], hashlib.sha256(rb(os.path.join(out, p["png"]))).hexdigest())
            self.assertEqual(p["svg_sha256"], hashlib.sha256(rb(os.path.join(out, p["svg"]))).hexdigest())
            self.assertTrue(p["chrome_version"])
            self.assertEqual(p["theme"], "light")
        self.assertEqual([p for p in src["png"] if p["png"] == "P1-feed-1080x1080.png"][0]["target"], "1080x1080")
        self.assertEqual(self.stage_leftovers(), [])
        self.assertIn("PNG", so)


def setUpModule():
    if NO_BROWSER:
        print("SKIPPED: browser tests disabled by FIGURES_NO_BROWSER=1", file=sys.stderr)


if __name__ == "__main__":
    unittest.main()
