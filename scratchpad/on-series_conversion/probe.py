"""Probe source books: PDF text extraction + TOC, EPUB structure."""
import sys
import zipfile
from pathlib import Path

import fitz  # pymupdf

SRC = Path(sys.argv[1])


def probe_pdf(p):
    try:
        doc = fitz.open(p)
    except Exception as e:
        return f"{p.name}: OPEN FAIL {e}"
    n = doc.page_count
    toc = doc.get_toc()
    # sample text from a few pages
    samples = []
    for i in (min(n // 2, n - 1), 1 if n > 1 else 0):
        if 0 <= i < n:
            t = doc[i].get_text().strip()
            samples.append(f"p{i}:{len(t)}chars")
    first = doc[0].get_text().strip()[:120].replace("\n", " | ") if n else ""
    depth = max((t[0] for t in toc), default=0)
    return (f"{p.name}: pages={n} toc_entries={len(toc)} toc_depth={depth} "
            f"samples={samples} first='{first[:100]}'")


def probe_epub(p):
    try:
        z = zipfile.ZipFile(p)
    except Exception as e:
        return f"{p.name}: ZIP FAIL {e}"
    names = z.namelist()
    html = [n for n in names if n.lower().endswith((".xhtml", ".html", ".htm"))]
    opf = [n for n in names if n.lower().endswith(".opf")]
    sample = ""
    if html:
        raw = z.read(html[0]).decode("utf-8", "replace")
        sample = raw[:150].replace("\n", " ")
    return (f"{p.name}: files={len(names)} html={len(html)} opf={opf} "
            f"first_html='{sample[:120]}'")


for f in sorted(SRC.iterdir()):
    if f.suffix.lower() == ".pdf":
        print(probe_pdf(f))
    elif f.suffix.lower() == ".epub":
        print(probe_epub(f))
