---
name: book-manuscript-formatting
description: Use when writing, assembling or formatting a book manuscript for print or ebook: front/main/back matter order, page sides, numbering, running heads, layout, TOC and print checks.
---

# Book manuscript formatting

This skill fixes the **format** of a book. It never fixes the **content**. The book's divisions (whether it has parts, chapters, units, modules, lessons, appendices, practice tests, a glossary, and so on), their names and their number are decided by the writing and research, not by this skill. Titles, names, counts, dates, URLs, ISBNs and publisher details come from the author's material or the author; never invent them and never carry them over from another book. Printer requirements (margins, bleed, page-count limits) are looked up from the printer's current specification at production time, never assumed.

## Files in this skill

| File | Read it when |
|---|---|
| `references/divisions.md` | Setting up the book: front, main and back matter, order, page sides, numbering, running heads |
| `references/layout-and-typography.md` | Writing the style sheet; margins, trim, bleed, fonts, images, typography |
| `references/content-blocks.md` | The book has questions, answers, tests, tables, glossary, bibliography, index or inserted pages |
| `references/toc-and-crossrefs.md` | Building the table of contents or any "see page" reference |
| `references/word-implementation.md` | Producing the Word file (sections, breaks, numbering, headers) |
| `references/ebook.md` | An ebook edition is wanted |
| `references/checks.md` | Before every handover; lists the scripts |
| `templates/style-sheet.md`, `templates/rulebook.md`, `templates/handover.md` | Start of the project and each handover |
| `scripts/*.py` | Checks and deterministic ordering (run with `--help`); `tests/run_tests.sh` proves they work here |

## Workflow

1. **Structure from the content.** After research and outlining, list the book's elements and give each a level from this generic ladder, using only the levels the book needs:
   - Level A: major division (e.g. Part, Book, Domain, Unit)
   - Level B: main division (e.g. Chapter, Lesson, Module)
   - Level C: section; Level D: subsection

   A book may start at Level B or have only sections. Every rule applies by level, whatever the levels are called.
2. **Classify every element** as front matter, main matter or back matter (`references/divisions.md`).
3. **Style sheet.** If the author supplies a template or earlier manuscript, copy formatting from its own paragraphs and do not invent new styles. Otherwise fill `templates/style-sheet.md` and get the author's OK before building. Record decisions and author instructions in `templates/rulebook.md`; re-read it before each work session.
4. **One master file**, with a numbered backup before every change (`master_v<N>_<what>`), built from source files and scripts so the same inputs give the same file. Random choices (option order, test question order) come from recorded seeds (`scripts/seeded_order.py`); never re-draw silently.
5. **Build** following the references; the file adapts to the content, never the reverse.
6. **Two-pass TOC** (`references/toc-and-crossrefs.md`): render, read pages, write numbers, render again until stable.
7. **Check** (`references/checks.md`) and hand over with `templates/handover.md`.

## The page rules in brief

- Recto = right-hand, odd page. Verso = left-hand, even page. "Starts recto" means insert a blank verso if needed.
- **Front matter:** lowercase roman numbers counted from the first page; half title, title page, copyright, dedication and epigraph show no number; the contents and each later front-matter element start recto.
- **Main matter:** arabic numbering restarts at 1 on a recto. The first main element and every Level A divider start recto; Level B openings start recto (or next page if the style sheet says so, for every one).
- **Back matter:** arabic numbering continues; each element starts recto.
- No running head or folio on display pages, opening pages or blank pages; blank pages are fully blank. Verso head = book or Level A title; recto head = Level B (or C) title.
- Mirrored margins; the gutter comes from the printer's current minimum for the **final** page count (`scripts/gutter.py`); total page count even; fonts embedded; widows and orphans controlled; headings keep with next.

## Working with the author

- Work one division at a time when asked; after each, report what changed, the checks run and their results.
- After each stage, check the work against the rulebook and correct any drift before continuing.
- Ask once before building when the author's instructions conflict with each other or with this skill.
- Hand over the master file and the handover summary: changes, counts, TOC result, print-spec check and open author items.
