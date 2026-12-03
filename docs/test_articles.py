#!/usr/bin/env python3
"""Unit tests for docs/articles.py (the article pipeline's free checks, index, figure list and stat).

Builds a synthetic article folder in a temp dir that passes every check, then breaks it one way per test, so a
regression in a rule (or a rule that starts firing on clean text) fails the suite.

Run:  python3 docs/test_articles.py -v
"""
import io
import json
import os
import shutil
import sys
import tempfile
import unittest
from contextlib import redirect_stdout

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import articles  # noqa: E402

# Scratch under the project's ignored tmp/, never machine /tmp (CLAUDE.md iron rule 19).
SCRATCH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tmp", "unit")
os.makedirs(SCRATCH, exist_ok=True)

ARTICLE = """<!-- article
id: S9.9
version: 1
updated: 2026-11-24
published: none
skeleton: docs/analysis/x.md
plan: docs/analysis/y.md
-->

# One flag took decode from 16.6 to 110.2 tok/s

I measured 16.6 tok/s at 10k and 110.2 tok/s with the flag, 6.6× faster (`MEASURED`, n=3).
The run was on 2026-11-04 at 17:02. A single digit like 3 needs no row; nor does R9700, 35B or b11448.

> **FIGURE F1 (spec, not drawn yet):** decode per depth.

```mermaid
flowchart LR
  A[default backend] --> B[triton_unfused]
```

Command: `vllm serve --max-num-seqs 64` and

```
--gpu-memory-utilization 0.93
```

## Appendix A — every request

<!-- ledger: 7 -->
| label | decode |
|---|---:|
| a | 15.58 |
| b | 17.07 |
"""

POST = """<!-- post · S9.9 -->

One flag took decode from 16.6 to 110.2 tok/s on one AMD card.

#vLLM #ROCm

---

**Image:** Figure F1 phone variant; see figures.md. 1080×1080.

**Alt text:** Two bars: 16.6 and 110.2 tok/s.
"""

SOURCES = """# Number ledger

| # | number as printed | meaning | provenance | source |
|---|---|---|---|---|
| 1 | 16.6 | decode | MEASURED | `docs/articles.py` |
| 2 | 110.2 | decode | MEASURED | rows |
| 3 | 6.6× | ratio | INFERRED | 110.2 / 16.6 |
| 4 | 2026-11-04 17:02 | report stamp | — | 1702 |
| 7 | Appendix A table | per-request rows | MEASURED | rows |
"""

FIGURES = """# Figures

## F1 — decode per depth

- **Status:** `gap` — G4 (paired bars per depth).
"""

NOTES = "# Notes\n\n## OWNER items\n\n- OWNER: data access.\n"


class Base(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.mkdtemp(dir=SCRATCH)
        self.dir = os.path.join(self.tmp, "s9-9-test")
        os.makedirs(self.dir)
        self.files = {"article.md": ARTICLE, "post.md": POST, "sources.md": SOURCES, "figures.md": FIGURES,
                      "notes.md": NOTES}
        self.write()

    def tearDown(self):
        shutil.rmtree(self.tmp)

    def write(self):
        for name, text in self.files.items():
            with open(os.path.join(self.dir, name), "w", encoding="utf-8") as f:
                f.write(text)

    def change(self, name, old, new):
        self.assertIn(old, self.files[name])
        self.files[name] = self.files[name].replace(old, new)
        self.write()

    def errors(self, publish=False):
        return articles.check(self.dir, publish=publish)["errors"]

    def assertError(self, fragment, publish=False):
        errs = self.errors(publish)
        self.assertTrue(any(fragment in e for e in errs), f"no error containing {fragment!r} in {errs}")


class CleanFolder(Base):
    def test_clean_folder_passes(self):
        r = articles.check(self.dir)
        self.assertEqual(r["errors"], [])
        self.assertEqual(r["warnings"], [])
        self.assertEqual(r["info"]["meta"]["id"], "S9.9")
        self.assertEqual(r["info"]["figures"], {"ready": 0, "tool-run": 0, "gap": 1})

    def test_image_note_is_not_reader_text(self):
        # "see figures.md" and 1080 sit in the **Image:** note, which is not published.
        self.assertNotIn("figures.md", " ".join(self.errors()))

    def test_covered_table_skips_cells_but_line_numbers_stay_true(self):
        self.change("sources.md", "| 7 | Appendix A", "| 8 | Appendix A")
        errs = self.errors()
        self.assertTrue(any("names no ledger row" in e for e in errs))
        line = ARTICLE.splitlines().index("| a | 15.58 |") + 1
        self.assertIn(f"article.md:{line}: number `15.58`", " ".join(errs))


class Rules(Base):
    def test_missing_file(self):
        os.remove(os.path.join(self.dir, "notes.md"))
        self.assertError("missing file: notes.md")

    def test_meta_block_required(self):
        self.change("article.md", "<!-- article\n", "<!-- draft\n")
        self.assertError("line 1 must be the `<!-- article")

    def test_meta_key_and_published_format(self):
        self.change("article.md", "version: 1\n", "")
        self.assertError("missing `version:`")
        self.change("article.md", "published: none", "published: soon")
        self.assertError("published must be")

    def test_number_without_ledger_row(self):
        self.change("article.md", "n=3).", "n=3). Peak 31,918 MiB.")
        self.assertError("number `31,918` has no ledger row")

    def test_numbers_in_code_are_not_checked(self):
        self.assertFalse(any("0.93" in e or "64" in e for e in self.errors()))

    def test_planning_id_and_internal_file(self):
        self.change("article.md", "I measured", "As S5.4 and figures.md say, I measured")
        errs = " ".join(self.errors())
        self.assertIn("`S5.4`", errs)

    def test_hype_and_ai_tell(self):
        self.change("article.md", "I measured", "A blazing result. I delve and measured")
        self.assertError("hype marker: `blazing`")
        self.assertError("AI-prose tell: `delve`")

    def test_first_person_plural_is_a_warning(self):
        self.change("article.md", "I measured", "We measured")
        r = articles.check(self.dir)
        self.assertEqual(r["errors"], [])
        self.assertTrue(any("first person plural" in w for w in r["warnings"]))

    def test_figure_reference_without_block(self):
        self.change("article.md", "FIGURE F1", "FIGURE F2")
        self.assertError("FIGURE F2 has no `## F2` block")

    def test_gap_names_its_capability(self):
        self.change("figures.md", "G4 (paired bars per depth).", "nothing draws it.")
        self.assertError("names a G-number or `NEW:")
        self.change("figures.md", "nothing draws it.", "NEW: a derived-line chart.")
        self.assertEqual(self.errors(), [])

    def test_unknown_status(self):
        self.change("figures.md", "`gap`", "`drawn`")
        self.assertError("status must be one of")

    def test_hashtags(self):
        self.change("post.md", "#vLLM #ROCm", "#vLLM #ROCm #AMD #LLM")
        self.assertError("4 hashtags")

    def test_post_alt_text_numbers_are_checked(self):
        self.change("post.md", "16.6 and 110.2", "16.6 and 111.0")
        self.assertError("post.md:11: number `111.0`")

    def test_raw_data_paths(self):
        self.change("sources.md", "`docs/articles.py`", "`campaigns/x/tmp/a.log`")
        self.assertError("cites raw data")
        self.change("article.md", "## Appendix A", "[raw](../../../campaigns/x/tmp/a.log)\n\n## Appendix A")
        self.assertError("link into raw data")

    def test_missing_cited_path_and_link(self):
        self.change("sources.md", "`docs/articles.py`", "`docs/no-such-file.md`")
        self.assertError("cited path missing: docs/no-such-file.md")
        self.change("article.md", "## Appendix A", "![chart](../../../no/such.svg)\n\n## Appendix A")
        self.assertError("link target missing: ../../../no/such.svg")

    def test_publish_gates(self):
        self.assertError("figure F1 is `gap`", publish=True)
        self.change("article.md", "n=3).", "n=3). OWNER: confirm.")
        self.assertError("`OWNER:` marker(s) left", publish=True)
        self.change("notes.md", "# Notes", "# Notes\n\nDISPUTED: issue 3.")
        self.assertError("`DISPUTED:` item(s) left", publish=True)


class Readability(Base):
    """The story (above the first bottom section) is prose for people; the appendix is free."""

    def add_ledger(self, *nums):
        self.change("sources.md", "| 7 | Appendix A", "".join(f"| 9 | {n} | x | MEASURED | rows |\n" for n in nums)
                    + "| 7 | Appendix A")

    def test_info_counts_the_story(self):
        rd = articles.check(self.dir)["info"]["readability"]
        self.assertEqual(rd["figures_embedded"], 1)
        self.assertEqual(rd["tables"], 0)  # the Appendix A table is below the story

    def test_dense_numbers(self):
        n = articles.dense_numbers
        self.assertEqual(n("from 16.6 to 110.2 tok/s at 10k, 6.6× faster"), 4)
        self.assertEqual(n("on 2026-11-04 at 17:02, R9700, 35B, b11448, Sly 1.9.1, 3 runs"), 0)
        self.assertEqual(n("`--max-model-len 262000` and 8K, 5%, 32,624 MiB"), 4)

    def test_sentence_and_paragraph_density(self):
        self.add_ledger("15.4", "92.9", "15.8", "67.3", "50k", "100k")
        self.change("article.md", "(`MEASURED`, n=3).", "(`MEASURED`, n=3), and 15.4 against 92.9 at 50k.")
        self.assertError("7 numbers in one paragraph")
        self.change("article.md", ", and 15.4 against 92.9 at 50k.", ", and 15.4 at 50k.")
        self.assertError("6 numbers in one sentence")

    def test_a_number_before_a_full_stop_is_not_a_list_marker(self):
        self.add_ledger("2.95")
        self.change("article.md", "(`MEASURED`, n=3).", "(`MEASURED`, n=3), with 2.95. So it holds.")
        self.assertError("5 numbers in one sentence")  # "95. " mid-paragraph must not be eaten as a marker

    def test_long_paragraph(self):
        self.change("article.md", "I measured", "word " * 120 + "I measured")
        self.assertError("-word paragraph (at most 110)")

    def test_overall_density_needs_a_story_of_some_length(self):
        self.assertFalse(any("per 100 words" in e for e in self.errors()))
        filler = "\n\n".join("Decode rose from 16.6 to 110.2 with `flag` set on `card`." for _ in range(40))
        self.change("article.md", "Command:", filler + "\n\nCommand:")
        self.assertError("numbers per 100 words of story prose")
        self.assertError("inline code spans per 100 words of story prose")

    def test_table_in_the_story(self):
        wide = "| a | b | c | d | e | f | g |\n|---|---|---|---|---|---|---|\n| 1 | 2 | 3 | 4 | 5 | 6 | 7 |\n"
        self.change("article.md", "Command:", wide + "\nCommand:")
        self.assertError("7-column table in the story")
        self.change("article.md", wide, "| a | b |\n|---|---|\n| x | 16.6, 110.2 (6.6×) at 10k |\n")
        self.assertError("4 numbers in one table cell")

    def test_appendix_is_free(self):
        self.add_ledger("15.4", "92.9", "15.8", "67.3")
        self.change("article.md", "| b | 17.07 |", "| b | 17.07 |\n\nRaw: 16.6, 110.2, 15.4, 92.9, 15.8, 67.3, 16.6, 110.2.")
        self.assertEqual(self.errors(), [])

    def test_icons_and_emoji(self):
        self.change("article.md", "I measured", "\u2713 I measured")
        self.assertError("icon or emoji `\u2713`")
        self.change("post.md", "One flag took", "\U0001F449 One flag took")
        self.assertError("post.md:3: icon or emoji")

    def test_a_story_needs_a_figure(self):
        self.change("article.md", "```mermaid", "```text")
        self.assertError("no figure in the story")


class IndexAndFigures(Base):
    def setUp(self):
        super().setUp()
        self.saved = (articles.ARTICLES, articles.INDEX)
        articles.ARTICLES, articles.INDEX = self.tmp, os.path.join(self.tmp, "INDEX.md")
        with open(os.path.join(self.tmp, "2026-07-16-old-piece.md"), "w") as f:
            f.write("# An old piece\n")

    def tearDown(self):
        articles.ARTICLES, articles.INDEX = self.saved
        super().tearDown()

    def run_cmd(self, argv):
        out = io.StringIO()
        with redirect_stdout(out):
            code = articles.main(argv)
        return code, out.getvalue()

    def test_index_lists_folder_and_legacy_and_check_detects_drift(self):
        code, _ = self.run_cmd(["index"])
        self.assertEqual(code, 0)
        with open(articles.INDEX) as f:
            text = f.read()
        self.assertIn("| S9.9 | [One flag took decode from 16.6 to 110.2 tok/s](s9-9-test/article.md) | 1 ", text)
        self.assertIn("| 2026-07-16 | [An old piece](2026-07-16-old-piece.md) | — |", text)
        self.assertEqual(self.run_cmd(["index", "--check"])[0], 0)
        self.change("article.md", "version: 1", "version: 2")
        self.assertEqual(self.run_cmd(["index", "--check"])[0], 1)

    def test_figure_work_list_groups_by_gap(self):
        code, out = self.run_cmd(["figures"])
        self.assertEqual(code, 0)
        self.assertIn("## G4\n- S9.9 F1 — decode per depth", out)


class Stat(unittest.TestCase):
    def test_mean_is_not_the_stored_p50(self):
        tmp = tempfile.mkdtemp(dir=SCRATCH)
        try:
            p = os.path.join(tmp, "results.jsonl")
            rows = [{"kind": "request", "label": "k7-100000", "decode_tok_s": v} for v in (19.22, 14.22, 14.08)]
            rows.append({"kind": "aggregate", "label": "k7-100000", "decode_tok_s": 14.22})
            with open(p, "w") as f:
                f.write("\n".join(json.dumps(r) for r in rows) + "\n")
            out = io.StringIO()
            with redirect_stdout(out):
                code = articles.main(["stat", p, "--field", "decode_tok_s", "--where", "kind=request",
                                      "--group", "label"])
            self.assertEqual(code, 0)
            self.assertIn("n=3\tmean=15.84\tmedian=14.22", out.getvalue())
        finally:
            shutil.rmtree(tmp)


if __name__ == "__main__":
    unittest.main()
