"""Smoke-test an OCR engine on one page: PDF (rendered at 200 dpi) or PNG.

Examples:
  py -3 test_docling.py "<pdf>" --page 5 --engine docling-v2-500m
  py -3 test_docling.py belief_p2.png --engine docling-v2-2b --rot 90
  py -3 test_docling.py "<pdf>" --page 5 --engine docling-v2-2b --compare
"""
import argparse
import time
from pathlib import Path

import fitz
from PIL import Image

from ocr_engines import get_engine


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("source", type=Path, help="PDF or image file")
    ap.add_argument("--page", type=int, default=1,
                    help="0-based PDF page (ignored for images)")
    ap.add_argument("--engine", default="docling-v2-500m")
    ap.add_argument("--rot", type=int, default=0,
                    help="extra rotation (degrees) applied before OCR")
    ap.add_argument("--dpi", type=int, default=200)
    ap.add_argument("--compare", action="store_true",
                    help="also run rapidocr on the same image")
    args = ap.parse_args()

    if args.source.suffix.lower() == ".pdf":
        doc = fitz.open(args.source)
        pix = doc[args.page].get_pixmap(dpi=args.dpi)
        img = Image.frombytes("RGB", (pix.width, pix.height), pix.samples)
        src = f"{args.source.name} page {args.page}"
    else:
        img = Image.open(args.source)
        src = args.source.name
    if args.rot:
        img = img.rotate(args.rot, expand=True)
    print(f"source: {src}  size: {img.size[0]}x{img.size[1]}")

    if args.compare:
        t0 = time.perf_counter()
        rapid = get_engine("rapidocr")
        recs = rapid.ocr(img)
        print(f"\n=== rapidocr ({time.perf_counter() - t0:.1f}s, "
              f"{len(recs)} lines) ===")
        for r in recs[:20]:
            print(f"  [{r['conf']:.2f}] {r['text']}")

    engine = get_engine(args.engine)
    t0 = time.perf_counter()
    recs = engine.ocr(img)
    dt = time.perf_counter() - t0
    print(f"\n=== {args.engine} ({dt:.1f}s, {len(recs)} records) ===")
    for r in recs:
        print(f"  [{r['kind'] or 'TEXT'}] {r['text']}")


if __name__ == "__main__":
    main()
