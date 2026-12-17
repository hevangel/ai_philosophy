"""OCR v4 for 003 - On Belief (final).

Scan facts (verified visually):
- Front-matter pages are single book pages rotated +-90; the rest are
  spreads: two book pages per PDF page, each rotated +-90 independently.
- RapidOCR auto-corrects 180-degree line flips, so BOTH rotations OCR
  'readably'; naive score probing cannot pick the orientation.

Pipeline:
  pass 1: classify single/spread by ink coverage of the lower page region;
          OCR each piece (halves for spreads, whole page for singles) at
          BOTH rotations at 200 dpi; dump pieces.jsonl (resumable cache,
          one file per engine so switching engines never mixes caches).
  pass 2: Viterbi over pages; candidate outputs (rot combos) scored by
          sentence-continuity between page ends and starts; write
          belief_pages_v4.jsonl (one record per book page with paragraph
          rebuild, running-header stripping, printed page numbers).

Engines (--engine, default rapidocr): see ocr_engines.py. rapidocr returns
line boxes and keeps the original group_lines/rebuild path; the docling-v2-*
VLMs return whole paragraphs with element labels (PAGE_HEADER / PAGE_FOOTER
items are dropped, and their bare numbers feed the printed page number), so
group_lines/rebuild are skipped for them. Non-rapidocr engines write
suffixed cache/output files, never touching the rapidocr originals.
"""
import argparse
import json
import re
import statistics
from pathlib import Path

import fitz
import numpy as np
from PIL import Image

from ocr_engines import get_engine, paras_from_para_records


def parse_args():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("pdf", type=Path)
    ap.add_argument("outdir", type=Path)
    ap.add_argument("--engine", default="rapidocr",
                    help="rapidocr | docling-v2-2b | docling-v2-500m")
    ap.add_argument("--min-conf", type=float, default=0.35,
                    help="rapidocr line-confidence floor")
    ap.add_argument("--pages", type=int, default=0,
                    help="only process the first N PDF pages (0 = all); "
                         "useful for test runs")
    return ap.parse_args()


ARGS = parse_args()
PDF = ARGS.pdf
OUTDIR = ARGS.outdir
OUTDIR.mkdir(parents=True, exist_ok=True)
ENGINE_NAME = ARGS.engine
MIN_CONF = ARGS.min_conf
SFX = "" if ENGINE_NAME == "rapidocr" else f"-{ENGINE_NAME}"
PIECES = OUTDIR / f"belief_pieces{SFX}.jsonl"
FINAL = OUTDIR / f"belief_pages_v4{SFX}.jsonl"

engine = get_engine(ENGINE_NAME, MIN_CONF)


def render(page, dpi):
    pix = page.get_pixmap(dpi=dpi)
    return Image.frombytes("RGB", (pix.width, pix.height), pix.samples)


def ocr_pil(img, rot):
    recs = engine.ocr(img.rotate(rot, expand=True))
    return recs or []


def group_lines(recs):
    if not recs:
        return []
    med_h = statistics.median(r["y2"] - r["y"] for r in recs)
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


SENT_END = tuple(".?!:;”’\"")


def rebuild(lines, height):
    """(paragraphs, dropped_header, printed_page) from ordered lines."""
    if not lines:
        return [], None, None
    med_h = statistics.median(l["h"] for l in lines)
    first = lines[0]
    dropped, page_num = None, None
    if ((first["top"] + first["bottom"]) / 2 < height * 0.10
            and first["maxh"] < med_h * 1.6):
        t = first["text"].strip()
        m = re.match(r"^\s*(\d{1,3})\b", t)
        if m or t.lower().startswith("on belief") or (
                len(t) < 60 and not t.endswith((".", "?", "!", ":", '"'))):
            dropped = t
            if m:
                page_num = int(m.group(1))
            lines = lines[1:]
    if not lines:
        return [], dropped, page_num
    pitches = [b["top"] - a["top"] for a, b in zip(lines, lines[1:])
               if b["top"] > a["top"]]
    med_pitch = statistics.median(pitches) if pitches else 0
    paras, cur, prev = [], "", None
    for l in lines:
        if prev is not None and cur:
            if l["top"] - prev["top"] > med_pitch * 1.45:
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


def page_num_from(lines):
    for l in lines[:2] + lines[-2:]:
        m = re.match(r"^\s*(\d{1,3})\s*$", l["text"].strip()) or \
            re.match(r"^\s*(\d{1,3})\s+[A-Za-z]", l["text"].strip()) or \
            re.match(r"^[A-Za-z].*\s(\d{1,3})\s*$", l["text"].strip())
        if m:
            return int(m.group(1))
    return None


def continuity(prev_last_text, first_text):
    """Score how naturally `first_text` continues `prev_last_text`."""
    if not prev_last_text or not first_text:
        return 0.0
    score = 0.0
    p = prev_last_text.strip()
    f = first_text.strip()
    cont = not p.endswith(SENT_END) and f[:1].islower()
    new = (p.endswith(SENT_END) and f[:1].isupper())
    if cont:
        score += 2.0
    if new:
        score += 1.0
    return score


def pass1(doc):
    """OCR every piece at both rotations; cache to PIECES."""
    n_pages = ARGS.pages or doc.page_count
    done = set()
    if PIECES.exists():
        for line in open(PIECES, encoding="utf-8"):
            r = json.loads(line)
            done.add((r["pno"], r["side"], r["rot"]))
    kinds = {}
    with open(PIECES, "a", encoding="utf-8") as fh:
        for pno in range(n_pages):
            img = render(doc[pno], 200)
            w, h = img.size
            arr = np.array(img.convert("L"))
            ink = arr < 170
            band = ink[int(h * 0.58):int(h * 0.92), :]
            frac = float(band.mean())
            kind = "spread" if frac > 0.015 else "single"
            kinds[pno] = kind
            pieces = ([("L", img.crop((0, 0, w // 2, h))),
                       ("R", img.crop((w // 2, 0, w, h)))]
                      if kind == "spread" else [("ALL", img)])
            for side, piece in pieces:
                for rot in (90, -90):
                    if (pno, side, rot) in done:
                        continue
                    rot_img = piece.rotate(rot, expand=True)
                    recs = ocr_pil(piece, rot)
                    confs = [r["conf"] for r in recs
                             if r["conf"] is not None]
                    conf = (round(statistics.mean(confs), 3)
                            if confs else None)
                    # para-unit records ARE the ordered elements; line-unit
                    # records need the geometric line grouping
                    lines = recs if engine.unit == "para" else \
                        group_lines(recs)
                    fh.write(json.dumps({
                        "pno": pno, "side": side, "rot": rot, "kind": kind,
                        "conf": conf, "lines": lines,
                        "engine": ENGINE_NAME, "unit": engine.unit,
                        "height": rot_img.size[1]},
                        ensure_ascii=False) + "\n")
                    fh.flush()
            print(f"pass1 page {pno + 1}/{doc.page_count} {kind} "
                  f"band={frac:.4f}", flush=True)
    return kinds


def load_pieces():
    pieces = {}
    for line in open(PIECES, encoding="utf-8"):
        r = json.loads(line)
        if "height" not in r:
            # backfill for caches written before the field existed:
            # 200 dpi render is 1700x2200; halves rotate to 850 tall,
            # whole pages to 1700 tall
            r["height"] = 1700 if r["side"] == "ALL" else 850
        pieces[(r["pno"], r["side"], r["rot"])] = r
    return pieces


HEADER_HINT = re.compile(
    r"(\d{1,3}\s+on belief|on belief|digital ?heresy|give ?a ?s?hit|"
    r"from christ to lenin|father,? why did you|god resides|subject supposed|"
    r"no mercy|sacrifice versus|the anal object|antinomy of cyberspace|"
    r"gnosticism\? no, thanks|father\? why did)")


def header_pred(t):
    """First-line header conditions of rebuild(), minus the geometry."""
    t = t.strip()
    return bool(re.match(r"^\s*(\d{1,3})\b", t)
                or t.lower().startswith("on belief")
                or (len(t) < 60
                    and not t.endswith((".", "?", "!", ":", '"'))))


def orient_score(lines):
    """+2 if a running-header fragment is in the first lines, -2 if in the
    last (i.e. the page is reversed)."""
    if not lines:
        return 0.0
    top = " | ".join(l["text"].lower() for l in lines[:3])
    bot = " | ".join(l["text"].lower() for l in lines[-3:])
    s = 0.0
    if HEADER_HINT.search(top):
        s += 2.0
    if HEADER_HINT.search(bot):
        s -= 2.0
    return s


def pass2(kinds, pieces):
    """Viterbi over rotation combos; write FINAL records."""
    n = len(kinds)
    combos = []
    for pno in range(n):
        if kinds[pno] == "spread":
            combos.append([(l, r) for l in (90, -90) for r in (90, -90)])
        else:
            combos.append([(90,), (-90,)])
    # candidate text for a page under a combo: list of book-page line-lists
    def candidate_pages(pno, combo):
        if kinds[pno] == "spread":
            return [pieces[(pno, "L", combo[0])]["lines"],
                    pieces[(pno, "R", combo[1])]["lines"]]
        return [pieces[(pno, "ALL", combo[0])]["lines"]]

    def first_last(pages):
        first = pages[0][0]["text"] if pages and pages[0] else ""
        last = pages[-1][-1]["text"] if pages and pages[-1] else ""
        return first, last

    def piece_score(pno, side, rot):
        return orient_score(pieces[(pno, side, rot)]["lines"])

    W_ORIENT = 2.0
    W_CONT = 0.5

    def emit_score(pno, combo):
        if kinds[pno] == "spread":
            return W_ORIENT * (piece_score(pno, "L", combo[0]) +
                               piece_score(pno, "R", combo[1]))
        return W_ORIENT * piece_score(pno, "ALL", combo[0])

    V = [{} for _ in range(n)]
    back = [{} for _ in range(n)]
    for ci, combo in enumerate(combos[0]):
        V[0][ci] = emit_score(0, combo)
        back[0][ci] = None
    for i in range(1, n):
        for ci, combo in enumerate(combos[i]):
            emit = emit_score(i, combo)
            pages = candidate_pages(i, combo)
            first, _ = first_last(pages)
            best, best_prev = None, None
            for pi in V[i - 1]:
                pcombo = combos[i - 1][pi]
                ppages = candidate_pages(i - 1, pcombo)
                _, plast = first_last(ppages)
                sc = V[i - 1][pi] + continuity(plast, first) * W_CONT + emit
                if best is None or sc > best:
                    best, best_prev = sc, pi
            V[i][ci] = best
            back[i][ci] = best_prev
        print(f"pass2 page {i + 1}/{n}", flush=True)
    # backtrack
    ci = max(V[n - 1], key=lambda c: V[n - 1][c])
    path = [ci]
    for i in range(n - 1, 0, -1):
        ci = back[i][ci]
        path.append(ci)
    path.reverse()

    count = 0
    with open(FINAL, "w", encoding="utf-8") as fh:
        for pno, ci in enumerate(path):
            combo = combos[pno][ci]
            pages = candidate_pages(pno, combo)
            if kinds[pno] == "spread":
                book_pages = [("L", combo[0]), ("R", combo[1])]
            else:
                book_pages = [("ALL", combo[0])]
            for side, rot in book_pages:
                pr = pieces[(pno, side, rot)]
                lines, conf, height = pr["lines"], pr["conf"], pr["height"]
                if pr.get("unit", "line") == "para":
                    paras, dropped, pnum = paras_from_para_records(
                        lines, height, header_pred)
                else:
                    paras, dropped, pnum = rebuild(lines, height)
                count += 1
                fh.write(json.dumps({
                    "pdf_page": pno, "side": side, "rot": rot,
                    "kind": kinds[pno], "conf": conf,
                    "engine": pr.get("engine", "rapidocr"),
                    "dropped_header": dropped, "printed_page": pnum,
                    "paras": paras}, ensure_ascii=False) + "\n")
            print(f"final page {pno + 1}/{n} combo={combo}", flush=True)
    print(f"DONE: {count} book pages -> {FINAL}")


def main():
    doc = fitz.open(PDF)
    kinds = pass1(doc)
    pieces = load_pieces()
    pass2(kinds, pieces)


if __name__ == "__main__":
    main()
