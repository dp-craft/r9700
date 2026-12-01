#!/usr/bin/env python3
"""articles.py — the deterministic layer of the article pipeline (skill `article-write`, agents in .claude/agents/).

Each article lives in its own folder, from its first version to publication and after:

    docs/articles/<id>-<slug>/          e.g. docs/articles/s5-4-one-vllm-flag-moe-decode-gap/
      article.md    the long form; line 1 is the meta block below
      post.md       the LinkedIn post
      sources.md    the number ledger: a Markdown table, one row per printed number, with its source
      figures.md    the figure manifest: one `## F<n> — <title>` block per figure with a `**Status:**` line
      notes.md      owner items (`OWNER:`), disputed review issues (`DISPUTED:`), cut candidates

    <!-- article
    id: S5.4
    version: 1                      one review round = one version; the first complete round is version 1
    updated: 2026-11-24
    published: none                 or the publication date (YYYY-MM-DD)
    skeleton: docs/analysis/series-s5-vllm-radiance.md
    plan: docs/analysis/2026-11-24-0340-tier-a-writing-and-visual-plan.md
    -->

The four July articles stay flat files (docs/articles/2026-07-16-*.md + linkedin/) and are listed as legacy.

  articles.py check DIR [--publish] [--json]   free checks before any LLM review; exit 1 on an error.
                                               --publish adds the publication gates (no OWNER/DISPUTED item left,
                                               every figure `ready`).
  articles.py index [--check]                  rewrite docs/articles/INDEX.md (status of every article);
                                               --check exits 1 if it is out of date, without writing.
  articles.py figures                          the figure work list across all articles, grouped by tool gap.
  articles.py stat FILE... --field F [--where K=V ...] [--prefix K=V ...] [--group K]
                                               n / mean / median / min / max of a field over JSONL rows, so a mean
                                               of request rows is never confused with a stored p50.

The word lists (hype, AI-prose tells, planning ids) below are the single source; the plan's house style
(docs/analysis/2026-11-24-0340-tier-a-writing-and-visual-plan.md §2.6–2.7) explains them.
"""
import argparse, glob, json, os, re, statistics, sys

DOCS = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(DOCS)
ARTICLES = os.path.join(DOCS, "articles")
INDEX = os.path.join(ARTICLES, "INDEX.md")
REQUIRED = ("article.md", "post.md", "sources.md", "figures.md", "notes.md")
META_KEYS = ("id", "version", "updated", "published")
STATUSES = ("ready", "tool-run", "gap")
NOT_ARTICLE_DIRS = {"assets", "linkedin"}

META_RE = re.compile(r"\A\s*<!--\s*article\b(.*?)-->", re.S)
COMMENT_RE = re.compile(r"<!--.*?-->", re.S)
FENCE_RE = re.compile(r"^```.*?^```", re.S | re.M)
INLINE_CODE_RE = re.compile(r"`[^`\n]*`")
LINK_RE = re.compile(r"!?\[[^\]]*\]\(([^)\s]+)[^)]*\)")
NUM_RE = re.compile(r"(?<![\w.,/:-])(\d{4}-\d{2}-\d{2}|\d{1,2}:\d{2}|\d[\d,]*(?:\.\d+)?)(?![\w]|[.,]\d|:\d)")
FIG_REF_RE = re.compile(r"FIGURE\s+(F\d+[a-z]?)\b")
FIG_BLOCK_RE = re.compile(r"^##\s+(F\d+[a-z]?)\b(.*)$", re.M)
STATUS_RE = re.compile(r"\*\*Status:\*\*\s*`?([\w-]+)`?(.*)")
GAP_RE = re.compile(r"\bG\d{1,2}[ab]?\b")
PATH_RE = re.compile(r"`((?:docs|campaigns|bench|stack)/[^`\s]+)`")
LINK_PLACEHOLDER_RE = re.compile(r"<[A-Z0-9_-]*LINK>|\[[A-Z0-9_-]*LINK\]")

PLANNING_IDS = re.compile(r"\b(?:AN|RD) §|\b[CTG]\d{1,2}\b|\bS\d\.\d\b|\b(?:tier|slot) [A-D0-9]\b"
                          r"|figures\.md|sources\.md|notes\.md|\bskeleton\b")
HYPE = re.compile(r"game.?chang|blazing|\binsane\b|\bmassive\b|unprecedented|\bcrush|\bdestroy|honest caveat"
                  r"|part we're proud", re.I)
HYPE_IN_CONTEXT = re.compile(r"free lunch|\bup to \d", re.I)  # fine when quoting or correcting; a warning
AI_TELLS = re.compile(r"\bdelve|\bpivotal\b|\blandscape\b|\btapestry\b|\bunlock|\bsupercharge|\belevate"
                      r"|\bseamless|testament to|let that sink|here's the thing|it's not just", re.I)
FIRST_PERSON_SINGULAR = re.compile(r"\bI\b|\bmy\b|\bI'(?:m|ve|d)\b")


def read(path):
    with open(path, encoding="utf-8") as f:
        return f.read()


def parse_meta(text):
    m = META_RE.match(text)
    if not m:
        return None
    meta = {}
    for line in m.group(1).splitlines():
        kv = re.match(r"\s*([\w-]+)\s*:\s*(.*?)\s*(?:\s{2,}.*)?$", line)
        if kv:
            meta[kv.group(1)] = kv.group(2)
    return meta


def _blank(m):
    """Replace a match by as many newlines as it spans, so line numbers stay those of the file."""
    return "\n" * m.group(0).count("\n")


def reader_text(text):
    """What a reader sees: no HTML comments; fenced code kept (commands are reader text too). Line numbers kept."""
    return COMMENT_RE.sub(_blank, text)


def number_text(text):
    """Text whose numbers must be in the ledger: no comments, fenced code, inline code or link targets."""
    t = FENCE_RE.sub(_blank, reader_text(text))
    t = INLINE_CODE_RE.sub(" ", t)
    return LINK_RE.sub(" ", t)


def numbers(text):
    """(line, token) for every number that needs a ledger row: dates, times, and any number with two or more digits
    or a decimal point. Identifiers (R9700, 35B, Qwen3.5, b11448, 1.9.1) and single digits are skipped."""
    out = []
    for i, line in enumerate(text.splitlines(), 1):
        if re.match(r"\s*\d+\.\s", line):  # numbered-list marker
            line = re.sub(r"^\s*\d+\.\s", "", line)
        for m in NUM_RE.finditer(line):
            tok = m.group(1)
            if len(re.sub(r"\D", "", tok)) >= 2 or "." in tok:
                out.append((i, tok))
    return out


def norm(tok):
    """`4,770.3` → `4770.3`; a time `17:02` → `1702`, the form report stamps carry in paths and abbreviations."""
    return tok.replace(",", "").replace(":", "")


def ledger_numbers(sources):
    return {norm(t) for t in re.findall(r"\d{4}-\d{2}-\d{2}|\d{1,2}:\d{2}|\d[\d,]*(?:\.\d+)?", sources)}


def ledger_rows(sources):
    """Row ids (first cell) of the ledger table: `103`, `R11`."""
    return set(re.findall(r"^\|\s*([A-Z]?\d+)\s*\|", sources, re.M))


def covered_tables(text, rows):
    """Line numbers of tables marked `<!-- ledger: <row id> -->` (on the line before the table) whose row exists: a
    table copied verbatim from committed results rows is covered by one ledger row, not one row per cell."""
    lines, out, i = text.splitlines(), set(), 0
    while i < len(lines):
        m = re.match(r"\s*<!--\s*ledger:\s*([A-Z]?\d+)\s*-->", lines[i])
        if m and m.group(1) in rows:
            j = i + 1
            while j < len(lines) and not lines[j].strip():
                j += 1
            while j < len(lines) and lines[j].lstrip().startswith("|"):
                out.add(j + 1)
                j += 1
        i += 1
    return out


def post_parts(post):
    """(published text, post body). The post body ends at the first `---` line. Below it, the paragraph starting
    `**Image:**` is a note for the owner and is not published; the rest (the alt text) is. Line numbers kept."""
    t = reader_text(post)
    t = re.sub(r"^\*\*Image:\*\*.*?(?=\n\s*\n|\Z)", _blank, t, flags=re.S | re.M)
    return t, t.split("\n---\n", 1)[0]


def figures(fig_text):
    """{fid: {"title", "status", "gaps", "new"}} from figures.md blocks."""
    out = {}
    blocks = list(FIG_BLOCK_RE.finditer(fig_text))
    for k, b in enumerate(blocks):
        body = fig_text[b.end(): blocks[k + 1].start() if k + 1 < len(blocks) else len(fig_text)]
        st = STATUS_RE.search(body)
        status = st.group(1) if st else None
        rest = st.group(2) if st else ""
        new = re.search(r"(?:NEW:|new capability:?)\s*(.+)", rest, re.I)
        out[b.group(1)] = {"title": b.group(2).strip(" —-:"), "status": status,
                           "gaps": sorted(set(GAP_RE.findall(rest))), "new": new.group(1).strip(" ,:;—-") if new else ""}
    return out


def words(text):
    return len(re.findall(r"\S+", text))


def check(folder, publish=False):
    """Return {"errors": [...], "warnings": [...], "info": {...}} for one article folder."""
    errors, warnings, info = [], [], {}
    folder = os.path.abspath(folder)
    for name in REQUIRED:
        if not os.path.isfile(os.path.join(folder, name)):
            errors.append(f"missing file: {name}")
    if errors:
        return {"errors": errors, "warnings": warnings, "info": info}
    art, post, src, fig, notes = (read(os.path.join(folder, n)) for n in REQUIRED)

    meta = parse_meta(art)
    if meta is None:
        errors.append("article.md: line 1 must be the `<!-- article ... -->` meta block")
        meta = {}
    for key in META_KEYS:
        if key not in meta:
            errors.append(f"article.md meta: missing `{key}:`")
    if meta.get("published", "none") not in ("none", "") and not re.match(r"\d{4}-\d{2}-\d{2}$", meta["published"]):
        errors.append(f"article.md meta: published must be `none` or YYYY-MM-DD, got `{meta['published']}`")
    info["meta"] = meta

    # Reader text: planning ids, internal file names, hype, AI tells, voice.
    post_pub, post_body = post_parts(post)
    for name, text in (("article.md", reader_text(art)), ("post.md", post_pub)):
        for i, line in enumerate(text.splitlines(), 1):
            for rx, what in ((PLANNING_IDS, "planning id or internal file in reader text"), (HYPE, "hype marker"),
                             (AI_TELLS, "AI-prose tell")):
                m = rx.search(line)
                if m:
                    errors.append(f"{name}:{i}: {what}: `{m.group(0)}`")
            m = HYPE_IN_CONTEXT.search(line)
            if m:
                warnings.append(f"{name}:{i}: `{m.group(0)}`: a hype marker unless quoted or corrected")
            if FIRST_PERSON_SINGULAR.search(line):
                warnings.append(f"{name}:{i}: first person singular; the house voice is \"we\"")

    # Numbers: every number a reader sees has a ledger row (a table marked `<!-- ledger: <row> -->` has one row).
    if not re.search(r"^\|\s*#\s*\|", src, re.M):
        errors.append("sources.md: no ledger table (header row starting `| # |`)")
    have, rows = ledger_numbers(src), ledger_rows(src)
    checked = 0
    for name, raw, text in (("article.md", art, art), ("post.md", post, post_pub)):
        skip = covered_tables(raw, rows)
        for i, tok in numbers(number_text(text)):
            if i in skip:
                continue
            checked += 1
            if norm(tok) not in have:
                errors.append(f"{name}:{i}: number `{tok}` has no ledger row in sources.md")
    for m in re.finditer(r"<!--\s*ledger:\s*([A-Z]?\d+)\s*-->", art):
        if m.group(1) not in rows:
            errors.append(f"article.md: `<!-- ledger: {m.group(1)} -->` names no ledger row")
    info["numbers_checked"] = checked

    # Paths: embedded links exist and never point into raw data; ledger paths exist.
    for name, text in (("article.md", reader_text(art)), ("post.md", post_pub)):
        for target in LINK_RE.findall(text):
            if re.match(r"[a-z]+:", target) or target.startswith("#") or target.startswith("<"):
                continue
            p = os.path.normpath(os.path.join(folder, target.split("#")[0]))
            if re.search(r"(^|/)(tmp|var)/", target):
                errors.append(f"{name}: link into raw data: {target}")
            elif not os.path.exists(p):
                errors.append(f"{name}: link target missing: {target}")
    for p in sorted(set(PATH_RE.findall(src))):
        clean = p.rstrip(".,;:)")
        if re.search(r"(^|/)(tmp|var)/", clean):
            errors.append(f"sources.md: cites raw data: {clean}")
        elif not glob.glob(os.path.join(ROOT, re.sub(r"\{[^}]*\}|\*", "*", clean))):
            errors.append(f"sources.md: cited path missing: {clean}")

    # Figures: every reference has a block; every block has a known status.
    figs = figures(fig)
    for fid in sorted(set(FIG_REF_RE.findall(art))):
        if fid not in figs:
            errors.append(f"article.md: FIGURE {fid} has no `## {fid}` block in figures.md")
    for fid, f in figs.items():
        if f["status"] not in STATUSES:
            errors.append(f"figures.md {fid}: status must be one of {'|'.join(STATUSES)}, got `{f['status']}`")
        elif f["status"] == "gap" and not (f["gaps"] or f["new"]):
            errors.append(f"figures.md {fid}: a `gap` figure names a G-number or `NEW: <capability>`")
    info["figures"] = {s: sum(1 for f in figs.values() if f["status"] == s) for s in STATUSES}

    # Post mechanics (plan §2.2).
    post_body = post_body.strip()
    hashtags = re.findall(r"(?<![\w&])#[A-Za-z]\w*", post_body)
    if len(hashtags) > 3:
        errors.append(f"post.md: {len(hashtags)} hashtags (at most 3)")
    if re.search(r"^#\s.*!", art, re.M):
        errors.append("article.md: `!` in the title")
    first = post_body[:140]
    if not re.search(r"\d", first):
        warnings.append("post.md: no number in the first 140 characters")
    if re.search(r"link in (the )?comments?", post_body, re.I):
        warnings.append("post.md: 'link in comments' rests on lore; one link near the end")
    info["post"] = {"chars": len(post_body), "words": words(post_body), "first_140": first,
                    "distinct_numbers": len({norm(t) for _, t in numbers(number_text(post_body))})}

    owner = len(re.findall(r"OWNER:", reader_text(art) + post_pub))
    prose_no_code = INLINE_CODE_RE.sub("", FENCE_RE.sub(_blank, reader_text(art) + "\n" + post_pub))
    link_placeholders = sorted(set(LINK_PLACEHOLDER_RE.findall(prose_no_code)))
    disputed = len(re.findall(r"DISPUTED:", notes))
    info["owner_items"], info["owner_notes"], info["disputed"] = owner, len(re.findall(r"OWNER:", notes)), disputed
    info["link_placeholders"] = link_placeholders
    body, _, appendix = reader_text(art).partition("\n## Appendix")
    info["words"] = {"body": words(body), "appendices": words(appendix)}
    info["em_dashes"] = art.count("—")

    if publish:
        if owner:
            errors.append(f"publish: {owner} `OWNER:` marker(s) left in article.md / post.md")
        if link_placeholders:
            errors.append(f"publish: unresolved link placeholder(s) in article.md / post.md: {', '.join(link_placeholders)}")
        if disputed:
            errors.append(f"publish: {disputed} `DISPUTED:` item(s) left")
        for fid, f in figs.items():
            if f["status"] != "ready":
                errors.append(f"publish: figure {fid} is `{f['status']}`, not `ready`")
    return {"errors": errors, "warnings": warnings, "info": info}


def article_dirs():
    return sorted(d for d in glob.glob(os.path.join(ARTICLES, "*")) if os.path.isdir(d)
                  and os.path.basename(d) not in NOT_ARTICLE_DIRS and os.path.isfile(os.path.join(d, "article.md")))


def title_of(text):
    m = re.search(r"^#\s+(.+)$", text, re.M)
    return m.group(1).strip() if m else "?"


def render_index():
    rows = ["<!-- generated by docs/articles.py index; do not edit by hand -->", "",
            "# Articles — status", "",
            "One folder per article (`docs/articles/<id>-<slug>/`): `article.md` (meta block on line 1), `post.md`, "
            "`sources.md` (number ledger), `figures.md` (figure manifest), `notes.md`. Workflow: the `article-write` "
            "skill; free checks: `python3 docs/articles.py check <folder>`.", "",
            "| id | title | version | updated | published | words body / appendices / post | figures ready / tool-run / gap "
            "| owner items | check |",
            "|---|---|---|---|---|---|---|---|---|"]
    for d in article_dirs():
        art = read(os.path.join(d, "article.md"))
        r = check(d)
        m, inf = r["info"].get("meta") or parse_meta(art) or {}, r["info"]
        w, fg = inf.get("words", {}), inf.get("figures", {})
        rel = os.path.relpath(d, ARTICLES)
        rows.append(f"| {m.get('id', '?')} | [{title_of(art)}]({rel}/article.md) | {m.get('version', '?')} "
                    f"| {m.get('updated', '?')} | {m.get('published', '?')} "
                    f"| {w.get('body', '?')} / {w.get('appendices', '?')} / {inf.get('post', {}).get('words', '?')} "
                    f"| {fg.get('ready', 0)} / {fg.get('tool-run', 0)} / {fg.get('gap', 0)} "
                    f"| {inf.get('owner_items', '?')} | {'ok' if not r['errors'] else str(len(r['errors'])) + ' errors'} |")
    legacy = sorted(glob.glob(os.path.join(ARTICLES, "[0-9][0-9][0-9][0-9]-*.md")))
    if legacy:
        rows += ["", "## Legacy (flat files, published before the folder layout)", "",
                 "| published | title | post |", "|---|---|---|"]
        for p in legacy:
            name = os.path.basename(p)
            post = os.path.join("linkedin", name)
            rows.append(f"| {name[:10]} | [{title_of(read(p))}]({name}) "
                        f"| {'[post](' + post + ')' if os.path.exists(os.path.join(ARTICLES, post)) else '—'} |")
    return "\n".join(rows) + "\n"


def cmd_check(a):
    r = check(a.folder, publish=a.publish)
    if a.json:
        print(json.dumps(r, indent=1, ensure_ascii=False))
    else:
        inf = r["info"]
        for e in r["errors"]:
            print("ERROR  ", e)
        for w in r["warnings"]:
            print("WARN   ", w)
        if "words" in inf:
            print(f"INFO    words body {inf['words']['body']}, appendices {inf['words']['appendices']}; post "
                  f"{inf['post']['words']} words / {inf['post']['chars']} chars / {inf['post']['distinct_numbers']} "
                  f"distinct numbers; figures {inf['figures']}; numbers checked {inf['numbers_checked']}; OWNER "
                  f"markers {inf['owner_items']} (notes.md mentions {inf['owner_notes']}); DISPUTED {inf['disputed']}; "
                  f"em dashes {inf['em_dashes']}")
            print(f"INFO    post first 140: {inf['post']['first_140']!r}")
        print(f"{'FAIL' if r['errors'] else 'OK'}: {len(r['errors'])} errors, {len(r['warnings'])} warnings")
    return 1 if r["errors"] else 0


def cmd_index(a):
    new = render_index()
    old = read(INDEX) if os.path.exists(INDEX) else ""
    if a.check:
        if new != old:
            print("articles.py: docs/articles/INDEX.md is out of date; run `python3 docs/articles.py index`")
            return 1
        return 0
    with open(INDEX, "w", encoding="utf-8") as f:
        f.write(new)
    print(f"articles.py: INDEX.md rewritten ({len(article_dirs())} article folders)")
    return 0


def cmd_figures(a):
    by_gap, new, ready = {}, [], []
    for d in article_dirs():
        fp = os.path.join(d, "figures.md")
        if not os.path.exists(fp):
            continue
        aid = (parse_meta(read(os.path.join(d, "article.md"))) or {}).get("id", os.path.basename(d))
        for fid, f in figures(read(fp)).items():
            item = f"{aid} {fid} — {f['title']}"
            if f["status"] == "ready":
                ready.append(item)
            for g in f["gaps"]:
                by_gap.setdefault(g, []).append(item)
            if f["new"]:
                new.append(f"{item}: {f['new']}")
            if f["status"] == "tool-run":
                by_gap.setdefault("tool-run (an existing tool makes it)", []).append(item)
    print("# Figure work list (generated by docs/articles.py figures)\n")
    for g in sorted(by_gap, key=lambda s: (not s.startswith("G"), int(re.sub(r"\D", "", s) or 0), s)):
        print(f"## {g}\n" + "\n".join(f"- {i}" for i in by_gap[g]) + "\n")
    if new:
        print("## NEW capabilities (outside the plan's G-list)\n" + "\n".join(f"- {i}" for i in new) + "\n")
    print(f"_ready: {len(ready)} figure(s)_")
    return 0


def cmd_stat(a):
    rows = []
    for path in a.files:
        with open(path, encoding="utf-8") as f:
            for line in f:
                line = line.strip()
                if line.startswith("{"):
                    rows.append(json.loads(line))
    for cond in a.where:
        k, v = cond.split("=", 1)
        rows = [r for r in rows if str(r.get(k)) == v]
    for cond in a.prefix:
        k, v = cond.split("=", 1)
        rows = [r for r in rows if str(r.get(k, "")).startswith(v)]
    groups = {}
    for r in rows:
        groups.setdefault(str(r.get(a.group)) if a.group else "all", []).append(r)
    if not groups:
        print("articles.py stat: no row matches", file=sys.stderr)
        return 1
    for g in sorted(groups):
        for field in a.field:
            vals = [r[field] for r in groups[g] if isinstance(r.get(field), (int, float))]
            if not vals:
                print(f"{g}\t{field}\tn=0")
                continue
            print(f"{g}\t{field}\tn={len(vals)}\tmean={statistics.fmean(vals):.4g}\t"
                  f"median={statistics.median(vals):.4g}\tmin={min(vals):.4g}\tmax={max(vals):.4g}\t"
                  f"values={[round(v, 3) for v in vals]}")
    return 0


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = p.add_subparsers(dest="cmd", required=True)
    c = sub.add_parser("check", help="free checks of one article folder")
    c.add_argument("folder")
    c.add_argument("--publish", action="store_true")
    c.add_argument("--json", action="store_true")
    i = sub.add_parser("index", help="rewrite docs/articles/INDEX.md")
    i.add_argument("--check", action="store_true")
    sub.add_parser("figures", help="figure work list across articles")
    s = sub.add_parser("stat", help="statistics of a field over JSONL rows")
    s.add_argument("files", nargs="+")
    s.add_argument("--field", action="append", required=True)
    s.add_argument("--where", action="append", default=[], metavar="K=V")
    s.add_argument("--prefix", action="append", default=[], metavar="K=V")
    s.add_argument("--group")
    a = p.parse_args(argv)
    return {"check": cmd_check, "index": cmd_index, "figures": cmd_figures, "stat": cmd_stat}[a.cmd](a)


if __name__ == "__main__":
    sys.exit(main())
