"""OCR engine layer for the on-series conversion pipeline.

Engines selectable via --engine in the ocr_*.py scripts:

  rapidocr         RapidOCR (ONNX) line detector/recognizer - the original
                   engine. Returns per-line boxes + confidences.
  docling-v2-2b    IBM Granite Docling V2 2B document-parsing VLM (Apache-2.0).
                   GPU recommended (bf16, ~5.4GB); falls back to CPU.
  docling-v2-500m  IBM Granite Docling V2 500M - same model, lighter.
  docling-v2       alias for docling-v2-2b.

Engine contract (see ocr_belief4.py / ocr_humour.py for the consumer side):

  engine.unit     "line" | "para"
                  "line": records are OCR text lines; the scripts run their
                          geometric group_lines()/rebuild() logic (unchanged).
                  "para": records are whole paragraphs/elements straight from
                          the model; the scripts skip line grouping and use
                          paras_from_para_records() below.
  engine.ocr(img) -> list[record], where record =
      {"text": str, "conf": float|None, "x": int, "y": int,
       "x2": int, "y2": int, "kind": str}
      coords are pixels in the image AS PASSED IN (the scripts do any
      rotation before calling); conf is None when the engine has no
      per-record confidence (the Docling VLMs); kind is an element label
      ("TEXT", "SECTION_HEADER", "PAGE_HEADER", "PAGE_FOOTER", "FORMULA",
      "CODE", "TABLE", "" when unknown).

Model card (granite-docling-v2): fixed prompt "<doclang>" only - the model
does not follow free-form instructions; decode with skip_special_tokens=False
(DocLang tags are special tokens) and max_new_tokens up to 16384.
"""
import os
import re

import numpy as np
from PIL import Image

# transformers 5 auto-loads hub "liger" kernels which need triton (not
# available on Windows); disable them - plain eager layers work fine.
os.environ.setdefault("USE_HUB_KERNELS", "NO")

GRID = 512  # DocLang location-token grid (0-511 per axis)


class RapidOcrEngine:
    """Original engine: RapidOCR line boxes + confidences (unchanged logic)."""

    unit = "line"

    def __init__(self, min_conf=0.35):
        self.min_conf = min_conf
        from rapidocr_onnxruntime import RapidOCR  # lazy: only this engine
        self._ocr = RapidOCR()

    def ocr(self, img):
        arr = np.array(img.convert("RGB"))[:, :, ::-1]
        res, _ = self._ocr(arr)
        recs = []
        for box, text, conf in (res or []):
            if float(conf) < self.min_conf:
                continue
            xs = [p[0] for p in box]
            ys = [p[1] for p in box]
            recs.append({"text": text, "conf": float(conf), "x": min(xs),
                         "y": min(ys), "x2": max(xs), "y2": max(ys),
                         "kind": ""})
        return recs


class DoclingV2Engine:
    """IBM Granite Docling V2 (2B or 500M): full-page image -> DocLang.

    Returns paragraph-level records derived from the deserialized
    DoclingDocument (element type + bbox + text), so the pipeline can keep
    doing header/page-number stripping and paragraph assembly, while the
    model itself handles reading order, tables and italics.
    """

    unit = "para"

    def __init__(self, model_id, device=None):
        import torch
        from transformers import AutoModelForImageTextToText, AutoProcessor
        self.model_id = model_id
        self.device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        dtype = torch.bfloat16 if self.device == "cuda" else torch.float32
        print(f"[docling-v2] loading {model_id} on {self.device} ({dtype})",
              flush=True)
        self.processor = AutoProcessor.from_pretrained(model_id)
        self.model = AutoModelForImageTextToText.from_pretrained(
            model_id, dtype=dtype, device_map="auto")
        self.max_new_tokens = 16384

    def ocr(self, img):
        if not isinstance(img, Image.Image):
            img = Image.fromarray(np.asarray(img))
        import torch
        messages = [{"role": "user",
                     "content": [{"type": "image", "image": img},
                                 {"type": "text", "text": "<doclang>"}]}]
        inputs = self.processor.apply_chat_template(
            messages, add_generation_prompt=True, tokenize=True,
            return_dict=True, return_tensors="pt").to(self.model.device)
        with torch.inference_mode():
            out = self.model.generate(**inputs, max_new_tokens=16384,
                                      do_sample=False)
        gen = out[0][inputs["input_ids"].shape[1]:]
        doctags = self.processor.tokenizer.decode(
            gen, skip_special_tokens=False)
        doctags = re.sub(r"<\|[a-z_]+\|>", "", doctags).strip()
        return self._doctags_to_records(doctags, img.size)

    def _doctags_to_records(self, doctags, size):
        w, h = size
        sx, sy = w / GRID, h / GRID
        try:
            from docling_core.transforms.deserializer.doclang import (
                DocLangDocDeserializer)
            doc = DocLangDocDeserializer().deserialize_str(doctags)
        except Exception as e:
            print(f"    [docling-v2] deserializer failed ({e}); "
                  f"fallback regex parse", flush=True)
            return self._fallback_parse(doctags, sx, sy)
        recs = []
        for item, _level in doc.iterate_items():
            kind = str(getattr(item, "label", "") or "").upper()
            text = ""
            if hasattr(item, "text") and item.text:
                text = item.text
            elif kind.startswith("TABLE") or kind == "TABLE":
                try:
                    text = item.export_to_markdown(doc=doc)
                except Exception:
                    text = ""
            if not text or kind == "PICTURE":
                continue
            prov = getattr(item, "prov", None)
            bbox = prov[0].bbox if prov else None
            recs.append({"text": text, "conf": None, "kind": kind,
                         "x": int(bbox.l * sx) if bbox else 0,
                         "y": int(bbox.t * sy) if bbox else 0,
                         "x2": int(bbox.r * sx) if bbox else w,
                         "y2": int(bbox.b * sy) if bbox else h})
        return recs

    def _fallback_parse(self, doctags, sx, sy):
        """Regex fallback if the deserializer rejects a page's DocLang."""
        recs = []
        pat = re.compile(
            r"<(page_header|page_footer|section_header\w*|text|formula|code)>"
            r"((?:<loc_\d+>){4})(.*?)</\1>", re.S)
        for tag, locs, text in pat.findall(doctags):
            nums = [int(v) for v in re.findall(r"<loc_(\d+)>", locs)]
            text = re.sub(r"<[^>]+>", "", text).strip()
            if not text:
                continue
            kind = {"text": "TEXT", "section_header": "SECTION_HEADER"}.get(
                tag, tag.upper())
            recs.append({"text": text, "conf": None, "kind": kind,
                         "x": int(nums[0] * sx), "y": int(nums[1] * sy),
                         "x2": int(nums[2] * sx), "y2": int(nums[3] * sy)})
        return recs


ENGINES = {
    "rapidocr": lambda min_conf=0.35: RapidOcrEngine(min_conf),
    "docling-v2-2b": lambda min_conf=0.35: DoclingV2Engine(
        "ibm-granite/granite-docling-v2-2b"),
    "docling-v2-500m": lambda min_conf=0.35: DoclingV2Engine(
        "ibm-granite/granite-docling-v2-500m"),
}
ALIASES = {"docling-v2": "docling-v2-2b"}


def list_engines():
    return sorted(ENGINES) + ["docling-v2 (alias docling-v2-2b)"]


def get_engine(name, min_conf=0.35):
    name = ALIASES.get(name, name)
    if name not in ENGINES:
        raise ValueError(f"unknown engine {name!r}; choose from "
                         f"{', '.join(sorted(ENGINES))}")
    return ENGINES[name](min_conf)


def paras_from_para_records(recs, height, header_pred):
    """(paras, dropped_header, printed_page) for engine.unit == "para".

    Element labels PAGE_HEADER / PAGE_FOOTER are dropped outright (that is
    what the model labels them); the printed page number is taken from a
    bare-number footer/header. If the model emitted no such labels, fall
    back to the same geometric heuristic the line engines use: first
    paragraph near the top of the page + header_pred(text).
    """
    paras, dropped, pnum = [], None, None
    for r in recs:
        kind = (r.get("kind") or "").upper()
        t = (r.get("text") or "").strip()
        if not t:
            continue
        if kind in ("PAGE_HEADER", "PAGE_FOOTER"):
            m = re.match(r"^\s*(\d{1,3})\s*$", t)
            if m:
                # the scan's running headers carry the page number (same
                # convention as rebuild() for line units); footer only fills in
                if pnum is None or kind == "PAGE_HEADER":
                    pnum = int(m.group(1))
            if dropped is None:
                dropped = t
            continue
        paras.append(t)
    if dropped is None and paras and recs:
        first = recs[0]
        mid = (first["y"] + first["y2"]) / 2
        if height and mid < height * 0.10 and header_pred(paras[0]):
            dropped = paras[0]
            paras = paras[1:]
    return paras, dropped, pnum
