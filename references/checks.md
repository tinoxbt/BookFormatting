# Checks before every handover

1. Word package validates (only known, explained exceptions).
2. Render the PDF and inspect: half title, title, copyright, TOC, a front-matter page, the first main page (must be recto, arabic 1), a divider, a division opening, a body page, a question page, an answer page, a test and its key, a table page, back-matter openings, any inserted page.
3. Page logic: every element meant to start recto has an odd page number; roman numbering in front matter, arabic from 1 in main matter, continuing in back matter; no running head or folio on display, opening or blank pages; total page count even.
4. Print specs: page size equals trim; gutter meets the printer's current minimum for the final page count; other margins meet minimums; fonts embedded; images at required resolution.
5. TOC: 0 mismatches, no missing link or reference targets.
6. Counts and claims: every number the book states about itself (questions, tests, pages, editions) is true.
7. No duplicate internal IDs; no placeholders, reviewer notes or sources left in the text; list any author-supplied fields still empty (ISBN, edition, URLs).
8. Save a numbered backup and note what changed.

## Scripts for these checks

| Check | Command |
|---|---|
| Sections, numbering, recto breaks, margins, duplicate IDs, missing link targets | `python3 scripts/check_docx.py BOOK.docx` |
| Trim size, even page count, embedded fonts, recto starts, stray marks on blank pages | `python3 scripts/check_pdf.py BOOK.pdf --trim WxH [--bleed B] --recto-starts headings.txt` |
| TOC page numbers | `python3 scripts/check_toc.py BOOK.pdf TOC.json --main-start N` |
| Gutter for the final page count (bands copied from the printer's current spec) | `python3 scripts/gutter.py --bands bands.json --pages N --current G` |
| Option order and balanced keys from recorded seeds | `python3 scripts/seeded_order.py ITEMS.json --seed S [--balance --min A --max B --max-run R]` |

Render the PDF with blank pages kept, e.g. LibreOffice:
`soffice --headless --convert-to 'pdf:writer_pdf_Export:{"IsSkipEmptyPages":{"type":"boolean","value":"false"}}' BOOK.docx`
