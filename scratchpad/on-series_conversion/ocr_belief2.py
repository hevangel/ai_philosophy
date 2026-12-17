"""OCR v2 for 003 - On Belief: one book page per PDF page, rotated +-90
(alternating). Renders each full page, picks the readable rotation, OCRs the
whole page, sorts boxes into reading order, rebuilds paragraphs, strips
running headers, writes belief_pages_v2.jsonl (one record per PDF page).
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
JSONL = OUTDIR / "belief_pages_v2.jsonl"
MIN_CONF = 0.35

ocr = RapidOCR()


def render(page, dpi):
    pix = page.get_pixmap(dpi=dpi)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    return img


def ocr_pil(img, rot):
    arr = np.array(img.rotate(rot, expand=True).convert("RGB"))[:, :, ::-1]
    res, _ = ocr(arr)
    return res or []


def score(res):
    if not res:
        return (0.0, 0)
    conf = statistics.mean(float(r[2]) for r in res)
    chars = sum(len(r[1]) for r in res)
    return (chars * conf, chars)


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
                t.lower().startswith("on belief") or \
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


def main():
    doc = fitz.open(PDF)
    n_pages = doc.page_count
    with open(JSONL, "w", encoding="utf-8") as fh:
        for pno in range(n_pages):
            img = render(doc[pno], 200)
            small = render(doc[pno], 80)
            # direction probe at low dpi
            best_rot, best_score = None, (-1, 0)
            for rot in (90, -90):
                sc = score(ocr_pil(small, rot))
                if sc > best_score:
                    best_rot, best_score = rot, sc
            res = ocr_pil(img, best_rot)
            conf = statistics.mean(float(r[2]) for r in res) if res else 0.0
            height = img.rotate(best_rot, expand=True).size[1]
            paras, dropped = rebuild(group_lines(to_records(res)), height)
            fh.write(json.dumps({
                "page": pno, "rot": best_rot, "conf": round(conf, 3),
                "dropped_header": dropped, "paras": paras},
                ensure_ascii=False) + "\n")
            fh.flush()
            first = paras[0][:50] if paras else "(empty)"
            print(f"page {pno + 1}/{n_pages} rot={best_rot} conf={conf:.2f} "
                  f"paras={len(paras)} {first!r}", flush=True)
    print("DONE")


if __name__ == "__main__":
    main()
