# notes.md — venue-philarchive

- Venue: PhilArchive (preprint; `philarchive` in venues.json; ai_status `no-stated-policy`).
  Live re-check 2026-12-16: About (`/help/about.html`), FAQ (`/help/faq.html`), and the
  PhilPapers terms page carry no AI-content rule. The FAQ's only content bar: works must be of
  academic philosophy "so long as they are of professional quality"; deposits are moderated
  by the PhilPapers editorial team (the 2026-10-14 deposit was approved the same day).
- Portal change: the old entry point `https://philarchive.org/rec/new` now returns "Not found".
  The live entry point is `https://philarchive.org/edit` ("Submit a new entry": type of work →
  publication status → first author + title → duplicate check → full form).
- Format: PDF only (manuscript.pdf, generated via pandoc → Word COM from manuscript.md;
  manuscript.docx kept for reuse). Not anonymized — the deposit carries the author byline
  (Horace Chan; no affiliation claimed) and is made under the owner's PhilPapers account.
- Citation style: APA author–date with page numbers for citations to Ginsborg; full reference
  list (PhilArchive imposes no style).
- Word count: 6,508 (abstract, acknowledgements and references excluded) / 7,223 total /
  16 PDF pages / 15 references. PhilArchive has no limit.
- Reply relation: subtitle "A Response to Hannah Ginsborg's 'History of Philosophy as a Source
  of Meaning'" + target PhilPapers record GINHOP-2. The paper also cites Sauer's two Inquiry
  papers (SAUTEO-9, SAUTEO-10). Link plan: after moderation, add the new record on
  https://philpapers.org/citations/GINHOP-2 ("Add directly by record ID"); PhilPapers has no
  submitter-settable "direct reply" field, so the citation link is the relation the site
  supports.
- ai-disclosure.md included despite no venue policy — pipeline standing rule; the manuscript
  carries an Acknowledgements section disclosing AI assistance.
- Conversion check 2026-12-16 (polished version): DOCX re-opened (122 non-empty paragraphs,
  empty author metadata); PDF 16 pages, 240,776 bytes, 54,316 extractable characters, no TODO/citeturn
  artifacts; abstract = the author's own (250 words).

## Mechanics learned this session (2026-12-16)

- The form's radio buttons are opacity-zero inputs inside `<label class="b-radio">`; the
  quick-category "buttons" are `<span role="button" class="category-name-action">`. Locator
  clicks time out because the embedded browser reports `document.hidden = true`, so
  `requestAnimationFrame` never fires and CSS transitions (including modal close animations)
  stall. Typing (`fill`/`selectOption`) and `screenshot()` work; clicks must be invoked in the
  page (`element.click()` via `evaluate`).
- File upload: start `publish/scripts/cors_serve.py 8126 <venue folder>`, then from the
  philarchive.org page fetch `http://127.0.0.1:8126/manuscript.pdf`, build a `File`, assign it
  to `input#uploadFile` inside `iframe[src*="upload.pl"]` through a `DataTransfer`, and
  dispatch `change`. The iframe then shows "File uploaded".

## Suggested form values

| Field | Value |
|---|---|
| Type of work | Article or Chapter |
| Publication status | Unpublished |
| Language | English |
| Keywords | epistemic independence; history of philosophy; metaphilosophy; artificial intelligence; conceptual reconstruction; philosophical education |
| Categories | Metaphilosophy; Philosophy of Artificial Intelligence; History of Western Philosophy, Misc; Teaching Philosophy |
