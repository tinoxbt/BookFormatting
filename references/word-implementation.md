# Word implementation notes

- Front, main and back matter are separate sections. Main matter section: page numbers restart at 1, arabic. Front matter: lowercase roman starting at 1.
- "Start recto" = section break of type odd page. Opening pages without running heads = "different first page" for that section. Verso/recto running heads = "different odd and even pages" in document settings.
- Mirror margins on; inside margin = the gutter value; keep the separate Word gutter field at 0 to avoid doubling.
- Copied paragraphs get fresh internal IDs (no duplicate paragraph IDs or bookmarks). New header/footer parts get their own relationship IDs and content-type entries.
- Never use blank paragraphs to push content to a new page; use page or section breaks.
