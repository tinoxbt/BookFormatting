# Table of contents and cross-references

- Lists the front-matter elements that follow it (with roman folios), then every main- and back-matter element down to the depth chosen in the style sheet (usually Level B, or Level C for reference books), with dot leaders and page numbers.
- Every entry is a clickable link to a bookmark on its heading; every "see page X" is a live page-reference field, never a typed number.
- Page numbers must match the printed pages: assemble → render to PDF with one reference renderer at a fixed version, exporting automatically inserted blank pages (otherwise recto starts and page numbers are wrong) → read each heading's page → write the numbers → assemble and render again; repeat until nothing moves; report if it does not settle.
- Verify: each entry's heading is on the stated page; every link and reference target exists.

## Scripts

- `scripts/check_toc.py BOOK.pdf TOC.json --main-start N` compares each entry's printed page with the page where its heading prints (roman numbers for front matter, arabic from the first main-matter page).
