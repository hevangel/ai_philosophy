"""Convert 010 - On Evil (EPUB) into corpus markdown.

The epub has one XHTML page per spine item; the NCX is a flat page list, so
chapters are detected from <h2>/<h1> headings (number words One..Four mark
the four chapters, plus Foreword / Notes / Index). In-chapter uppercase
sections fold into their chapter.
"""
import json
import re
import sys
from pathlib import Path

from bs4 import BeautifulSoup
import zipfile

EPUB = Path(sys.argv[1])
MD_ROOT = Path(sys.argv[2])

TITLE = "On Evil"
BOOK_NAME = "010 - On Evil - Morton"

NUM_WORDS = {"one", "two", "three", "four", "five", "six", "seven"}
BOUNDARY = {"foreword", "notes", "index"}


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


def render_inline(el):
    """Inline text with *italics*."""
    out = []
    for node in el.children:
        if isinstance(node, type(BeautifulSoup("", "xml").new_tag("i"))) or \
                getattr(node, "name", None) in ("i", "em"):
            t = node.get_text(" ", strip=True)
            if t:
                out.append(f"*{t}*")
        elif getattr(node, "name", None) == "br":
            out.append(" ")
        elif hasattr(node, "children"):
            out.append(render_inline(node))
        else:
            out.append(str(node))
    return re.sub(r"\s+", " ", "".join(out)).strip()


def page_paragraphs(soup):
    paras = []
    body = soup.body or soup
    for el in body.find_all(["p", "h1", "h2", "h3", "h4", "blockquote"], recursive=True):
        # skip nested duplicates (e.g. p inside blockquote handled here only once)
        txt = render_inline(el)
        if not txt:
            continue
        if re.fullmatch(r"Page\s+\w+", txt):
            continue
        paras.append(txt)
    return paras


def main():
    z = zipfile.ZipFile(EPUB)
    opf = z.read("content.opf").decode("utf-8", "replace")
    spine = re.search(r"<spine[^>]*>(.*?)</spine>", opf, re.S).group(1)
    refs = re.findall(r'idref="([^"]+)"', spine)
    manifest = dict(re.findall(r'<item id="([^"]+)"[^>]*href="([^"]+)"', opf))

    items = []  # (href, soup, headings, first_para_texts)
    for r in refs:
        href = manifest.get(r)
        if not href:
            continue
        if not href.startswith("content/"):
            href = "content/" + href
        raw = z.read(href).decode("utf-8", "replace")
        soup = BeautifulSoup(raw, "xml")
        heads = [h.get_text(" ", strip=True) for h in soup.find_all(["h1", "h2"])]
        items.append({"href": href, "soup": soup, "heads": heads,
                      "name": href.split("/")[-1]})

    # find chapter starts
    starts = []  # (index, title)
    for i, it in enumerate(items):
        heads = [h for h in it["heads"] if h]
        lower = [h.lower().strip(". ") for h in heads]
        if any(h in BOUNDARY for h in lower):
            title = next(h for h, lo in zip(heads, lower) if lo in BOUNDARY)
            starts.append((i, title.strip()))
            continue
        num = next((h for h in lower if h in NUM_WORDS), None)
        if num:
            name = next((h for h in heads
                         if h.lower().strip(". ") not in NUM_WORDS), "")
            title = f"{num.capitalize()} {name}".strip()
            starts.append((i, title))

    chapters = []
    for k, (i, title) in enumerate(starts):
        end = starts[k + 1][0] if k + 1 < len(starts) else len(items)
        chapters.append((title, i, end))
    # front matter before the first boundary start
    first_start = min((s[0] for s in starts), default=len(items))
    if first_start > 0:
        chapters.insert(0, ("Front Matter", 0, first_start))

    outdir = MD_ROOT / BOOK_NAME
    outdir.mkdir(parents=True, exist_ok=True)
    meta = {"book": BOOK_NAME, "chapters": []}
    n = 0
    for title, i0, i1 in chapters:
        paras = []
        for it in items[i0:i1]:
            paras.extend(page_paragraphs(it["soup"]))
        # merge paragraphs split at page boundaries
        merged = []
        for p in paras:
            if merged and not merged[-1][-1:] in '.!?:"”’)' \
                    and p[:1].islower():
                merged[-1] = merged[-1] + " " + p
            elif merged and merged[-1].endswith("-"):
                merged[-1] = merged[-1][:-1] + p
            else:
                merged.append(p)
        paras = merged
        words = sum(len(p.split()) for p in paras)
        if words < 3:
            print(f"    .. skipped empty chapter {title!r} ({words} words)")
            continue
        n += 1
        fname = sanitize_filename(title) + ".md"
        body = "\n\n".join(paras)
        md = (f"# {TITLE}\n\n"
              f"*Source: {BOOK_NAME} — chapter {n}*\n\n{body}\n")
        (outdir / fname).write_text(md, encoding="utf-8")
        meta["chapters"].append({"n": n, "title": title, "file": fname,
                                 "words": words})
    (outdir / "_meta.json").write_text(
        json.dumps(meta, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{BOOK_NAME}: {len(meta['chapters'])} chapters, "
          f"{sum(c['words'] for c in meta['chapters']):,} words")


if __name__ == "__main__":
    main()
