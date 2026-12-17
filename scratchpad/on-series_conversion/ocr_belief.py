"""OCR pipeline for 003 - On Belief (scanned two-up PDF).

Renders each PDF page at 200 dpi, splits the spread into left/right halves,
auto-detects per-half rotation (+90/-90), OCRs with RapidOCR, sorts boxes into
reading order, reconstructs paragraphs, strips running headers, and writes
belief_pages.jsonl (one record per book half) for a later assembly pass.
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
JSONL = OUTDIR / "belief_pages.jsonl"
DPI = 200
MIN_CONF = 0.35

ocr = RapidOCR()


def render_half(page, side):
    pix = page.get_pixmap(dpi=DPI)
    img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
    w, h = img.size
    half = img.crop((0, 0, w // 2, h)) if side == "L" else img.crop((w // 2, 0, w, h))
    return half


def ocr_pil(img, rot):
    arr = np.array(img.rotate(rot, expand=True).convert("RGB"))[:, :, ::-1]
    res, _ = ocr(arr)
    return res or []


def quality(res):
    txt = "".join(r[1] for r in res)
    if not res:
        return 0.0, 0
    conf = statistics.mean(float(r[2]) for r in res)
    return conf, len(txt)


def to_records(res, height):
    recs = []
    for box, text, conf in res:
        xs = [p[0] for p in box]
        ys = [p[1] for p in box]
        if float(conf) < MIN_CONF:
            continue
        recs.append({"text": text, "conf": float(conf), "x": min(xs),
                     "y": min(ys), "x2": max(xs), "y2": max(ys)})
    recs.sort(key=lambda r: (r["y"], r["x"]))
    return recs


def group_lines(recs):
    """Group boxes into visual lines by y-center proximity."""
    if not recs:
        return []
    med_h = statistics.median(r["y2"] - r["y"] for r in recs)
    lines = []
    cur = [recs[0]]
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
        out.append({
            "text": " ".join(r["text"] for r in ln),
            "top": min(r["y"] for r in ln),
            "bottom": max(r["y2"] for r in ln),
            "h": statistics.median(r["y2"] - r["y"] for r in ln),
        })
    return out


def rebuild(lines, height):
    """lines -> paragraphs; drop running header at top."""
    if not lines:
        return []
    med_h = statistics.median(l["h"] for l in lines)
    # running header: very top, small, short, page-number-ish or book title
    first = lines[0]
    dropped = None
    if (first["top"] + first["bottom"]) / 2 < height * 0.09 and first["h"] < med_h * 1.4:
        t = first["text"].strip()
        if re.match(r"^\d{1,3}\b", t) or t.lower().startswith("on belief") or (
                len(t) < 60 and not t.endswith((".", "?", "!", ":", '"'))):
            dropped = t
            lines = lines[1:]
    paras = []
    cur = ""
    prev_bottom = None
    for l in lines:
        if prev_bottom is not None and l["top"] - prev_bottom > med_h * 0.9:
            paras.append(cur.strip())
            cur = ""
        t = l["text"]
        if cur.endswith("-"):
            cur = cur[:-1] + t  # dehyphenate
        else:
            cur = (cur + " " + t).strip() if cur else t
        prev_bottom = l["bottom"]
    if cur.strip():
        paras.append(cur.strip())
    return paras, dropped


def main():
    doc = fitz.open(PDF)
    recs_out = []
    pref = {"L": 90, "R": -90}  # orientation seen on a sample spread
    n_half = 0
    with open(JSONL, "w", encoding="utf-8") as fh:
        for pno in range(doc.page_count):
            page = doc[pno]
            for side in ("L", "R"):
                img = render_half(page, side)
                rot = pref[side]
                res = ocr_pil(img, rot)
                conf, n = quality(res)
                if n < 150 or conf < 0.62:
                    res2 = ocr_pil(img, -rot)
                    conf2, n2 = quality(res2)
                    if (n2, conf2) > (n, conf):
                        res, conf, rot = res2, conf2, -rot
                        pref[side] = rot
                h_img = img.rotate(rot, expand=True).size[1]
                recs = to_records(res, h_img)
                lines = group_lines(recs)
                paras, dropped = rebuild(lines, h_img)
                n_half += 1
                fh.write(json.dumps({
                    "half": n_half, "pdf_page": pno, "side": side, "rot": rot,
                    "conf": round(conf, 3), "dropped_header": dropped,
                    "paras": paras}, ensure_ascii=False) + "\n")
                fh.flush()
                print(f"page {pno + 1}/{doc.page_count} {side} rot={rot} "
                      f"conf={conf:.2f} paras={len(paras)}", flush=True)
    print(f"DONE: {n_half} halves -> {JSONL}")


if __name__ == "__main__":
    main()
