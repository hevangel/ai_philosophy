"""Convert the on-series text PDFs (01, 002, 004..028 minus 003) into
corpus-standard markdown: one folder per book under markdown/, one
`chNN - title.md` per chapter, plus `_meta.json`.

Chapter boundaries come from the embedded PDF TOC (level 1), with these
special cases:
- 005 Derrida: generic "chapter one.." titles renamed from the printed contents.
- 022 Ridley: the PDF contains the book triplicated; only the first copy is
  converted, and TOC entries with broken page targets are resolved by text
  search.
- 023 Kearney: TOC mixes part and section levels; consecutive duplicate
  titles are collapsed.
- 027 Ricoeur: no embedded TOC; chapters located via printed page labels.
"""
import json
import re
import statistics
import sys
import unicodedata
from pathlib import Path

import fitz

PDF_DIR = Path(sys.argv[1])
MD_ROOT = Path(sys.argv[2])
ONLY = sys.argv[3:]  # optional: restrict to these book numbers

BOOKS = {
    "001": ("On Anxiety", "On Anxiety - Salecl"),
    "002": ("On Being Authentic", "On Being Authentic - Guignon"),
    "004": ("On Cloning", "On Cloning - Harris"),
    "005": ("On Cosmopolitanism and Forgiveness", "On Cosmopolitanism and Forgiveness - Derrida"),
    "006": ("On Courage", "On Courage - Scarre"),
    "007": ("On Criticism", "On Criticism - Carroll"),
    "008": ("On Delusion", "On Delusion - Radden"),
    "009": ("On Education", "On Education - Brighouse"),
    "011": ("On Film", "On Film - Mulhall 2nd edition"),
    "012": ("On Habit", "On Habit - Carlisle"),
    "013": ("On Humanism", "On Humanism - Norman"),
    "014": ("On Humour", "On Humour - Critchley"),
    "015": ("On Immigration and Refugees", "On Immigration and Refugees - Dummett"),
    "016": ("On Literature", "On Literature - Hillis Miller"),
    "017": ("On Loyalty", "On Loyalty - Jollimore"),
    "018": ("On Manners", "On Manners - Stohr"),
    "019": ("On Music", "On Music - Gracyk"),
    "020": ("On Personality", "On Personality - Goldie"),
    "021": ("On Religion", "On Religion - Caputo"),
    "022": ("On Science", "On Science - Ridley"),
    "023": ("On Stories", "On Stories - Kearney"),
    "024": ("On the Human Condition", "On the Human Condition - Janicaud"),
    "025": ("On the Internet", "On the Internet - Dreyfus"),
    "026": ("On the Public", "On the Public - Hannay"),
    "027": ("On Translation", "On Translation - Ricoeur"),
    "028": ("On Waiting", "On Waiting - Schweizer"),
}

DERRIDA_TITLES = {
    "chapter one": "1. The Place Name(s) — Strasbourg",
    "chapter two": "2. Discussion Between Derrida, Lacoue-Labarthe, and Nancy",
    "chapter three": "3. Opening",
    "chapter four": "4. Responsibility — Of the Sense to Come",
    "front": "Front Matter",
}

RICOEUR_CHAPTERS = [
    ("Introduction: Ricoeur's philosophy of translation", "vii"),
    ("One Translation as challenge and source of happiness", "3"),
    ("Two The paradigm of translation", "11"),
    ("Three A 'passage': translating the untranslatable", "30"),
    ("Notes", "40"),
    ("Index", "43"),
]

# 022 Ridley: verified against the book itself; the embedded TOC bookmark
# sets are triplicated/broken and miss chapters Four and Ten.
SCIENCE_CHAPTERS = [
    ("Book Cover", 0), ("Title", 3), ("Copyright", 4), ("Contents", 7),
    ("Preface", 9),
    ("One Introduction", 11),
    ("Two The Limits of Science", 26),
    ("Three Metascience", 50),
    ("Four Science and Magic", 75),
    ("Five The Magical Theory of Everything", 91),
    ("Six The Music of the Spheres", 106),
    ("Seven Science and Mathematics", 119),
    ("Eight Numbers", 140),
    ("Nine Quantum Magic", 151),
    ("Ten Science and the Mind", 174),
    ("Eleven Science and Society", 191),
    ("Twelve Science and Art", 206),
    ("Thirteen Science and Sensibility", 214),
    ("Notes", 227),
    ("Index", 231),
]

# ---------------------------------------------------------------- fixups

LIG = {"\ufb00": "ff", "\ufb01": "fi", "\ufb02": "fl", "\ufb03": "ffi",
       "\ufb04": "ffl", "\ufb05": "st", "\ufb06": "st"}
PUA = {chr(0xF760 + i): chr(96 + i) for i in range(1, 27)}
ACUTE = {"a": "á", "e": "é", "i": "í", "o": "ó", "u": "ú", "y": "ý",
         "A": "Á", "E": "É", "I": "Í", "O": "Ó", "U": "Ú", "Y": "Ý"}
DIAER = {"a": "ä", "e": "ë", "i": "ï", "o": "ö", "u": "ü", "y": "ÿ",
         "A": "Ä", "E": "Ë", "I": "Ï", "O": "Ö", "U": "Ü"}
MACRON = {"a": "ā", "e": "ē", "i": "ī", "o": "ō", "u": "ū",
          "A": "Ā", "E": "Ē", "I": "Ī", "O": "Ō", "U": "Ū"}
BOOK_FIXUPS = {}


def fix_text(s, book_fixups=()):
    s = "".join(LIG.get(c, PUA.get(c, c)) for c in s)
    s = re.sub(r"([A-Za-z\u0131])´", lambda m: ACUTE.get(m.group(1), m.group(1) + "´"), s)
    s = re.sub(r"([A-Za-z\u0131])¨", lambda m: DIAER.get(m.group(1), m.group(1) + "¨"), s)
    s = re.sub(r"([A-Za-z])¯", lambda m: MACRON.get(m.group(1), m.group(1) + "¯"), s)
    s = re.sub(r"([cC])¸", lambda m: "ç" if m.group(1) == "c" else "Ç", s)
    s = s.replace("‘‘", "“").replace("’’", "”")
    s = s.replace("\xad", "").replace("\x98", "")
    for old, new in book_fixups:
        s = s.replace(old, new)
    return s


# ------------------------------------------------------------- sanitize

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
    t = t.strip("_- .,")
    return t or "untitled"


# -------------------------------------------------------- text layout

def page_lines(page, force_columns=False):
    d = page.get_text("dict")
    lines = []
    for block in d["blocks"]:
        if block.get("type") != 0:
            continue
        for ln in block.get("lines", []):
            txt = "".join(sp["text"] for sp in ln["spans"]).strip()
            if txt:
                lines.append((ln["bbox"], txt))
    width = page.rect.width
    # two-column detection (indexes): balanced halves + short lines
    if force_columns and len(lines) >= 10:
        left = [t for t in lines if t[0][0] < width / 2]
        right = [t for t in lines if t[0][0] >= width / 2]
        medw = statistics.median(t[0][2] - t[0][0] for t in lines)
        if (len(right) >= 0.25 * len(lines) and len(left) >= 0.25 * len(lines)
                and medw < width * 0.52):
            sort1 = sorted(left, key=lambda t: (round(t[0][1], 1), t[0][0]))
            sort2 = sorted(right, key=lambda t: (round(t[0][1], 1), t[0][0]))
            return sort1 + sort2
    lines.sort(key=lambda t: (round(t[0][1], 1), t[0][0]))
    return lines


def norm_key(t):
    t = re.sub(r"\d+", "#", t.strip().lower())
    return re.sub(r"[^a-z#&: ]", "", t)


def extract_book(doc, plo, phi, fixups=(), force_columns=False):
    """Extract paragraphs for page range [plo, phi), stripping headers/footers."""
    pages = []
    for pno in range(plo, min(phi, doc.page_count)):
        pages.append(page_lines(doc[pno], force_columns))
    n = len(pages)
    # find repeated header/footer lines (top/bottom 10% of page)
    from collections import Counter
    edge = Counter()
    for lines in pages:
        if not lines:
            continue
        height = max(l[0][3] for l in lines)
        for bbox, txt in lines:
            if bbox[1] < height * 0.10 or bbox[3] > height * 0.92:
                k = norm_key(txt)
                if len(k) > 3:
                    edge[k] += 1
    repeated = {k for k, c in edge.items() if c >= max(4, n * 0.22)}

    out_pages = []
    for lines in pages:
        paras = []
        cur = ""
        prev_bottom = prev_h = None
        height = max((l[0][3] for l in lines), default=1)
        for bbox, txt in lines:
            top, bottom = bbox[1], bbox[3]
            k = norm_key(txt)
            is_num = bool(re.fullmatch(r"\d{1,4}", txt.strip()))
            is_edge = top < height * 0.10 or bottom > height * 0.92
            if is_num or (is_edge and (k in repeated or len(k) <= 3)):
                continue
            txt = fix_text(txt, fixups)
            h = bottom - top
            gap = top - prev_bottom if prev_bottom is not None else 0
            new_para = prev_bottom is not None and gap > max(prev_h, h) * 1.15
            if new_para and cur:
                paras.append(cur)
                cur = ""
            if cur.endswith("-") and txt[:1].islower():
                cur = cur[:-1] + txt
            else:
                cur = (cur + " " + txt).strip() if cur else txt
            prev_bottom, prev_h = bottom, h
        if cur:
            paras.append(cur)
        out_pages.append(paras)

    # merge across pages: paragraph carried over if last para has no
    # sentence-ending punctuation? keep pages separate except join continuation
    paras = []
    for i, pp in enumerate(out_pages):
        if pp and paras and paras[-1].endswith("-"):
            paras[-1] = paras[-1][:-1] + pp[0]
            paras.extend(pp[1:])
        else:
            paras.extend(pp)
    return paras


# ------------------------------------------------------- chapter plans

def plan_from_toc(doc, num):
    toc = doc.get_toc()
    l1 = [t for t in toc if t[0] == 1]
    l2 = [t for t in toc if t[0] == 2]

    if num == "022":  # Ridley: broken triplicated bookmarks; verified plan
        chapters = [[t, p, SCIENCE_CHAPTERS[i + 1][1] if i + 1 < len(SCIENCE_CHAPTERS)
                     else doc.page_count]
                    for i, (t, p) in enumerate(SCIENCE_CHAPTERS)]
        return chapters

    # part promotion: replace "Part N" level-1 entries by their level-2 children
    entries = []
    part_pages = {p for _, t, p in l1 if re.match(r"^part\b", t.strip(), re.I)}
    for i, (_, title, pg) in enumerate(l1):
        nxt = l1[i + 1][2] if i + 1 < len(l1) else None
        if re.match(r"^part\b", title.strip(), re.I):
            kids = [(t, p) for _, t, p in l2
                    if p is not None and pg is not None
                    and pg <= p and (nxt is None or p < nxt)
                    and not re.match(r"^part\b", t.strip(), re.I)]
            if kids:
                if kids[0][1] > pg:
                    entries.append((title.strip(), pg))
                entries.extend((re.sub(r"\s+", " ", t.strip()), p) for t, p in kids)
                continue
        entries.append((re.sub(r"\s+", " ", title.strip()), pg))

    # collapse consecutive duplicate titles (Kearney part/chapter pairs)
    dedup = []
    for t, p in entries:
        if dedup and dedup[-1][0].lower() == t.lower():
            continue
        dedup.append((t, p))
    entries = dedup

    # chapters = consecutive page ranges
    chapters = []
    for i, (title, pg) in enumerate(entries):
        end = entries[i + 1][1] if i + 1 < len(entries) else doc.page_count
        chapters.append([title, pg, max(end, pg + 1)])

    if num == "005":  # Derrida: rename generic titles
        for ch in chapters:
            key = ch[0].lower()
            if key in DERRIDA_TITLES:
                ch[0] = DERRIDA_TITLES[key]
    return chapters


def plan_translation(doc):
    # map printed page label -> pdf index via "Page <label>" header lines
    labels = {}
    for pno in range(doc.page_count):
        for _, txt in page_lines(doc[pno])[:3]:
            m = re.fullmatch(r"Page\s+([ivxl]+|\d+)", txt.strip())
            if m:
                labels.setdefault(m.group(1), pno)
                break
    starts = []
    for title, lab in RICOEUR_CHAPTERS:
        p = labels.get(lab)
        if p is None:
            print(f"    !! label {lab!r} not found for {title!r}")
            continue
        starts.append((title, p))
    chapters = []
    for i, (title, pg) in enumerate(starts):
        end = starts[i + 1][1] if i + 1 < len(starts) else doc.page_count
        chapters.append([title, pg, max(end, pg + 1)])
    return chapters


# ------------------------------------------------------------- writer

def write_book(num, title, book_name, chapters, doc, book_fixups):  # noqa: ARG001
    outdir = MD_ROOT / book_name
    outdir.mkdir(parents=True, exist_ok=True)
    meta = {"book": book_name, "chapters": []}
    n = 0
    for ch_title, plo, phi in chapters:
        is_index = "index" in ch_title.lower()
        paras = extract_book(doc, plo, phi, book_fixups, is_index)
        words = sum(len(p.split()) for p in paras)
        if words < 3:
            print(f"    .. skipped empty chapter {ch_title!r} ({words} words)")
            continue
        n += 1
        fname = sanitize_filename(ch_title) + ".md"
        body = "\n\n".join(paras)
        md = (f"# {title}\n\n"
              f"*Source: {book_name} — chapter {n}*\n\n{body}\n")
        (outdir / fname).write_text(md, encoding="utf-8")
        meta["chapters"].append({"n": n, "title": ch_title, "file": fname,
                                 "words": words})
    (outdir / "_meta.json").write_text(
        json.dumps(meta, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    total = sum(c["words"] for c in meta["chapters"])
    print(f"  {book_name}: {len(meta['chapters'])} chapters, {total:,} words")


def main():
    MD_ROOT.mkdir(parents=True, exist_ok=True)
    for num in sorted(BOOKS):
        if ONLY and num not in ONLY:
            continue
        title, author = BOOKS[num]
        book_name = f"{num} - {author}"
        pdfs = list(PDF_DIR.glob(f"{num} - *.pdf"))
        if not pdfs:
            print(f"{num}: PDF not found")
            continue
        pdf = pdfs[0]
        print(f"{num} {book_name}")
        doc = fitz.open(pdf)
        try:
            if num == "027":
                chapters = plan_translation(doc)
            else:
                chapters = plan_from_toc(doc, num)
            if not chapters:
                print("    !! no chapters found")
                continue
            first = next((c for c in chapters
                          if sum(len(p.split()) for p in extract_book(doc, c[1], c[2])) >= 3),
                         None)
            if first:
                sample = " ".join(extract_book(doc, first[1], first[1] + 1, BOOK_FIXUPS.get(num, [])))[:90]
                print(f"    first content page {first[1] + 1}: {sample!r}")
            write_book(num, title, book_name, chapters, doc,
                       BOOK_FIXUPS.get(num, []))
        finally:
            doc.close()


if __name__ == "__main__":
    main()
