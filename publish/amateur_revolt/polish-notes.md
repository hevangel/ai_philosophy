# polish-notes.md — The Amateur Revolt

## Run: 2026-12-16 (target venue: RIP Essay Prize 2026, "Humans and AI" → journal *Philosophy*, CUP)

### Word counts
- Source (`articles/amateur_revolt/index.md`): 5,231
- Polished (`polished-en.md`): 6,793 total; 6,482 excluding references
- Prize limit: 8,000 — headroom ≈ 1,200 words. Do not expand further without trimming.

### Provenance (author-confirmed, 2026-12-16)

The original essay was developed as a **philosophical dialogue between the author and
ChatGPT**; the dialogue was subsequently edited into conventional essay form for the site
(`articles/amateur_revolt/index.md`, 2026-10-14). The polished manuscript keeps essay
form — the right format for the prize and for *Philosophy* — but the genesis must be
described in the AI-disclosure at format time (sketch below).

### What was changed (summary)

1. **Structure preserved.** Introduction + Sections I–X + Conclusion, exactly as drafted.
   The author's argument, its conditionals ("may", "could"), and its concessions were kept
   verbatim or near-verbatim throughout.
2. **Abstract** (~215 words) + **7 keywords** added.
3. **Road-map paragraph** added at the end of the Introduction (standard journal apparatus).
4. **Section VII (objections) strengthened** — the five objections were already stated
   clearly but stood unanswered. Each now carries an explicit *Reply* paragraph:
   - *Scarcity of judgement*: grounded in Simon (1971) attention-economy observation; reply
     argues the objection refines rather than refutes (certification migration is the
     predicted mechanism, not a counterexample). Concession retained: amateurs cannot
     acquire authority by production alone.
   - *Academics can adopt AI*: reply concedes the thesis is explicitly conditional on the
     adoption gap; argues the structural asymmetry (institutional exposure) survives
     capability parity.
   - *Human authorship value*: grounded in Kruger et al. (2004) effort heuristic with the
     Ziano et al. (2023) mixed-replication caveat, plus Porter & Machery; reply concedes
     contexts where human authorship is constitutive (memoir/testimony), narrows the claim
     to categorical vs context-specific exclusion.
   - *Homogenisation*: reply notes homogenisation is a property of the tool, not the
     credentials of the user; the amateur contribution that matters is the outlier.
   - *Attention ≠ authority*: reply concedes fully; argues the standard cuts both ways
     (institutional error also accumulates publicly) and independence lowers the cost of
     building a reliability track record.
   - New closing paragraph of §VII states what survives the objections (the moderate
     thesis: destabilising *who decides*, not replacing *who participates*).
5. **§VIII** — added Wang et al. (2024) on positional bias and FairEval orchestration
   alongside Zheng et al.; sharpened Zheng description to position/verbosity/
   self-enhancement biases.
6. **§I** — added Lamont (2009) grounding for peer judgement as interpretive deliberation;
   tightened the Porter & Machery description to the actual study design (indistinguishable,
   rated more favourably, label effect regardless of true origin).
7. **§III** — added brief historical-precedent paragraph (Darwin, Mendel) to pre-empt the
   assumption that amateur intellectuals are a novel category; kept hedged.
8. **§X** — added a paragraph mapping the three outcomes onto the five objections of §VII.
9. **Language**: British/Oxford spelling throughout (organise, recognise, analyse, labour,
   behaviour, judgement, favour, rigour, homogenise) per CUP/UK venue register; spelling
   made internally consistent. No LLM filler introduced. Author's rhetorical short
   sentences ("On Monday, the engineer returns to chip design.") deliberately preserved.
10. **References**: expanded from 6 to 11 entries, all verified against the live record
    during this run (see AI-use log). Fixes: Zheng et al. full 13-author list (was
    "Zheng, L., et al."); Foucault page range (pp. 109–133) + pin cite p. 131 for regimes
    of truth; Porter & Machery title per journal form; DOIs added (Kruger, Ziano).

### Citation verification status (all verified 2026-12-16 via web search)

| Ref | Status |
|---|---|
| Bourdieu 1983, *Poetics* 12(4–5) 311–356 | ✓ DOI confirmed |
| Doshi & Hauser 2024, *Science Advances* 10(28) eadn5290 | ✓ confirmed |
| Foucault 1980, *Power/Knowledge*, pp. 109–133 | ✓ confirmed; regimes-of-truth passage near end of interview (p. 131 pin cite is the standard one) |
| Kruger et al. 2004, *JESP* 40(1) 91–98 | ✓ confirmed |
| Kuhn 1962, Univ. of Chicago Press | ✓ confirmed |
| Lamont 2009, Harvard UP | ✓ confirmed (new) |
| Porter & Machery 2024, *Sci. Reports* 14, 26133 | ✓ confirmed |
| Simon 1971, in Greenberger (Ed.), Johns Hopkins Press, pp. 37–72 | ✓ chapter confirmed; page range 37–72 is the standard citation — worth a glance if a precise edition is wanted (no TODO needed unless a library copy differs) |
| Wang et al. 2024, ACL Long Papers | ✓ confirmed; anthology URL cited, no page numbers given (safe) |
| Zheng et al. 2023, NeurIPS 36 | ✓ confirmed; full author list from arXiv/OpenReview |
| Ziano et al. 2023, *Collabra: Psychology* 9(1) 87489 | ✓ confirmed incl. full author list via FORRT replication atlas |

### Open questions / judgement calls made by the polisher (author should review)

- **Spelling dialect**: chose British/Oxford for the CUP venue. If the essay will also go
  to a US venue, re-run the language pass before submission.
- **§VII replies**: written to keep the author's concessive stance (never stronger than
  the draft's "may/could" register). If the author wants a more combative posture toward
  any objection, say which.
- **Bold emphasis** reduced to the two thesis sentences (Introduction, Conclusion). The
  draft had two more bolded passages (§I end, §III end) that were unbolded; the sentences
  themselves are unchanged.
- **Mendel/Darwin paragraph** (§III) is new, uncited common-knowledge framing. Delete or
  cite a history-of-science source if the author prefers zero uncited claims.

### TODO(author)

- `TODO(author, confirm):` nothing blocking. Review the five *Reply* paragraphs in §VII —
  these are new argumentative text and the author must own their content before submission.
- `TODO(author, optional):` confirm abstract emphasis matches the intended reading of the
  thesis (the abstract presents the five objections as "partially sustained", mirroring §VII).
- `TODO(author, at-format-time):` RIP prize entry must be anonymised; the public site
  version of this essay (articles/amateur_revolt) is under the hevangel repo — blind
  review protects against name identification only, not phrase-search discovery. Decide
  consciously (discussed in the eligibility review, 2026-12-16).
- `TODO(author, at-format-time):` if the essay wins, publication in *Philosophy* (CUP)
  triggers CUP's AI-disclosure statement policy — prepare the disclosure from the log
  below during phil-format. The disclosure must describe the dialogue genesis (see
  Provenance and Disclosure sketch).
- `TODO(author, specify):` for a precise disclosure, record which ChatGPT model/version
  was used in the original dialogue and roughly when the dialogue took place. Only the
  author knows these details.

## AI-use log

Factual log for ai-disclosure.md / 《生成式人工智能工具使用情况说明》:

- Pre-pipeline — Original development: the essay's arguments were developed in a
  philosophical dialogue between the author and ChatGPT (OpenAI; model/version and dates:
  `TODO(author, specify)`), then edited by the author into essay form for the site
  (`articles/amateur_revolt/index.md`, 2026-10-14).
- 2026-12-16 — Polishing run (AI: ZCode agent, GLM model, phil-polish skill), operating on
  that site draft.
- Structural: no sections added, removed, or reordered; road-map paragraph added to
  Introduction; five explicit *Reply* paragraphs and a closing synthesis paragraph drafted
  by AI in §VII; one historical-context paragraph drafted by AI in §III; one outcome-mapping
  paragraph drafted by AI in §X. All argumentative theses and hedges inherited from the
  human-approved draft.
- Citations: all 11 references verified via web search against publisher/arXiv/atlas records
  (Bourdieu, Doshi & Hauser, Foucault, Kruger, Kuhn, Lamont, Porter & Machery, Simon, Wang,
  Zheng, Ziano); 4 newly added references (Lamont, Simon, Wang, Ziano) located and verified
  by AI; 2 newly added (Kruger, via Ziano replication caveat) verified by AI. No reference
  was invented; none remains unverified.
- Language: British-spelling conversion, sentence-level copy-editing, abstract drafting —
  performed by AI.
- Human role (per pipeline design): the author developed the essay's arguments in dialogue
  with ChatGPT, edited the dialogue into essay form, selected the target venue, and
  reviews/edits the polished manuscript before submission; final authorship and
  responsibility rest with the human author.

## Disclosure sketch (for phil-format — regenerate from the final log at format time)

CUP portfolio policy (*Philosophy*): disclosure-required; AI cannot be listed as author;
authors fully responsible. Draft statement, to be completed with the author's ChatGPT
details and confirmed after the author's review of the manuscript:

> This essay originated in a philosophical dialogue between the author and ChatGPT
> (OpenAI, [model/version, dates — author to specify]), in which the problem of AI,
> amateur intellectuals, and academic gatekeeping was explored question by question. The
> author edited the dialogue into conventional essay form (draft of 2026-10-14). On
> 2026-12-16 the draft was prepared for submission with further AI assistance: citation
> verification against live bibliographic records (11 references, all confirmed), an
> abstract and road map, explicit replies to anticipated objections (drafted by AI, for
> the author's review), and British-spelling copy-editing. All references were verified;
> none was invented. No empirical data was generated. The author reviewed the manuscript
> and takes full responsibility for its final content.
