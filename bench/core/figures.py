#!/usr/bin/env python3
"""figures.py — article figures from a spec over COMMITTED campaign rows (K3 of the figure tooling plan,
docs/analysis/2026-11-24-1300-article-figure-tooling-plan.md §4; the kld_charts.py pattern, generalised).

    figures.py check  --spec docs/articles/<id>-<slug>/figures.json [--only F1,F2] [--draft] [--repo DIR]
    figures.py render --spec docs/articles/<id>-<slug>/figures.json [--only …] [--draft] [--out DIR] [--png]

`check` validates the spec, refuses non-committed inputs, computes every printed value with its named
statistic, compares the spec's `expect` values at the printed precision, and lays out every SVG in memory.
It writes nothing. `render` does the same and then writes, into the article folder's `img/` (or `--out`):

    <id>.svg            the figure on its preset (article: 640 px, theme-aware light/dark)
    <id>-feed.svg       the phone variant when the spec has `feed` (540x540 / 540x675, light only)
    <id>-table.md       the table twin (x rows × series columns, printed values), to embed under the figure
    values.md           every printed value: text, unit, raw value, statistic, n, per-row values, row labels,
                        source file, provenance, expect result; plus each figure's alt text
    sources.json        sha256 of the spec and of every input, the input's git state, the tool's git rev,
                        the outputs' sha256, preset and font; `png` is reserved for svg2png sidecar entries

Exit codes: 0 ok · 2 spec error or refused input (nothing written) · 5 an `expect` value does not match the
computed value at the printed precision (nothing written) · 6 layout error: a label, title or block does not
fit its preset (nothing written; the message names the text and points at `short_labels`).

INPUTS (decision O5): repo-relative paths. Refused: a `tmp/` or `var/` path segment, a `..` escape, a symlink
that resolves outside the repo or into a tmp/ or var/ dir, and a file that is not committed (untracked, or
tracked with uncommitted changes). `--draft` admits uncommitted files with one warning each and marks the
outputs as a draft (values.md header, sources.json "draft": true). The repo is `--repo`, else the git
top-level of the spec's directory. Inputs are JSONL (one JSON object per line; other lines are skipped, as in
`docs/articles.py stat`).

FORMAT (figures.json) — every key below is implemented; unknown forms/stats/colours are spec errors:

{
  "article": "S5.4",                                   # free text, printed in values.md
  "sources": {"k7": "campaigns/…/dflash-k7/results.jsonl", "unf": "…"},   # id -> repo-relative JSONL
  "figures": [{
    "id": "F1",                                        # [A-Za-z0-9_-]+, used as the file name
    "form": "bars",                                    # FORMS registry (below); today: bars
    "preset": "article",                               # article | feed-1x1 | feed-4x5 (bench/core/svgkit.py)
    "title": "…", "subtitle": "…", "footer": "…",      # footer = provenance line; title <= 2 lines on the preset
    "alt": "…",                                        # required; the SVG's <desc>, repeated in values.md
    "where":  {"kind": "request"},                     # exact match, str(row[k]) == str(v)  (articles.py --where)
    "prefix": {"label": "dflash-"},                    # optional, str(row[k]).startswith(v) (articles.py --prefix)
    "x": {"from_label": "-(\\d+)$",                    # x per label: regex group 1 of the label, or
          "field": "prompt_tokens",                    #   a field constant within the label (one of the two)
          "name": "context (tokens)", "fmt": "{:,.0f}k", "scale": 0.001,   # printed x = fmt(x * scale)
          "values": [10000, 50000, 100000]},           # optional: which x, in this order (default: all, ascending)
    "series": [{"name": "default (EMULATION)", "source": "k7", "label_prefix": "dflash-k7-", "color": "grey"},
               {"name": "triton_unfused", "source": "unf", "label_prefix": "dflash-unfused-", "color": "accent1"}],
                                                       # colour: grey | accent1..accent8 | ink | ink2 | muted
    "panels": [{"metric": "decode_tok_s",              # the row field (and the key of `expect`, unless "id")
                "stat": "mean",                        # REQUIRED, never defaulted (STATS below)
                "fmt": "{:.1f}", "unit": "tok/s",      # printed value = fmt(value) [+ " " + unit]
                "label": "decode",                     # axis title (default: metric), unit appended
                "reps": "dots",                        # dots: one dot per row (or per rep for rep_mean)
                "field": "…",                          # aggregate_field only: the aggregate row's column
                "rep_field": "rep",                    # rep_mean only (default "rep")
                "where": {}, "prefix": {},             # merged over the figure's where/prefix
                "id": "decode"}],                      # optional expect key
    "expect": {"decode_tok_s": {"triton_unfused": {"10000": "110.2", "50000": "92.9"}}},
                                                       # panel key -> series -> x (raw value) -> printed text
    "annotations": [{"panel": 0, "series": "triton_unfused", "x": 10000,
                     "text": "6.6× (INFERRED: 110.2 / 16.6)", "provenance": "INFERRED"}],
                                                       # text under its bar; provenance MEASURED|INFERRED|CLAIMED
                                                       # (key, or a tag inside the text) is required
    "refs": [{"panel": 0, "value": 200, "label": "~200 tok/s target", "provenance": "CLAIMED"}],
                                                       # vertical dashed reference line, label above the plot
    "short_labels": {"default (EMULATION)": "default"},  # series display names (all variants)
    "feed": {"preset": "feed-1x1", "x": [10000], "panels": [0], "series": ["…"],
             "title": "…", "subtitle": "…", "footer": "…", "alt": "…", "short_labels": {…}}
  }]
}

STATISTICS (a figure always names its statistic; values.md and the tooltips repeat it):
  mean | median | min | max | n   over the panel's metric in the selected rows of one label (numeric values;
                                  booleans and non-finite values are skipped). Dots = the per-row values.
  rep_mean                        mean of per-rep means (rows grouped by rep_field) — quality scores over tasks.
                                  Dots = the per-rep means.
  aggregate_field                 the value of `field` in the ONE row of the label that matches the merged where
                                  (default kind=aggregate). An explicit opt-in: the footer gets "<field> of
                                  aggregate rows (not a mean of requests)" appended. No dots.
The row engine is importable (select_rows, group_rows, compute_stat) and follows `docs/articles.py stat`
semantics, so a ledger's "how checked" value and the chart compute the same number.

EXTENSION POINTS (later tasks, see the plan §4.2):
  K4 forms      add a function to FORMS with @form("paired_bars", panels=(1, 2)) etc.; it receives the
                resolved variant (cells, xs, series, panels, annotations, refs, texts) and returns
                (svg, alt, printed). The data side (cells, expect, values.md, sources.json) is form-independent.
  K5 derived    DERIVED registry: a panel with "derived": "<name>" will be computed by DERIVED[name] from the
                label's rows (client_decode, gen_time, step_ms with a cited constant, rate_model, ratio); values
                are tagged INFERRED in values.md. Today the registry is empty and such a panel is a spec error.
  --png         accepted by the CLI and refused (exit 2) until svg2png.py is wired in: PNG_HOOK is where
                render() calls svg2png.check_prereqs() BEFORE writing anything and rasterises each feed SVG.
Stdlib only. Prerequisites: none for SVG. Guide: docs/guides/figures.md.
"""
import argparse
import hashlib
import json
import math
import os
import re
import statistics
import subprocess
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import svgkit as SK  # noqa: E402

PROVENANCE = ("MEASURED", "INFERRED", "CLAIMED")
ID_RE = re.compile(r"^[A-Za-z0-9_-]+$")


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


def compute_stat(rows, metric, stat, field=None, rep_field="rep"):
    """One cell: {"value", "n", "dots" [(tag, value)], "stat_text"} from the rows of ONE label.
    Raises SpecError when the rows cannot give the statistic."""
    if stat == "aggregate_field":
        hits = [r for r in rows if _num(r.get(field))]
        if len(hits) != 1:
            raise SpecError(f"aggregate_field {field!r}: expected exactly 1 row with a numeric value, got {len(hits)}")
        return {"value": float(hits[0][field]), "n": 1, "dots": [],
                "stat_text": f"`{field}` of the aggregate row (not a statistic of request rows)"}
    vals = [(r, r.get(metric)) for r in rows if _num(r.get(metric))]
    if not vals:
        raise SpecError(f"no numeric `{metric}` in the selected rows")
    if stat == "rep_mean":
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
    text = f"n of rows with `{metric}`" if stat == "n" else f"{stat} of {len(nums)} rows"
    return {"value": value, "n": len(nums),
            "dots": [(f"rep {r.get('rep', i)}", v) for i, (r, v) in enumerate(vals)], "stat_text": text}


# K5 extension point: name -> fn(rows, panel) returning compute_stat's dict, values tagged INFERRED.
DERIVED = {}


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


# ============================================================ spec validation
def _need(d, k, where):
    if not isinstance(d, dict) or k not in d:
        raise SpecError(f"{where}: missing '{k}'")
    return d[k]


def _fmt_ok(fmt, where):
    try:
        fmt.format(1234.5)
    except (ValueError, IndexError, KeyError) as e:
        raise SpecError(f"{where}: bad format {fmt!r}: {e}")


def _has_provenance(item, where):
    p = item.get("provenance")
    if p is not None:
        if p not in PROVENANCE:
            raise SpecError(f"{where}: provenance {p!r} must be one of {PROVENANCE}")
        return p
    for tag in PROVENANCE:
        if tag in str(item.get("text", "")) or tag in str(item.get("label", "")):
            return tag
    raise SpecError(f"{where}: a printed annotation needs its provenance (MEASURED|INFERRED|CLAIMED), "
                    f"as a `provenance` key or a tag in its text (iron rule 1)")


def parse_x_key(k):
    try:
        f = float(k)
    except (TypeError, ValueError):
        raise SpecError(f"x key {k!r} is not a number")
    return int(f) if f == int(f) else f


def panel_key(pan):
    return pan.get("id") or pan["metric"]


class FormSpec:
    def __init__(self, fn, panels):
        self.fn, self.panels = fn, panels


FORMS = {}


def form(name, panels=(1, 1)):
    def deco(fn):
        FORMS[name] = FormSpec(fn, panels)
        return fn
    return deco


def validate_figure(fig, i, sources):
    w = f"figures[{i}]"
    fid = _need(fig, "id", w)
    if not isinstance(fid, str) or not ID_RE.match(fid):
        raise SpecError(f"{w}: id {fid!r} must match [A-Za-z0-9_-]+ (it names the output files)")
    w = f"figure {fid}"
    fm = _need(fig, "form", w)
    if fm not in FORMS:
        raise SpecError(f"{w}: unknown form {fm!r}; implemented: {sorted(FORMS)} (paired_bars, dumbbell_pair, "
                        f"dot_strip, stacked_split, lines, heatmap, table are later work items K4/K6–K8)")
    pre = fig.get("preset", "article")
    if pre not in SK.PRESETS:
        raise SpecError(f"{w}: unknown preset {pre!r}; known: {sorted(SK.PRESETS)}")
    for k in ("title", "alt"):
        if not str(_need(fig, k, w)).strip():
            raise SpecError(f"{w}: '{k}' is empty")
    x = _need(fig, "x", w)
    if ("from_label" in x) == ("field" in x):
        raise SpecError(f"{w}: x needs exactly one of 'from_label' (regex, group 1) or 'field'")
    if "from_label" in x:
        try:
            rx = re.compile(x["from_label"])
        except re.error as e:
            raise SpecError(f"{w}: x.from_label is not a valid regex: {e}")
        if rx.groups < 1:
            raise SpecError(f"{w}: x.from_label needs one capture group")
    _fmt_ok(x.get("fmt", "{:g}"), f"{w} x.fmt")
    series = _need(fig, "series", w)
    if not isinstance(series, list) or not series:
        raise SpecError(f"{w}: 'series' must be a non-empty list")
    names = []
    for j, s in enumerate(series):
        for k in ("name", "source", "label_prefix"):
            _need(s, k, f"{w} series[{j}]")
        if s["source"] not in sources:
            raise SpecError(f"{w} series {s['name']!r}: unknown source {s['source']!r}; known: {sorted(sources)}")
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
                        + (" (a second aligned panel is paired_bars, K4)" if fm == "bars" else ""))
    keys = []
    for j, p in enumerate(panels):
        pw = f"{w} panels[{j}]"
        _need(p, "metric", pw)
        if "derived" in p:
            raise SpecError(f"{pw}: derived series ({p['derived']!r}) are work item K5; DERIVED is empty")
        st = _need(p, "stat", pw)
        if st not in STATS and st not in SPECIAL_STATS:
            raise SpecError(f"{pw}: unknown stat {st!r}; known: {sorted(STATS) + list(SPECIAL_STATS)}")
        if st == "aggregate_field":
            _need(p, "field", pw)
            if p.get("reps") == "dots":
                raise SpecError(f"{pw}: aggregate_field has one value per label, no per-request dots")
        if p.get("reps", "none") not in ("dots", "none"):
            raise SpecError(f"{pw}: reps must be 'dots' or 'none'")
        _fmt_ok(p.get("fmt", "{:g}"), f"{pw} fmt")
        keys.append(panel_key(p))
    if len(set(keys)) != len(keys):
        raise SpecError(f"{w}: two panels share the expect key {keys}; give one an 'id'")
    for pk, by_s in (fig.get("expect") or {}).items():
        if pk not in keys:
            raise SpecError(f"{w} expect: unknown panel key {pk!r}; panels: {keys}")
        for sn, by_x in by_s.items():
            if sn not in names:
                raise SpecError(f"{w} expect[{pk}]: unknown series {sn!r}; series: {names}")
            for xk, val in by_x.items():
                parse_x_key(xk)
                if not isinstance(val, str):
                    raise SpecError(f"{w} expect[{pk}][{sn}][{xk}]: give the printed text as a string, e.g. \"16.6\"")
    for j, a in enumerate(fig.get("annotations") or []):
        aw = f"{w} annotations[{j}]"
        for k in ("series", "x", "text"):
            _need(a, k, aw)
        if a["series"] not in names:
            raise SpecError(f"{aw}: unknown series {a['series']!r}")
        if not 0 <= int(a.get("panel", 0)) < len(panels):
            raise SpecError(f"{aw}: panel {a.get('panel')} out of range")
        a["_prov"] = _has_provenance(a, aw)
    for j, r in enumerate(fig.get("refs") or []):
        rw = f"{w} refs[{j}]"
        for k in ("value", "label"):
            _need(r, k, rw)
        if not _num(r["value"]):
            raise SpecError(f"{rw}: value must be a number")
        r["_prov"] = _has_provenance(r, rw)
    feed = fig.get("feed")
    if feed is not None:
        fp = feed.get("preset", "feed-1x1")
        if not fp.startswith("feed-") or fp not in SK.PRESETS:
            raise SpecError(f"{w} feed: preset {fp!r} must be feed-1x1 or feed-4x5")
        for j in feed.get("panels", range(len(panels))):
            if not 0 <= j < len(panels):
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
    if not isinstance(sources, dict) or not isinstance(figs, list) or not figs:
        raise SpecError("spec: 'sources' must be an object and 'figures' a non-empty list")
    ids = [validate_figure(f, i, sources) for i, f in enumerate(figs)]
    if len(set(ids)) != len(ids):
        raise SpecError("spec: duplicate figure ids")
    if only:
        unknown = sorted(set(only) - set(ids))
        if unknown:
            raise SpecError(f"--only: unknown figure id(s) {unknown}; spec has {ids}")
        figs = [f for f in figs if f["id"] in only]
    used = sorted({s["source"] for f in figs for s in f["series"]})
    inputs, rows, warnings = {}, {}, []
    for sid in used:
        full, rel = resolve(repo, sources[sid], f"source {sid!r}")
        state = git_state(repo, rel)
        if state != "tracked":
            if not draft:
                raise SpecError(f"REFUSED source {sid!r} {rel}: not committed ({state}). Figures read committed "
                                f"inputs only; commit it, or pass --draft for a draft render.")
            warnings.append(f"DRAFT: source {sid!r} {rel} is not committed ({state})")
        b = read_bytes(full)
        inputs[sid] = {"id": sid, "path": rel, "sha256": hashlib.sha256(b).hexdigest(), "git": state}
        rows[sid] = parse_jsonl(b, rel)
    try:
        spec_rel = os.path.relpath(os.path.abspath(spec_path), repo).replace(os.sep, "/")
    except ValueError:
        spec_rel = os.path.abspath(spec_path)
    D = {"spec": spec, "spec_path": os.path.abspath(spec_path), "spec_rel": spec_rel, "spec_sha": spec_sha,
         "repo": repo, "draft": draft, "inputs": inputs, "rows": rows, "warnings": warnings, "figures": []}
    for f in figs:
        D["figures"].append(compute_figure(f, D))
    return D


def x_of(label, rows, xspec, where):
    if "from_label" in xspec:
        m = re.search(xspec["from_label"], label)
        if not m:
            raise SpecError(f"{where}: label {label!r} does not match x.from_label {xspec['from_label']!r}")
        return parse_x_key(m.group(1))
    vals = {r.get(xspec["field"]) for r in rows}
    if len(vals) != 1 or not _num(next(iter(vals))):
        raise SpecError(f"{where}: x.field {xspec['field']!r} is not one number within label {label!r}: {sorted(map(str, vals))}")
    return parse_x_key(next(iter(vals)))


def x_text(fig, x):
    xs = fig["x"]
    return xs.get("fmt", "{:g}").format(x * xs.get("scale", 1))


def compute_figure(fig, D):
    """Resolve every (panel, series, x) cell: value, printed text, statistic, rows, source."""
    w = f"figure {fig['id']}"
    cells, xs_seen = {}, []
    for pi, pan in enumerate(fig["panels"]):
        where = dict(fig.get("where") or {})
        if pan["stat"] == "aggregate_field" and "kind" not in (pan.get("where") or {}):
            where["kind"] = "aggregate"
        where.update(pan.get("where") or {})
        prefix = dict(fig.get("prefix") or {})
        prefix.update(pan.get("prefix") or {})
        where_text = ", ".join(f"{k}={v}" for k, v in where.items()) or "all rows"
        for s in fig["series"]:
            sel = select_rows(D["rows"][s["source"]], where, prefix)
            sel = [r for r in sel if str(r.get("label", "")).startswith(s["label_prefix"])]
            by_x = {}
            for lab, grp in group_rows(sel, "label").items():
                x = x_of(lab, grp, fig["x"], w)
                if x in by_x:
                    raise SpecError(f"{w} series {s['name']!r}: labels {by_x[x][0]!r} and {lab!r} give the same x {x}")
                by_x[x] = (lab, grp)
            for x, (lab, grp) in by_x.items():
                try:
                    c = compute_stat(grp, pan["metric"], pan["stat"], pan.get("field"), pan.get("rep_field", "rep"))
                except SpecError as e:
                    raise SpecError(f"{w} series {s['name']!r} label {lab}: {e}")
                c.update(printed=pan.get("fmt", "{:g}").format(c["value"]), label=lab, labels=[lab],
                         source=D["inputs"][s["source"]]["path"], where=where_text,
                         stat_text=f"{c['stat_text']} ({where_text})", provenance="MEASURED",
                         panel=pi, series=s["name"], x=x)
                cells[(pi, s["name"], x)] = c
                if x not in xs_seen:
                    xs_seen.append(x)
    if fig["x"].get("values"):
        xs = [parse_x_key(v) for v in fig["x"]["values"]]
    else:
        xs = sorted(xs_seen)
    if not cells:
        raise SpecError(f"{w}: no rows match any series (check where/prefix/label_prefix)")
    for pi, pan in enumerate(fig["panels"]):
        for s in fig["series"]:
            for x in xs:
                if (pi, s["name"], x) not in cells:
                    D["warnings"].append(f"{w}: no rows for series {s['name']!r} at x {x} (panel {panel_key(pan)})")
    footer = fig.get("footer", "")
    agg = [p["field"] for p in fig["panels"] if p["stat"] == "aggregate_field"]
    if agg:
        footer = (footer + " · " if footer else "") + "; ".join(f"{f} of aggregate rows (not a mean of requests)" for f in agg)
    return {"fig": fig, "cells": cells, "xs": xs, "footer": footer}


def check_expect(F):
    """List of mismatches for one computed figure."""
    fig, out = F["fig"], []
    for pi, pan in enumerate(fig["panels"]):
        pk = panel_key(pan)
        for sn, by_x in ((fig.get("expect") or {}).get(pk) or {}).items():
            for xk, want in by_x.items():
                x = parse_x_key(xk)
                c = F["cells"].get((pi, sn, x))
                got = c["printed"] if c else None
                if got != want:
                    msg = (f"{fig['id']} {pk} series {sn!r} x {xk}: expected {want!r}, computed "
                           + (f"{got!r} ({c['stat_text']}, raw {c['value']:.6g}, rows {', '.join(c['labels'])}, "
                              f"{c['source']})" if c else "nothing (no rows)"))
                    out.append({"figure": fig["id"], "panel": pk, "series": sn, "x": xk, "expected": want,
                                "computed": got, "message": msg})
                elif c:
                    c["expect"] = want
    return out


# ============================================================ variants and forms
def variants(F):
    """The main figure and its feed variant as resolved drawing inputs."""
    fig = F["fig"]
    short = dict(fig.get("short_labels") or {})
    base = {"preset": fig.get("preset", "article"), "suffix": "", "xs": F["xs"],
            "panels": list(range(len(fig["panels"]))), "series": [s["name"] for s in fig["series"]],
            "title": fig["title"], "subtitle": fig.get("subtitle", ""), "footer": F["footer"],
            "alt": fig["alt"], "short": short}
    out = [base]
    feed = fig.get("feed")
    if feed is not None:
        bad = [v for v in feed.get("x", []) if parse_x_key(v) not in F["xs"]]
        if bad:
            raise SpecError(f"figure {fig['id']} feed: x {bad} not among the figure's x values {F['xs']}")
        fs = dict(short)
        fs.update(feed.get("short_labels") or {})
        footer = feed.get("footer", fig.get("footer", ""))
        agg = [fig["panels"][j]["field"] for j in feed.get("panels", base["panels"])
               if fig["panels"][j]["stat"] == "aggregate_field"]
        if agg:
            footer = (footer + " · " if footer else "") + "; ".join(f"{f} of aggregate rows (not a mean of requests)" for f in agg)
        out.append({"preset": feed.get("preset", "feed-1x1"), "suffix": "-feed",
                    "xs": [parse_x_key(v) for v in feed.get("x", F["xs"])],
                    "panels": list(feed.get("panels", base["panels"])), "series": list(feed.get("series", base["series"])),
                    "title": feed.get("title", fig["title"]), "subtitle": feed.get("subtitle", fig.get("subtitle", "")),
                    "footer": footer, "alt": feed.get("alt", fig["alt"]), "short": fs})
    for v in out:
        v["uid"] = f"{fig['id']}{v['suffix']}"
        v["file"] = f"{fig['id']}{v['suffix']}.svg"
    return out


def draw(F, var):
    """Lay out one variant with its form; returns (svg, alt, printed list)."""
    fig = F["fig"]
    series = [s for s in fig["series"] if s["name"] in var["series"]]
    SK.check_palette(var["preset"], [s.get("color", "accent1") for s in series])
    return FORMS[fig["form"]].fn(F, var, series)


@form("bars", panels=(1, 1))
def form_bars(F, var, series):
    """Plain horizontal bars, zero-based: one group per x (heading = printed x), one bar per series, the
    printed value at each bar end, optional per-row dots, an annotation on its own line under its bar, reference
    lines across the plot."""
    fig = F["fig"]
    pi = var["panels"][0]
    pan = fig["panels"][pi]
    cv = SK.Canvas(var["preset"], uid=var["uid"])
    p, m, W = cv.p, cv.m, cv.W
    ls, vs, ns = cv.size("label"), cv.size("value"), cv.size("note")
    unit = pan.get("unit", "")
    dots = pan.get("reps") == "dots"
    labels = {s["name"]: var["short"].get(s["name"], s["name"]) for s in series}
    notes = {(a["series"], parse_x_key(a["x"])): a for a in (fig.get("annotations") or [])
             if int(a.get("panel", 0)) == pi}
    refs = [r for r in (fig.get("refs") or []) if int(r.get("panel", 0)) == pi]
    cells = [(x, s, F["cells"].get((pi, s["name"], x))) for x in var["xs"] for s in series]
    drawn = [c for _, _, c in cells if c]
    if not drawn:
        raise SK.LayoutError(f"{fig['id']}{var['suffix']}: nothing to draw")

    def vtext(c):
        return c["printed"] + (f" {unit}" if unit else "")

    vmax = max([c["value"] for c in drawn] + [v for c in drawn if dots for _, v in c["dots"]]
               + [r["value"] for r in refs] + [0.0])
    ticks = SK.linear_ticks(0.0, vmax, 4 if var["preset"].startswith("feed") else 5)
    right = max([SK.text_w(vtext(c), vs) for c in drawn])
    right = max(right + p["dot_r"] + 8, SK.text_w(SK.fmt_tick(ticks[-1]), cv.size("tick")) / 2 + 2)
    longest = max(labels.values(), key=lambda t: SK.text_w(t, ls))
    G = SK.gutter(list(labels.values()), ls, pad=0)
    x0 = m + G + 8
    plot_w = W - m - right - x0
    if plot_w < p["min_plot"]:
        raise SK.LayoutError(f"{fig['id']}{var['suffix']} ({var['preset']}): the series label {longest!r} and the "
                             f"printed values leave {plot_w:.0f} px for the bars, the minimum is {p['min_plot']}; "
                             f"shorten it via short_labels in the spec")
    sc = SK.Linear(0.0, ticks[-1], x0, x0 + plot_w)
    bh, gap, gg = p["bar_h"], p["row_gap"], p["group_gap"]
    y = cv.header(var["title"], var["subtitle"])
    if refs:
        y += ns + 6
    head_h = ls + 6
    note_h = ns + 6                                   # an annotation sits on its own line under its bar
    n_notes = sum(1 for x, s, c in cells if c and (s["name"], x) in notes)
    rows_h = (len(var["xs"]) * head_h + len(var["xs"]) * len(series) * (bh + gap) + n_notes * note_h
              + (len(var["xs"]) - 1) * gg - gap)
    axis_label = f"{pan.get('label', pan['metric'])}" + (f" ({unit})" if unit else "")
    ts, asz = cv.size("tick"), cv.size("axis")
    block_h = rows_h + gap + ts * 1.3 + 4 + (asz * 1.3 + 4)
    fh = cv.footer_height(var["footer"])
    if cv.H is not None:                              # fixed canvas: centre the plot between header and footer
        y += max(0.0, (cv.H - m - fh - y - block_h) / 2)
    top, bot = y, y + rows_h + gap
    y_axis_end = cv.x_axis(sc, ticks, top - 2, bot, label=axis_label)
    printed = []
    for r in refs:
        txt = r["label"]
        cv.ref_line(sc(r["value"]), top - 2, bot, txt, tip=f"{txt} ({r['_prov']})")
        printed.append({"text": txt, "kind": "reference", "value": r["value"], "provenance": r["_prov"],
                        "source": r.get("source", "as written in the spec"), "panel": pi})
    yy = top
    for x in var["xs"]:
        xt = x_text(fig, x)
        cv.text(m, yy + ls, xt, "label", bold=True, cls="t", what="x label")
        yy += head_h
        for s in series:
            c = F["cells"].get((pi, s["name"], x))
            cy = yy + bh / 2
            cv.text(x0 - 8, cy + ls * 0.35, labels[s["name"]], "label", "end", what="series label")
            if c is None:
                cv.text(x0 + 6, cy + ns * 0.35, "no rows", "note", what="missing value")
                yy += bh + gap
                continue
            tip = (f"{s['name']} at {xt}: {vtext(c)} — {c['stat_text']}; rows {', '.join(c['labels'])}; "
                   f"{c['source']}")
            cv.bar(x0, yy, sc(c["value"]) - x0, bh, SK.color(s.get("color", "accent1")), tip,
                   data={"series": s["name"], "x": x})
            end = sc(c["value"])
            if dots and c["dots"]:
                px = [sc(v) for _, v in c["dots"]]
                cv.rep_dots(px, cy, bh * 0.5, [f"{s['name']} at {xt}, {t}: {v:g} {unit}".rstrip()
                                               for t, v in c["dots"]], data={"series": s["name"], "x": x})
                end = max([end] + [v + p["dot_r"] for v in px])
            tx = end + 6
            cv.text(tx, cy + vs * 0.35, vtext(c), "value", what="printed value")
            printed.append({"text": c["printed"], "kind": "value", "cell": c})
            yy += bh
            n = notes.get((s["name"], x))
            if n:
                cv.text(x0, yy + ns * 0.95, n["text"], "note", what="annotation")
                printed.append({"text": n["text"], "kind": "annotation", "provenance": n["_prov"],
                                "source": "as written in the spec (not computed)", "panel": pi,
                                "series": s["name"], "x": x})
                yy += note_h
            yy += gap
        yy += gg
    if cv.H is None:
        end_y = cv.footer(y_axis_end, var["footer"])
    else:
        fy = cv.H - m - fh
        if y_axis_end > fy + 0.5:
            raise SK.LayoutError(f"{fig['id']}{var['suffix']} ({var['preset']}): the plot ends at y {y_axis_end:.0f} "
                                 f"but the footer starts at {fy:.0f}; show fewer x/series in `feed` or shorten "
                                 f"the title, subtitle or footer")
        end_y = cv.footer(fy, var["footer"])
    svg, alt = cv.render(var["alt"], end_y)
    var["texts"] = list(cv.texts)
    return svg, alt, printed


# ============================================================ outputs
NUM_RE = re.compile(r"\d[\d,]*(?:\.\d+)?")


def alt_warnings(fid, alt, texts):
    """Numbers in the alt text that appear in no text of the figure (a warning, not an error: the check is
    lexical). `texts` = every string the form printed (title, labels, values, ticks, footer)."""
    have = {n for t in texts for n in NUM_RE.findall(t)}
    return [f"{fid}: alt text number {n!r} is printed nowhere in the figure"
            for n in NUM_RE.findall(alt) if n.rstrip(",") not in have]


def table_twin(F):
    fig = F["fig"]
    L = []
    for pi, pan in enumerate(fig["panels"]):
        unit = pan.get("unit", "")
        L.append(f"| {fig['x'].get('name', 'x')} | " + " | ".join(
            f"{s['name']} — {pan.get('label', pan['metric'])}" + (f" ({unit})" if unit else "") for s in fig["series"]) + " |")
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
    return "\n".join(L)


def values_md(D, rendered):
    L = [f"# Figure values — {D['spec'].get('article', '')} (generated by `bench/core/figures.py`; do not edit)", ""]
    if D["draft"]:
        L += ["**DRAFT render: at least one input is not committed (see sources.json).**", ""]
    L += [f"Spec `{D['spec_rel']}` (sha256 `{D['spec_sha'][:16]}…`); inputs and hashes in `sources.json`. "
          "Every value printed in a figure is listed with its statistic, rows, source file and provenance.", ""]
    for F, outs in rendered:
        fig = F["fig"]
        L += [f"## {fig['id']} — {fig['title']}", ""]
        for v, alt, _ in outs:
            L.append(f"- `{v['file']}` ({v['preset']}) alt: {alt}")
        L += ["", "### Table twin", "", table_twin(F), "### Printed values", "",
              "| printed | unit | panel | series | x | statistic | n | raw value | per-row values | provenance | "
              "rows (labels) | source file | expect |", "|---|---|---|---|---|---|--:|--:|---|---|---|---|---|"]
        seen = set()
        for pi, pan in enumerate(fig["panels"]):
            for s in fig["series"]:
                for x in F["xs"]:
                    c = F["cells"].get((pi, s["name"], x))
                    if not c:
                        continue
                    seen.add(id(c))
                    per = ", ".join(f"{val:g}" for _, val in c["dots"]) or "—"
                    exp = f"ok ({c['expect']})" if c.get("expect") else "not in spec"
                    L.append(f"| {c['printed']} | {pan.get('unit', '')} | {panel_key(pan)} | {s['name']} | "
                             f"{x_text(fig, x)} | {c['stat_text']} | {c['n']} | {c['value']:.6g} | {per} | "
                             f"{c['provenance']} | {', '.join(c['labels'])} | `{c['source']}` | {exp} |")
        extra = {}
        for _, _, printed in outs:
            for pr in printed:
                if pr["kind"] != "value":
                    extra[(pr["kind"], pr["text"])] = pr
        for (kind, text), pr in extra.items():
            L.append(f"| {text} | | {panel_key(fig['panels'][pr['panel']])} | {pr.get('series', '')} | "
                     f"{x_text(fig, pr['x']) if 'x' in pr else ''} | {kind} | | "
                     f"{pr['value'] if 'value' in pr else ''} | | {pr['provenance']} | | {pr['source']} | |")
        L.append("")
    return "\n".join(L)


def tool_rev():
    rc, rev = git(HERE, "rev-parse", "HEAD")
    _, dirty = git(HERE, "status", "--porcelain", "--", "figures.py", "svgkit.py")
    return {"git_rev": rev if rc == 0 else None, "dirty": bool(dirty)}


def sources_json(D, outputs):
    return {"tool": {"name": "bench/core/figures.py", **tool_rev(),
                     "python": ".".join(map(str, sys.version_info[:3]))},
            "spec": {"path": D["spec_rel"], "sha256": D["spec_sha"]},
            "draft": D["draft"],
            "inputs": [D["inputs"][k] for k in sorted(D["inputs"])],
            "outputs": outputs,
            "png": []}                      # PNG_HOOK: svg2png sidecar entries (Chrome version, font, scale)


# ============================================================ commands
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
        for pi, pan in enumerate(F["fig"]["panels"]):
            for (i, sn, x), c in F["cells"].items():
                if i == pi and x in F["xs"] and not c.get("expect"):
                    D["warnings"].append(f"{F['fig']['id']}: printed {c['printed']!r} ({panel_key(pan)}, {sn}, x {x}) "
                                         f"has no `expect` entry (unchecked)")
    return D, rendered


def write(D, rendered, out_dir):
    os.makedirs(out_dir, exist_ok=True)
    outputs = []
    for F, outs in rendered:
        for v, _, _ in outs:
            b = v["svg"].encode("utf-8")
            with open(os.path.join(out_dir, v["file"]), "wb") as f:
                f.write(b)
            outputs.append({"path": v["file"], "sha256": hashlib.sha256(b).hexdigest(), "preset": v["preset"],
                            "font": SK.PRESETS[v["preset"]]["font"]})
        tw = table_twin(F).encode("utf-8")
        name = f"{F['fig']['id']}-table.md"
        with open(os.path.join(out_dir, name), "wb") as f:
            f.write(tw)
        outputs.append({"path": name, "sha256": hashlib.sha256(tw).hexdigest()})
    with open(os.path.join(out_dir, "values.md"), "w", encoding="utf-8") as f:
        f.write(values_md(D, rendered))
    with open(os.path.join(out_dir, "sources.json"), "w", encoding="utf-8") as f:
        json.dump(sources_json(D, outputs), f, indent=1, ensure_ascii=False)
        f.write("\n")


def main(argv=None):
    ap = argparse.ArgumentParser(prog="figures.py", description=__doc__.split("\n\n")[0],
                                 epilog="Prerequisites: none for SVG (stdlib). Format and presets: see this "
                                        "module's docstring and docs/guides/figures.md.")
    sub = ap.add_subparsers(dest="cmd", required=True)
    for name in ("check", "render"):
        s = sub.add_parser(name)
        s.add_argument("--spec", required=True, help="figures.json (paths inside are repo-relative)")
        s.add_argument("--only", help="comma-separated figure ids")
        s.add_argument("--draft", action="store_true", help="admit uncommitted inputs (warning per file)")
        s.add_argument("--repo", help="repo root (default: git top-level of the spec's dir)")
        if name == "render":
            s.add_argument("--out", help="output dir (default: <spec dir>/img)")
            s.add_argument("--png", action="store_true", help="also rasterise feed SVGs (not wired yet)")
    a = ap.parse_args(argv)
    only = [s.strip() for s in a.only.split(",") if s.strip()] if a.only else None
    if a.cmd == "render" and a.png:
        # PNG_HOOK: call svg2png.check_prereqs() here, BEFORE anything is written; then rasterise each
        # `-feed.svg` at its preset target and append the sidecar entries to sources.json["png"].
        print("figures.py: --png is not wired yet (later task: bench/core/svg2png.py integration); "
              "render SVG now and rasterise separately", file=sys.stderr)
        return 2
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
        n = sum(1 for c in F["cells"].values() if c.get("expect"))
        print(f"{F['fig']['id']}: {len(F['cells'])} values, {n} match expect; "
              f"variants: {', '.join(v['preset'] for v, _, _ in outs)}")
        for (pi, sn, x), c in F["cells"].items():
            print(f"  {panel_key(F['fig']['panels'][pi])}\t{sn}\t{x}\t{c['printed']}\t{c['stat_text']}"
                  + ("\tok" if c.get("expect") else ""))
    if a.cmd == "check":
        print("figures.py check: OK (nothing written)")
        return 0
    out = os.path.abspath(a.out) if a.out else os.path.join(os.path.dirname(os.path.abspath(a.spec)), "img")
    write(D, rendered, out)
    print(f"figures.py render: wrote {sum(len(o) for _, o in rendered)} SVG(s), table twins, values.md, "
          f"sources.json -> {os.path.relpath(out, os.getcwd())}" + (" [DRAFT]" if D["draft"] else ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())
