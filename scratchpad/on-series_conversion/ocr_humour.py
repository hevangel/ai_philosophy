"""Re-OCR 014 - On Humour (scan with corrupt text layer). Chapter ranges from
the embedded TOC (same plan as convert_pdfs); page images OCR'd fresh.
Writes markdown/<book>/chNN - title.md + _meta.json directly.

Engines (--engine, default rapidocr): see ocr_engines.py. rapidocr keeps the
original line-box -> group -> rebuild path; the docling-v2-* VLMs return
whole paragraphs directly (with PAGE_HEADER/PAGE_FOOTER labels, which the
header stripping uses). Non-rapidocr engines write to a suffixed output
folder so engine runs never clobber each other.
"""
import argparse
import json
import re
import statistics
from pathlib import Path

import fitz
from PIL import Image

from ocr_engines import get_engine, paras_from_para_records

TITLE = "On Humour"
BOOK_NAME = "014 - On Humour - Critchley"


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pdf", type=Path)
    ap.add_argument("md_root", type=Path)
    ap.add_argument("--engine", default="rapidocr",
                    help="rapidocr | docling-v2-2b | docling-v2-500m")
    ap.add_argument("--min-conf", type=float, default=0.35,
                    help="rapidocr line-confidence floor")
    return ap.parse_args()


ARGS = parse_args()
PDF = ARGS.pdf
MD_ROOT = ARGS.md_root
MIN_CONF = ARGS.min_conf
ENGINE_NAME = ARGS.engine

engine = get_engine(ENGINE_NAME, MIN_CONF)


def render(page, dpi):
    pix = page.get_pixmap(dpi=dpi)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def group_lines(recs):
    if not recs:
        return []
    med_h = statistics.median(r["y2"] - r["y"] for r in recs)
    recs.sort(key=lambda r: r["y"])
    lines, cur = [], [recs[0]]
    for r in recs[1:]:
        prev_c = (cur[-1]["y"] + cur[-1]["y2"]) / 2
        c = (r["y"] + r["y2"]) / 2
        if abs(c - prev_c) < med_h * 0.6:
            cur.append(r)
        else:
            lines.append(cur)
            cur = [r]
    lines.append(cur)
    out = []
    for ln in lines:
        ln.sort(key=lambda r: r["x"])
        out.append({"text": " ".join(r["text"] for r in ln),
                    "top": min(r["y"] for r in ln),
                    "bottom": max(r["y2"] for r in ln),
                    "h": statistics.median(r["y2"] - r["y"] for r in ln),
                    "maxh": max(r["y2"] - r["y"] for r in ln)})
    return out


def rebuild(lines, height):
    if not lines:
        return [], None
    med_h = statistics.median(l["h"] for l in lines)
    first = lines[0]
    dropped = None
    if ((first["top"] + first["bottom"]) / 2 < height * 0.10
            and first["maxh"] < med_h * 1.6):
        t = first["text"].strip()
        if re.match(r"^\d{1,3}\b", t) or re.match(r"^\w.*\s\d{1,3}$", t) or \
                t.lower().startswith("on humour") or \
                (len(t) < 60 and not t.endswith((".", "?", "!", ":", '"'))):
            dropped = t
            lines = lines[1:]
    paras, cur, prev_bottom = [], "", None
    for l in lines:
        if prev_bottom is not None and l["top"] - prev_bottom > med_h * 0.9 and cur:
            paras.append(cur.strip())
            cur = ""
        t = l["text"]
        if cur.endswith("-"):
            cur = cur[:-1] + t
        else:
            cur = (cur + " " + t).strip() if cur else t
        prev_bottom = l["bottom"]
    if cur.strip():
        paras.append(cur.strip())
    return paras, dropped


def header_pred(t):
    t = t.strip()
    return bool(re.match(r"^\d{1,3}\b", t) or re.match(r"^\w.*\s\d{1,3}$", t)
                or t.lower().startswith("on humour")
                or (len(t) < 60 and not t.endswith((".", "?", "!", ":", '"'))))


def ocr_page(doc, pno):
    img = render(doc[pno], 200)
    # all Humour pages are upright; sideways probing only produced scrambled
    # fragments (RapidOCR reads rotated text, inflating the score)
    best_rot = 0
    recs = engine.ocr(img)
    if engine.unit == "para":
        # model returns whole paragraphs with element labels; PAGE_HEADER /
        # PAGE_FOOTER items are dropped by paras_from_para_records
        paras, dropped, _pnum = paras_from_para_records(
            recs, img.size[1], header_pred)
        return paras, None, best_rot, dropped
    conf = statistics.mean(r["conf"] for r in recs
                           if r["conf"] is not None) if recs else 0.0
    height = img.size[1]
    paras, dropped = rebuild(group_lines(recs), height)
    return paras, conf, best_rot, dropped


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
    doc = fitz.open(PDF)
    l1 = [t for t in doc.get_toc() if t[0] == 1]
    entries = []
    for i, (_, title, pg) in enumerate(l1):
        title = re.sub(r"\s+", " ", title.strip())
        end = l1[i + 1][2] - 1 if i + 1 < len(l1) else doc.page_count
        entries.append((title, pg - 1, end))
    outdir = MD_ROOT / (BOOK_NAME if ENGINE_NAME == "rapidocr"
                        else f"{BOOK_NAME}.{ENGINE_NAME}")
    outdir.mkdir(parents=True, exist_ok=True)
    meta = {"book": BOOK_NAME, "chapters": []}
    n = 0
    for ch_title, plo, phi in entries:
        paras = []
        for pno in range(plo, min(phi, doc.page_count)):
            p, conf, rot, dropped = ocr_page(doc, pno)
            cs = "-" if conf is None else f"{conf:.2f}"
            print(f"  p{pno + 1}/{doc.page_count} [{ch_title[:28]}] rot={rot} "
                  f"conf={cs} drop={dropped!r}", flush=True)
            paras.extend(p)
        merged = []
        for q in paras:
            if merged and merged[-1][-1:] not in '.!?:"”’)' and q[:1].islower():
                merged[-1] = merged[-1] + " " + q
            elif merged and merged[-1].endswith("-"):
                merged[-1] = merged[-1][:-1] + q
            else:
                merged.append(q)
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
    (outdir / "_meta.json").write_text(
        json.dumps(meta, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{BOOK_NAME}: {len(meta['chapters'])} chapters, "
          f"{sum(c['words'] for c in meta['chapters']):,} words")


if __name__ == "__main__":
    main()
