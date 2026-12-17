"""Assemble 003 - On Belief chapters from belief_pages_v4.jsonl.

Chapter boundaries were verified against the book itself (back-cover
contents, chapter titles found in the OCR text, index entries at pdf85L):

  printed 1-5   Introduction          pdf2 .. pdf4
  printed 6-55  One Against the Digital Heresy      pdf5 .. pdf29
  printed 56-105  Two You Should Give a Shit!       pdf30 .. pdf54
  printed 106-151 Three "Father, Why Did You Forsake Me?"  pdf55 .. pdf77
  printed 152-165 Notes                            pdf78 .. pdf84
  printed 166-   Index                             pdf85 .. pdf87
  covers: pdf0 (front), pdf1 (back, scanned as a spread)

Running headers ("Digital Heresy", "Give a Shit!", "N On Belief", ...) are
glued into the first paragraph of many pages by the OCR line grouping;
they are stripped here by pattern. That gluing is a rapidocr artifact:
records from other engines (the "engine" field) already had their
PAGE_HEADER/PAGE_FOOTER items dropped at OCR time, so strip_header is
skipped for them. Non-rapidocr sources write to a suffixed output folder.
"""
import argparse
import json
import re
from pathlib import Path

TITLE = "On Belief"
BOOK_NAME = "003 - On Belief - Zizek"


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("src", type=Path, help="belief_pages_v4*.jsonl")
    ap.add_argument("md_root", type=Path)
    ap.add_argument("--engine", default="rapidocr",
                    help="engine tag for the output folder suffix")
    return ap.parse_args()


ARGS = parse_args()
SRC = ARGS.src
MD_ROOT = ARGS.md_root
ENGINE_NAME = ARGS.engine

CHAPTERS = [
    ("Front Matter", [(0, "ALL"), (1, "L"), (1, "R")]),
    ("Introduction: From Christ to Lenin . . . and Back",
     [(2, "ALL"), (3, "L"), (3, "R"), (4, "L"), (4, "R")]),
    ("One Against the Digital Heresy",
     [(p, s) for p in range(5, 30) for s in ("L", "R")]),
    ("Two You Should Give a Shit!",
     [(p, s) for p in range(30, 55) for s in ("L", "R")]),
    ('Three "Father, Why Did You Forsake Me?"',
     [(p, s) for p in range(55, 78) for s in ("L", "R")]),
    ("Notes", [(p, s) for p in range(78, 85) for s in ("L", "R")]),
    ("Index", [(p, s) for p in range(85, 88) for s in ("L", "R")]),
]

HEADER_PATTERNS = [
    r"\d{1,3}\s+(?=[a-z\"])",                # page number + glued word
    r"(?:On\s+|uon\s+)?Belief\s+(?=[a-z\"])",
    r"Belief\s+(?=[a-z])",
    r"(?:A?gainst\s+the\s+)?(?:D?igital\s*Heresy|igital\s+Heresy)\s*",
    r"Give\s?a?\s?S\s?hit!?\s*",
    r"You\s?Should\s+",
    r"From\s+Christ\s+to\s+Lenin\s*\.?\s*\.?\s*\.?\s*and\s+Back\s*",
    r'"?F?a?ther,?\s+(?:W)?hy\s+Did\s+You\s+Forsake\s+(?:M)?e\??"?\s*',
    r"God\s+Resides\s+in\s+Details\s*",
    r"(?:ONE|TWO|THREE|FOUR)\s+",
]
STRIP_RE = [re.compile("^" + p, re.I) for p in HEADER_PATTERNS]


def strip_header(paras):
    out = []
    for i, p in enumerate(paras):
        if i == 0:
            changed = True
            while changed:
                changed = False
                for rx in STRIP_RE:
                    m = rx.match(p)
                    if m:
                        rest = p[m.end():].strip()
                        if len(rest) > 20:
                            p = rest
                            changed = True
                        elif len(rest) == 0:
                            # whole first para was a running header: drop it,
                            # keep the remaining paragraphs of the page
                            out.extend(paras[1:])
                            return out
        out.append(p)
    return out


def sanitize_filename(title):
    t = title.strip()
    for ch in '\\/:*?"<>|“”‘’':
        t = t.replace(ch, "_")
    t = re.sub(r"\s+", " ", t).strip()
    if len(t) > 60:
        cut = t[:60]
        if " " in cut[30:]:
            cut = cut.rsplit(" ", 1)[0]
        t = cut
    return t.strip("_- .,") or "untitled"


def main():
    recs = {}
    for line in open(SRC, encoding="utf-8"):
        r = json.loads(line)
        recs[(r["pdf_page"], r["side"])] = r
    outdir = MD_ROOT / (BOOK_NAME if ENGINE_NAME == "rapidocr"
                        else f"{BOOK_NAME}.{ENGINE_NAME}")
    outdir.mkdir(parents=True, exist_ok=True)
    meta = {"book": BOOK_NAME, "chapters": []}
    n = 0
    for ch_title, keys in CHAPTERS:
        paras = []
        for k in keys:
            r = recs.get(k)
            if r is None:
                print(f"    !! missing record {k}")
                continue
            if r.get("engine", "rapidocr") == "rapidocr":
                paras.extend(strip_header(r["paras"]))
            else:
                paras.extend(r["paras"])
        merged = []
        for p in paras:
            if merged and merged[-1][-1:] not in '.!?:"”’)' and p[:1].islower():
                merged[-1] = merged[-1] + " " + p
            elif merged and merged[-1].endswith("-"):
                merged[-1] = merged[-1][:-1] + p
            else:
                merged.append(p)
        words = sum(len(x.split()) for x in merged)
        if words < 3:
            print(f"    .. skipped empty chapter {ch_title!r}")
            continue
        n += 1
        fname = sanitize_filename(ch_title) + ".md"
        md = (f"# {TITLE}\n\n"
              f"*Source: {BOOK_NAME} — chapter {n}*\n\n" + "\n\n".join(merged) + "\n")
        (outdir / fname).write_text(md, encoding="utf-8")
        meta["chapters"].append({"n": n, "title": ch_title, "file": fname,
                                 "words": words})
        print(f"  {ch_title}: {words:,} words")
    (outdir / "_meta.json").write_text(
        json.dumps(meta, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{BOOK_NAME}: {len(meta['chapters'])} chapters, "
          f"{sum(c['words'] for c in meta['chapters']):,} words")


if __name__ == "__main__":
    main()
