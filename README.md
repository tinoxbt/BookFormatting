# book-manuscript-formatting

A Claude skill for formatting book manuscripts for print and ebook. It sets the page format (front, main and back
matter; page sides; numbering; running heads; layout; typography; table of contents; recurring blocks such as questions,
tests, tables and glossaries) and the checks that prove a build is right. It holds no book content: structure, titles,
counts and publisher details come from each book, and printer limits come from the printer's current specification.

## Layout

```
SKILL.md                 core workflow and page rules (loaded first)
references/              detailed rules, read as needed
templates/               style sheet, project rulebook, handover summary
scripts/                 checks and deterministic ordering (Python 3, standard library)
tests/                   sample book + run_tests.sh
```

## Scripts

| Script | Purpose |
|---|---|
| `check_docx.py` | Sections, page-number formats and restarts, recto breaks, margins, duplicate IDs, missing link targets |
| `check_pdf.py` | Trim size, even page count, embedded fonts, recto starts, stray marks on blank pages |
| `check_toc.py` | TOC page numbers against where headings print |
| `gutter.py` | Minimum gutter for a page count from the printer's band table (supplied as JSON) |
| `seeded_order.py` | Option order and balanced answer keys from recorded seeds |

Requirements: Python 3.9+, poppler-utils (`pdfinfo`, `pdffonts`, `pdftotext`); for the tests also `python-docx` and
LibreOffice.

## Test

```
bash tests/run_tests.sh
```

The bare sample deliberately ends on an odd page, so `check_pdf.py` reports one failure (odd total page count); every
other check should pass and the seeded ordering must be identical across runs.

## Install

Zip the folder contents (SKILL.md at the top level) as `book-manuscript-formatting.skill` and add it as a skill, or copy
the folder into your skills directory.
