#!/usr/bin/env python3
"""Unit tests for docs/catalog.py's article rule: an article folder enters the catalog only as its published
article.md; legacy flat articles, linkedin/ and assets/ are unchanged; INDEX.md and the working files never enter.

Run:  python3 docs/test_catalog.py -v
"""
import os
import shutil
import sys
import tempfile
import unittest

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import catalog  # noqa: E402

# Scratch under the project's ignored tmp/, never machine /tmp (CLAUDE.md iron rule 19).
SCRATCH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "tmp", "unit")
os.makedirs(SCRATCH, exist_ok=True)

META = "<!-- article\nid: S9.9\nversion: 1\nupdated: 2026-11-24\npublished: {pub}\n-->\n\n# Title\n"


class ArticleRule(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.mkdtemp(dir=SCRATCH)
        self.saved = (catalog.ROOT, catalog.DOCS)
        catalog.ROOT, catalog.DOCS = self.root, os.path.join(self.root, "docs")
        art = os.path.join(catalog.DOCS, "articles")
        for d in ("s9-9-pub", "s9-8-unpub", "linkedin", "assets"):
            os.makedirs(os.path.join(art, d))
        self.put("articles/s9-9-pub/article.md", META.format(pub="2026-12-01"))
        self.put("articles/s9-8-unpub/article.md", META.format(pub="none"))
        for name in ("post.md", "sources.md", "figures.md", "notes.md"):
            self.put(f"articles/s9-9-pub/{name}", "# x\n")
        self.put("articles/2026-07-16-legacy.md", "# legacy\n")
        self.put("articles/linkedin/2026-07-16-legacy.md", "post\n")
        self.put("articles/INDEX.md", "generated\n")
        self.put("articles/CANDIDATES.md", "plans\n")

    def tearDown(self):
        catalog.ROOT, catalog.DOCS = self.saved
        shutil.rmtree(self.root)

    def put(self, rel, text):
        with open(os.path.join(catalog.DOCS, rel), "w", encoding="utf-8") as f:
            f.write(text)

    def test_only_published_article_md_and_legacy_files(self):
        self.assertEqual(catalog.doc_paths(), [
            "docs/articles/2026-07-16-legacy.md",
            "docs/articles/linkedin/2026-07-16-legacy.md",
            "docs/articles/s9-9-pub/article.md",
        ])

    def test_article_without_meta_block_stays_out(self):
        self.put("articles/s9-9-pub/article.md", "# no meta\n")
        self.assertNotIn("docs/articles/s9-9-pub/article.md", catalog.doc_paths())


if __name__ == "__main__":
    unittest.main()
