#!/usr/bin/env node
/**
 * Sync canonical articles from ../docs/articles/<id>-<slug>/ into Astro's
 * build-time content and public asset directories (gitignored).
 * Single source of truth stays in docs/articles/.
 */
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = path.dirname(fileURLToPath(import.meta.url));
const SITE_DIR = path.resolve(__dirname, '..');
const REPO_ROOT = path.resolve(SITE_DIR, '..');
const ARTICLES_SRC = path.join(REPO_ROOT, 'docs', 'articles');
const CONTENT_OUT = path.join(SITE_DIR, 'src', 'content', 'articles');
const PUBLIC_OUT = path.join(SITE_DIR, 'public', 'articles');
const BASE_PATH = '/r9700';

const SKIP_DIRS = new Set(['assets', 'linkedin']);

function parseMeta(raw) {
  const m = raw.match(/^\s*<!--\s*article\b([\s\S]*?)-->/);
  if (!m) return {};
  const meta = {};
  for (const line of m[1].split('\n')) {
    const kv = line.match(/^\s*([\w-]+)\s*:\s*(.*?)\s*(?:\s{2,}.*)?$/);
    if (kv) meta[kv[1]] = kv[2];
  }
  return meta;
}

function cleanSlug(folderName) {
  return folderName.replace(/^s\d+-\d+-/, '');
}

function escapeYaml(str) {
  return JSON.stringify(str);
}

fs.rmSync(CONTENT_OUT, { recursive: true, force: true });
fs.rmSync(PUBLIC_OUT, { recursive: true, force: true });
fs.mkdirSync(CONTENT_OUT, { recursive: true });
fs.mkdirSync(PUBLIC_OUT, { recursive: true });

let count = 0;
for (const entry of fs.readdirSync(ARTICLES_SRC, { withFileTypes: true })) {
  if (!entry.isDirectory() || SKIP_DIRS.has(entry.name)) continue;
  const srcFolder = path.join(ARTICLES_SRC, entry.name);
  const articlePath = path.join(srcFolder, 'article.md');
  if (!fs.existsSync(articlePath)) continue;

  const raw = fs.readFileSync(articlePath, 'utf-8');
  const meta = parseMeta(raw);
  const slug = cleanSlug(entry.name);

  // Strip HTML comments (meta block, ledger refs, figure comments)
  let body = raw.replace(/<!--[\s\S]*?-->/g, '').trim();

  // Extract H1 title and remove duplicate H1 from body (layout renders H1)
  const h1Match = body.match(/^#\s+(.+)$/m);
  const title = h1Match ? h1Match[1].trim() : slug;
  if (h1Match) {
    body = body.replace(/^#\s+.+\n+/, '').trim();
  }

  // Extract first bold paragraph as description fallback
  const descMatch = body.match(/^\*\*([\s\S]+?)\*\*/);
  const description = descMatch
    ? descMatch[1].replace(/\s+/g, ' ').trim()
    : title;

  // Copy img/ SVG and PNG assets
  const imgSrc = path.join(srcFolder, 'img');
  let ogImage = '';
  if (fs.existsSync(imgSrc)) {
    const imgDest = path.join(PUBLIC_OUT, slug, 'img');
    fs.mkdirSync(imgDest, { recursive: true });
    for (const f of fs.readdirSync(imgSrc)) {
      if (f.endsWith('.svg') || f.endsWith('.png')) {
        fs.copyFileSync(path.join(imgSrc, f), path.join(imgDest, f));
      }
    }
    if (fs.existsSync(path.join(imgDest, 'F1-feed-1080x1080.png'))) {
      ogImage = `${BASE_PATH}/articles/${slug}/img/F1-feed-1080x1080.png`;
    } else if (fs.existsSync(path.join(imgDest, 'F1-2x.png'))) {
      ogImage = `${BASE_PATH}/articles/${slug}/img/F1-2x.png`;
    }
  }

  // Rewrite relative img/ paths to public site paths
  body = body.replace(/\]\(img\/([^)]+)\)/g, `](${BASE_PATH}/articles/${slug}/img/$1)`);

  const frontmatter = [
    '---',
    `title: ${escapeYaml(title)}`,
    `description: ${escapeYaml(description)}`,
    `articleId: ${escapeYaml(meta.id || entry.name)}`,
    `folder: ${escapeYaml(entry.name)}`,
    `updated: ${escapeYaml(meta.updated || '2026-12-01')}`,
    `published: ${escapeYaml(meta.published || 'none')}`,
    `version: ${escapeYaml(meta.version || '1')}`,
    ...(ogImage ? [`ogImage: ${escapeYaml(ogImage)}`] : []),
    '---',
    '',
  ].join('\n');

  fs.writeFileSync(path.join(CONTENT_OUT, `${slug}.md`), frontmatter + body + '\n', 'utf-8');
  count += 1;
  console.log(`synced: ${entry.name} -> /articles/${slug}/`);
}

console.log(`sync-articles: ${count} article(s) synced.`);
