# The article standard

What a finished series article looks like, and why. The writer follows it, the reader reviewer judges against it,
and `python3 docs/articles.py check` enforces the parts a script can count. Where this file and the older house
style (plan §2 in `docs/analysis/2026-11-24-0340-tier-a-writing-and-visual-plan.md`) differ, this file wins; the
plan's number phrasing (§2.3), hype and machine-prose lists (§2.6, §2.7) and chart rules (§3) still apply.

## Why this standard exists

Version 2 of the first three articles (2026-12-02) passed every check and was unreadable. The story prose carried
15 to 21 numbers per 100 words, the opening table had eight or nine columns with full model ids in every row, one
article had no figure at all, and tables used check marks and codes from the repo's own vocabulary. The owner's
verdict: written for a machine, not for people. The cause was a pipeline that rewarded coverage (every number in,
fewer words) and never asked whether a person could follow it.

The benchmark is the best engineering writing on the web: Unsloth's model and quantisation write-ups, Simon
Willison's notes, the Cloudflare and Fly.io engineering blogs. They share the same habits:

- One article answers one question, and the reader knows the answer within the first hundred words.
- A picture of the main result comes early.
- The text explains why something happens, in plain words. The mechanism is what readers remember and pass on.
- The path is told with its dead ends. What the author expected and got wrong is the most readable part, and it is
  also what makes the amount of work visible.
- Prose explains, tables hold what readers look up, figures show patterns, the appendix holds everything else.
- It ends with something the reader can do: a command, a setting, a rule for choosing.
- Limits are stated briefly and specifically.

## The reader

A practitioner: someone who runs local models or is deciding whether to, an ML-infrastructure or platform engineer,
a tech lead choosing hardware. They know LLM serving basics (prefill, decode, KV cache, quantisation, context
length). They do not know AMD's stack, this repo, or its working vocabulary. They are short of time and suspicious
of benchmarks.

A second reader wants to verify or reproduce. The bottom sections serve them, and their needs never interrupt the
story.

## Three reading depths

Write so that each depth is complete on its own.

| Depth | What the reader looks at | What they must come away with |
|---|---|---|
| 30 seconds | title, subtitle, opening, the short version, the hero figure | the result, its condition, its cost, what to do |
| 5 minutes | the story sections with their figures | why it happens, how it was found, when it does not apply |
| verify | the bottom sections | exact setup, full tables, commands, every caveat |

Test for the first two depths: read only the title, the headings, the figures and their captions. If the story does
not stand, the headings or the figures are wrong.

## Structure

The order below is the default. Sections are named for what they say, not for their role.

1. **Title, subtitle, byline.** The title is a claim a reader can check, with the anchor number and its condition,
   in about fourteen words or fewer and without an exclamation mark. The subtitle says in one plain sentence what it
   means for the reader. Byline: `*Peter Dajka · <date> · independent, self-purchased hardware*`.
2. **Opening, 80 to 150 words.** First person. The situation, what I wanted, what surprised me, and the answer. No
   hardware inventory, no list of versions, no disclosure block.
3. **`## The short version`.** Three to five bullets of one sentence each: the result, the condition, the cost, what
   to do. At most two numbers per bullet.
4. **The hero figure**, directly after: the one picture of the main result.
5. **Three to six story sections.** Each heading states a finding ("Decode stays flat because every step expands all
   256 experts", not "Results" or "Analysis"). Inside a section the natural order is: what I expected or asked, what
   I did, what happened (a figure or a small table), why, and what follows for the reader. Do not print labels such
   as "Goal:" or "Takeaway:"; the heading carries the finding and the last sentence carries the consequence.
6. **`## What to run`** (or a title that fits): the recommendation as a short decision table or a numbered list,
   scoped to what was measured, with the exact flag or command in a code block.
7. **`## What I did not measure`**: bullets, each naming one limit and what it means for the reader's decision.
8. **A closing summary in the owner's voice**: two or three items (the lesson, what is still missing, what comes
   next). It gives a judgement; it does not repeat the short version.
9. **Bottom sections**, exempt from the density limits: `## How I measured` (a setup table with hardware, software
   versions and exact model ids; the method in a few sentences; one sentence on provenance), `## Reproduce`,
   `## Appendix A` and further appendices (full tables, per-request rows, long configurations), `## Glossary` when
   more than five terms need one, `## Corrections`, `## Disclosure`.

Length: about 1,500 to 2,500 words of story is the usual range, a guide and not a limit (owner 2026-12-04). A story
may run longer when every section carries a finding the reader needs; say in `notes.md` why it does. Length is never
a reason to drop a finding or to pack numbers tighter, and never a reason to pad. The bottom sections are as long as
the evidence needs.

## What goes in, what goes where

The sources hold far more than an article can carry. For every candidate fact ask:

1. Does it change what the reader would run or buy?
2. Does it contradict what most people assume?
3. Does it explain a mechanism that transfers to other setups?
4. Is it a trap that costs hours (a silent failure, a health check that lies, a default that hurts)?
5. Can the reader reproduce it with one command?

A fact that passes none of these goes to the appendix or out. A fact that passes but would break the flow becomes a
short aside (a blockquote starting "Side note:") or an appendix item with a pointer from the story.

Before any text, the writer records the selection in `notes.md` under `## Story brief`: the reader and their
decision, the answer in one sentence, the five to seven headline numbers, the arc (expectation, what happened, why,
what follows), the figure plan, what is parked in the appendix, and what the sources hold that is interesting but
unused.

## Showing the work

Months of measurement should be felt without being listed.

- State the scope once, early, in human terms: how long, how many engines, how many runs.
- Tell each dead end as a short story with one number: what I tried, what it did, why I moved on.
- Include one honest "what I got wrong" moment where the sources have one.
- Draw the path (a Mermaid timeline or flow) when the article covers a sequence of attempts.
- Let the bottom sections prove the depth: full tables, commands, links to the campaigns.

## Numbers

The check enforces hard limits on the story: at most 4 numbers in a sentence, 6 in a paragraph, list item or
caption, 8 per 100 words overall, 6 columns in a table and 3 numbers in a table cell. Those are ceilings. The aim is
one or two numbers in a sentence and one comparison in a paragraph.

- **A number never arrives alone.** It has a unit, a condition (which model, at what depth) and a comparison (before
  and after, the baseline, the other engine). A condition stated once holds for the paragraph.
- **Ratios come with their absolute pair, once** ("6.6 times faster, 110 against 17 tok/s"), never a bare multiple.
- **Round in prose, be exact in tables.** Prose may say "about 110 tok/s" or "roughly 15 seconds"; the table or
  figure beside it carries 110.2. The ledger row for a rounded number names the exact value.
- **Sample size and spread** belong in the table or figure footer and in the method section. In the story they
  appear in words only when they change the reading ("a single run, so treat it as a hint").
- **Provenance in plain words.** Measured is the default and is said once, in the method section. Where a number is
  not measured, say so in ordinary language: "derived", "estimated", "the vendor's figure". No upper-case tags in
  the story. The ledger stays strict.
- **Names.** A model or engine gets a short reader name at first mention, with the exact id once in code style
  ("the 4-bit MXFP4 build of Qwen3.8-27B, `RedHatAI/Qwen3.8-27B-MXFP4`"), and the short name afterwards. Exact ids
  for everything live in the setup table. One name per thing through the whole article.
- **No repo vocabulary.** Words like arm, cell, rep, campaign stamp, row label, and internal codes for prompt
  variants or profiles never reach the reader. Describe the thing ("the variant that hands the counting to a
  script").
- **Code style** is for what a reader would type or search for: flags, environment variables, commands, paths, log
  lines, and an exact id at first mention. Not for ordinary names or numbers.
- **No icons, emoji or decorative symbols.** A status is a word: use, review, avoid. An arrow may stand between two
  values in a table; in prose write "from X to Y".

## Tables

A table in the story answers one question, and the sentence before it says which. At most six columns and about
twelve rows. The first column names the thing compared in reader words; units sit in the header; one statistic per
column; one value per cell. Two tables that compare the same things use the same columns. The full table, with
every row and every id, goes to the appendix (mark it `<!-- ledger: <row> -->` so one ledger row covers it).

## Figures

Every article has a hero figure, and every result section has a visual: a figure where there is a pattern to see, a
small table where the reader looks values up. Three to six figures is typical; the count follows the data.

What deserves a figure, and the form that carries it:

| The reader should see | Form |
|---|---|
| a rate against context depth, with or without a fitted slope | `lines` |
| before and after per condition | `paired_bars`, `dumbbell_pair` |
| the spread across runs | `dot_strip` |
| where the time goes | `stacked_split` |
| where two options break even | `crossing` |
| a process, an architecture, a decision path, a timeline of attempts | Mermaid |

**Data figures come only from the tool.** Write the entry in `figures.json`, run
`python3 bench/core/figures.py check --spec <folder>/figures.json`, then `render --png`, then open each PNG and look
at it at phone width. The spec guide is `docs/guides/figures.md`. A committed campaign chart may be embedded when it
passes the plan's chart rules. Nobody writes SVG, plotting code or an ASCII chart by hand (iron rule 6). When the
tool lacks a form, the figure stays a `gap` in `figures.md` and the orchestrator asks the owner about extending the
tool.

**Mermaid is for structure, never for data.** Use a fenced `mermaid` block for a flowchart, a sequence diagram, a
state diagram or a timeline: the path through six engines, how a request moves through a backend, which task goes to
which model. Keep it to about twelve nodes with labels of five words or fewer. A node may carry a number that is in
the ledger (a stage's outcome), but nothing in a Mermaid diagram encodes a magnitude: no `xychart`, no `pie`. GitHub
renders the block as written; the publish step renders it to an image for other channels.

Every figure needs:

- **A title that states the takeaway** in words, with at most two numbers.
- **A caption of one or two sentences**: what to see and the one condition needed to read it. Not a list of
  caveats.
- **Alt text** that gives the values in words (alt text is exempt from the density limits).
- **Legibility at phone width**: short labels, no label on top of a mark.

## Voice

The owner's voice, first person singular. Read `.claude/skills/dp-style/SKILL.md` when it exists (it is the owner's
private style file and is not in git). Without it, the short form is: direct and collegial, technically exact,
active verbs, short paragraphs; ask the question a reader would ask and answer it; every judgement has a reason or a
comparison; admit what went wrong; close with two or three summary items; no hype, no machine-sounding filler, no
icons.

## Before handing in

- The title, headings, figures and captions alone tell the story.
- The opening reads like a person talking when said aloud.
- Every section has a visual, and the hero figure is on the first screen.
- `python3 docs/articles.py check <folder>` prints `OK: 0 errors`, and the readability warnings were read.
- Nothing from the repo's vocabulary is left in reader text.
- A reader could act on the recommendation without opening the appendix.
