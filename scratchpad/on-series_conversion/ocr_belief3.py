"""OCR v3 for 003 - On Belief: the scan mixes single rotated book pages
(front matter) with two-up 'bowtie' spreads (two book pages per PDF page,
left page readable at +90, right page at -90).

Per PDF page:
  1. render, split into L/R halves;
  2. OCR each half at both rotations (low dpi), pick orientation by
     header-position metric (the running header with the printed page number
     must be the first line; RapidOCR's 180-degree correction makes raw
     score useless);
  3. opposite rotations  -> spread: L and R are two book pages (L first);
     same rotation        -> single page: stitch halves (R first for +90,
     L first for -90);
  4. paragraph rebuild via line PITCH (OCR boxes overlap, gaps are negative).

Output: belief_pages_v3.jsonl, one record per book page, with the dropped
header text (printed page number) for the assembly pass.
"""
import json
import re
import statistics
import sys
from pathlib import Path

import fitz
import numpy as np
from PIL import Image
from rapidocr_onnxruntime import RapidOCR

PDF = Path(sys.argv[1])
OUTDIR = Path(sys.argv[2])
OUTDIR.mkdir(parents=True, exist_ok=True)
JSONL = OUTDIR / "belief_pages_v3.jsonl"
MIN_CONF = 0.35

ocr = RapidOCR()


def render(page, dpi):
    pix = page.get_pixmap(dpi=dpi)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def ocr_pil(img, rot):
    arr = np.array(img.rotate(rot, expand=True).convert("RGB"))[:, :, ::-1]
    res, _ = ocr(arr)
    return res or []


def to_records(res):
    recs = []
    for box, text, conf in res:
        if float(conf) < MIN_CONF:
            continue
        xs = [p[0] for p in box]
        ys = [p[1] for p in box]
        recs.append({"text": text, "conf": float(conf), "x": min(xs),
                     "y": min(ys), "x2": max(xs), "y2": max(ys)})
    return recs


HEADER_NUM = re.compile(r"^\s*(\d{1,3})\b")
HEADER_TITLE = re.compile(r"^\s*(on belief|.*\s\d{1,3})$", re.I)


def header_score(lines, height):
    """+1 if a header-ish line is first, -1 if last."""
    if not lines:
        return 0, None
    first = lines[0]["text"].strip()
    last = lines[-1]["text"].strip()
    first_h = (HEADER_NUM.match(first) or
               (HEADER_TITLE.match(first) and len(first) < 50))
    last_h = (HEADER_NUM.match(last) or
              (HEADER_TITLE.match(last) and len(last) < 50))
    score = (1 if first_h else 0) - (1 if last_h else 0)
    num = None
    m = HEADER_NUM.match(first)
    if m and first_h:
        num = int(m.group(1))
    return score, num


def pick_rotation(doc, pno, crop_side):
    page = doc[pno]
    pix = page.get_pixmap(dpi=120)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    w, h = img.size
    half = img.crop((0, 0, w // 2, h)) if crop_side == "L" else \
        img.crop((w // 2, 0, w, h))
    best = None
    for rot in (90, -90):
        res = ocr_pil(half, rot)
        recs = to_records(res)
        lines = group_lines(recs)
        if lines:
            med_h = statistics.median([l["h"] for l in lines])
            lines = [l for l in lines if l["maxh"] < med_h * 3]
        sc, _ = header_score(lines, half.rotate(rot, expand=True).size[1])
        chars = sum(len(r["text"]) for r in recs)
        key = (sc, chars)
        if best is None or key > best[0]:
            best = (key, rot)
    return best[1]


def group_lines(recs):
    if not recs:
        return []
    med_h = statistics.median(r["y2"] - r["y"] for r in recs)
    # drop junk boxes (merged blobs / scan bar)
    recs = [r for r in recs if r["y2"] - r["y"] < med_h * 4]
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
    """Lines -> (paragraphs, dropped_header, printed_page)."""
    if not lines:
        return [], None, None
    # running header: very top, small, short
    first = lines[0]
    dropped, page_num = None, None
    if ((first["top"] + first["bottom"]) / 2 < height * 0.10
            and first["maxh"] < statistics.median(l["h"] for l in lines) * 1.6):
        t = first["text"].strip()
        m = HEADER_NUM.match(t)
        if m or t.lower().startswith("on belief") or (
                len(t) < 60 and not t.endswith((".", "?", "!", ":", '"'))):
            dropped = t
            if m:
                page_num = int(m.group(1))
            lines = lines[1:]
    if not lines:
        return [], dropped, page_num
    # paragraph breaks via line pitch
    pitches = [b["top"] - a["top"] for a, b in zip(lines, lines[1:])
               if b["top"] > a["top"]]
    med_pitch = statistics.median(pitches) if pitches else 0
    paras, cur = [], ""
    prev = None
    for l in lines:
        if prev is not None and cur:
            pitch = l["top"] - prev["top"]
            if pitch > med_pitch * 1.45:
                paras.append(cur.strip())
                cur = ""
        t = l["text"]
        if cur.endswith("-"):
            cur = cur[:-1] + t
        else:
            cur = (cur + " " + t).strip() if cur else t
        prev = l
    if cur.strip():
        paras.append(cur.strip())
    return paras, dropped, page_num


def process_half(doc, pno, side, img_half):
    rot = pick_rotation(doc, pno, side)
    res = ocr_pil(img_half, rot)
    conf = statistics.mean(float(r[2]) for r in res) if res else 0.0
    height = img_half.rotate(rot, expand=True).size[1]
    lines = group_lines(to_records(res))
    sc, num = header_score(lines, height)
    paras, dropped, page_num = rebuild(lines, height)
    if page_num is None and num:
        page_num = num
    return {"pdf_page": pno, "side": side, "rot": rot, "conf": round(conf, 3),
            "dropped_header": dropped, "printed_page": page_num,
            "paras": paras}


def main():
    doc = fitz.open(PDF)
    n_pages = doc.page_count
    count = 0
    with open(JSONL, "w", encoding="utf-8") as fh:
        for pno in range(n_pages):
            img = render(doc[pno], 200)
            w, h = img.size
            L = img.crop((0, 0, w // 2, h))
            R = img.crop((w // 2, 0, w, h))
            recL = process_half(doc, pno, "L", L)
            recR = process_half(doc, pno, "R", R)
            same_rot = recL["rot"] == recR["rot"]
            if same_rot:
                # single book page: stitch halves (top half first)
                if recL["rot"] == 90:
                    order = [recR, recL]      # +90: R half is the page top
                else:
                    order = [recL, recR]      # -90: L half is the page top
                paras = []
                for r in order:
                    paras.extend(r["paras"])
                rec = {"pdf_page": pno, "kind": "single",
                       "rot": recL["rot"], "printed_page": None,
                       "dropped_header": "; ".join(
                           d for d in (recL["dropped_header"],
                                       recR["dropped_header"]) if d),
                       "paras": paras}
            else:
                # spread: L then R
                for side, r in (("L", recL), ("R", recR)):
                    r["kind"] = "spread"
                    count += 1
                    fh.write(json.dumps(r, ensure_ascii=False) + "\n")
                print(f"page {pno + 1}/{n_pages} SPREAD L{recL['rot']}R{recR['rot']} "
                      f"pp={recL['printed_page']},{recR['printed_page']}", flush=True)
                continue
            count += 1
            fh.write(json.dumps(rec, ensure_ascii=False) + "\n")
            print(f"page {pno + 1}/{n_pages} single rot={rec['rot']} "
                  f"paras={len(paras)} hdr={rec['dropped_header']!r}", flush=True)
    print(f"DONE: {count} book-page records -> {JSONL}")


if __name__ == "__main__":
    main()
