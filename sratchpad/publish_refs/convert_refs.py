# -*- coding: utf-8 -*-
"""Convert downloaded reference PDFs/HTML into site-friendly markdown for the
publish section's reference panel.

Usage: py -3 -I convert_refs.py [ids...]

Each job below was downloaded separately (see publish/papers.json for the
source URL of every file). Page markers are inserted at PDF page boundaries;
`offset` maps PDF pages to the printed journal pagination (printed = pdf + offset).
"""
import os, re, sys
import fitz

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))  # repo root
PUB = os.path.join(ROOT, "publish")

JOBS = [
    # ---- reconstructing_philosophy ----
    dict(id="ginsborg-2025", slug="reconstructing_philosophy",
         title="History of Philosophy as a Source of Meaning",
         creators="Hannah Ginsborg",
         venue="European Journal of Philosophy 33(1), pp. 3–16 (2025) — the Mark Sacks Lecture; the paper this manuscript replies to",
         offset=2,
         source="https://philosophy.berkeley.edu/people/page/23",
         note="Author copy hosted by UC Berkeley. Printed page numbers shown (PDF page + 2)."),
    dict(id="sauer-2025", slug="reconstructing_philosophy",
         title="The End of History",
         creators="Hanno Sauer",
         venue="Inquiry 68(7), pp. 1739–1763 (2025; first published online 2022)",
         offset=None,
         source="https://research-portal.uu.nl/en/publications/the-end-of-history",
         note="Accepted-manuscript copy from the Utrecht University research portal; its own pagination differs from the printed journal pages, so markers show MS pages."),
    dict(id="sauer-2026", slug="reconstructing_philosophy",
         title="The Ends of History: A Reply to Sauer",
         creators="Hanno Sauer",
         venue="Inquiry 69(4), pp. 2275–2285 (2026; first published online 2023)",
         offset=2274,
         source="https://doi.org/10.1080/0020174X.2023.2190771",
         note="Open-access (CC BY-NC) published version of record, Taylor & Francis. Printed page numbers shown."),
    dict(id="antognazza-2015", slug="reconstructing_philosophy",
         title="The Benefit to Philosophy of the Study of Its History",
         creators="Maria Rosa Antognazza",
         venue="British Journal for the History of Philosophy 23(1), pp. 161–184 (2015)",
         offset=None,
         source="https://kclpure.kcl.ac.uk/portal/en/publications/the-benefit-to-philosophy-of-the-study-of-its-history",
         note="Green open-access accepted manuscript from King's College London (pagination may differ from the printed journal)."),
    dict(id="glock-2008", slug="reconstructing_philosophy"),
    dict(id="chi-1989", slug="reconstructing_philosophy",
         title="Self-explanations: How Students Study and Use Examples in Learning to Solve Problems",
         creators="Michelene T. H. Chi, Miriam Bassok, Matthew W. Lewis, Peter Reimann, Robert Glaser",
         venue="Cognitive Science 13(2), pp. 145–182 (1989)",
         offset=None,
         source="https://education.asu.edu/lcl/publications/chi-m-t-h-bassok-m-lewis-m-reimann-p-glaser-r-1989-self-explanations-how-students",
         note="Copy hosted by Arizona State University (Learning Sciences lab)."),
    dict(id="kapur-2008", slug="reconstructing_philosophy",
         title="Productive Failure",
         creators="Manu Kapur",
         venue="Cognition and Instruction 26(3), pp. 379–424 (2008)",
         offset=None,
         source="https://arch.kuleuven.be/studeren/tall/artikels/productive-failure-kapur.pdf",
         note="Copy hosted by KU Leuven (Technology Augmented Learning & Living)."),
    dict(id="kapur-2014", slug="reconstructing_philosophy",
         title="Productive Failure in Learning Math",
         creators="Manu Kapur",
         venue="Cognitive Science 38(5), pp. 1008–1022 (2014)",
         offset=None,
         source="https://www.cse.iitk.ac.in/users/se367/14/Readings/",
         note="Copy hosted by IIT Kanpur course readings."),
    dict(id="kirschner-2006", slug="reconstructing_philosophy",
         title="Why Minimal Guidance During Instruction Does Not Work: An Analysis of the Failure of Constructivist, Discovery, Problem-Based, Experiential, and Inquiry-Based Teaching",
         creators="Paul A. Kirschner, John Sweller, Richard E. Clark",
         venue="Educational Psychologist 41(2), pp. 75–86 (2006)",
         offset=None,
         source="https://itgs.ict.usc.edu/papers/Constructivism_KirschnerEtAl_EP_06.pdf",
         note="Copy hosted by the USC Institute for Creative Technologies."),
    dict(id="schwartz-bransford-1998", slug="reconstructing_philosophy",
         title="A Time for Telling",
         creators="Daniel L. Schwartz, John D. Bransford",
         venue="Cognition and Instruction 16(4), pp. 475–522 (1998)",
         offset=None,
         source="https://aaalab.stanford.edu/papers/time_for_telling.pdf",
         note="Copy hosted by Stanford's AAA Lab (author's lab)."),
    dict(id="walters-wilder-2023", slug="reconstructing_philosophy",
         title="Fabrication and Errors in the Bibliographic Citations Generated by ChatGPT",
         creators="W. H. Walters, E. I. Wilder",
         venue="Scientific Reports 13, Article 14045 (2023) — open access",
         offset=None,
         source="https://www.nature.com/articles/s41598-023-41032-5",
         note="Open-access publisher PDF (CC BY 4.0)."),
    dict(id="toub-2026", slug="reconstructing_philosophy", html=True,
         title="Migrating the GitHub Copilot runtime to Rust, using Copilot",
         creators="Stephen Toub",
         venue="The GitHub Blog, 16 September 2026 (updated 23 September 2026) — the software-rewrite case study used in §5",
         source="https://github.blog/ai-and-ml/generative-ai/migrating-the-github-copilot-runtime-to-rust-using-copilot/",
         note="Web essay converted from the GitHub Blog page."),
    # ---- value_of_making_and_experiencing ----
    dict(id="mackenzie-2026", slug="value_of_making_and_experiencing",
         title="Fear and Loathing in Silicon Valley: Does AI Threaten Our Valuing Practices?",
         creators="Jordan MacKenzie",
         venue="Philosophers' Imprint 26(25), pp. 1–13 (2026) — the paper this manuscript replies to",
         offset=0,
         source="https://journals.publishing.umich.edu/phimp/article/id/7153/",
         note="Open-access publisher PDF (CC BY-NC-ND 4.0), University of Michigan Publishing."),
    dict(id="cross-2025", slug="value_of_making_and_experiencing",
         title="Tool, Collaborator, or Participant: AI and Artistic Agency",
         creators="Anthony Cross",
         venue="The British Journal of Aesthetics 65(4), pp. 535–551 (2025)",
         offset=None,
         source="https://philpapers.org/archive/CROTCO-36.pdf",
         note="Author's accepted version deposited on PhilArchive (please cite the published version)."),
    dict(id="porter-machery-2024", slug="value_of_making_and_experiencing",
         title="AI-Generated Poetry Is Indistinguishable from Human-Written Poetry and Is Rated More Favorably",
         creators="Brian Porter, Edouard Machery",
         venue="Scientific Reports 14, Article 26133 (2024) — open access",
         offset=None,
         source="https://www.nature.com/articles/s41598-024-76900-1",
         note="Open-access publisher PDF (CC BY 4.0)."),
]

WILEY_JUNK = re.compile(
    r"^(?:\d+\s*,\s*)?Downloaded from (?:https?://)?(?:onlinelibrary\.wiley\.com|Wiley Online Library)|"
    r"^Wiley Online Library \(www\.wileyonlinelibrary\.com\)\.?|"
    r"^This article is protected by copyright\. All rights reserved\.?$|"
    r"^\d+ , Downloaded", re.I)

FOOTER_JUNK = re.compile(
    r"^\s*\d{4,}\s*$|"                      # stray long numbers (download counters)
    r"^Correspondence\b.*$|"
    r"^https?://doi\.org/\S+$", re.I)

def clean_line(ln):
    ln = ln.replace("Æ", "\u2019").replace("⌐", "\u00a9")
    ln = re.sub(r"\u00ad", "", ln)          # soft hyphens
    ln = re.sub(r"\s+", " ", ln).strip()
    return ln

def page_text(page):
    """Extract a page as blocks; each block becomes one paragraph candidate."""
    blocks = []
    for b in page.get_text("blocks"):
        x0, y0, x1, y1, text = b[0], b[1], b[2], b[3], b[4]
        lines = [clean_line(l) for l in text.split("\n")]
        lines = [l for l in lines if l]
        blocks.append((y0, lines))
    blocks.sort(key=lambda b: b[0])
    return [lines for _, lines in blocks if lines]

def pdf_to_md(job):
    src = os.path.join(PUB, job["slug"], "references", job["id"] + ".pdf")
    doc = fitz.open(src)
    out = []
    for pi, page in enumerate(doc):
        printed = (pi + 1 + job["offset"]) if job.get("offset") is not None else None
        marker = "p. %d" % (printed if printed is not None else pi + 1)
        out.append("\n\n**[%s]**\n\n" % marker)
        paras = page_text(page)
        # de-hyphenate across paragraph boundaries within a page
        merged = []
        for lines in paras:
            if not lines:
                continue
            merged.append(lines)
        # drop junk lines
        def keep(lines):
            return [l for l in lines if not WILEY_JUNK.search(l) and not FOOTER_JUNK.search(l)]
        rendered = []
        for lines in merged:
            lines = keep(lines)
            if not lines:
                continue
            text = ""
            for l in lines:
                if text.endswith("-") and l and (l[0].islower() or l[0].isdigit()):
                    text = text[:-1] + l          # join hyphenated word
                elif text:
                    text += " " + l
                else:
                    text = l
            rendered.append(text)
        body = "\n\n".join(rendered)
        body = re.sub(r" \[\d+\]", "", body)      # stray bracketed download counts
        out.append(body)
    text = "".join(out)
    # Drop whole paragraphs that are the Wiley T&Cs download footer.
    paras = text.split("\n\n")
    paras = [p for p in paras
             if not re.match(r"^\d[\d ,]*,?\s*\d*\s*,?\s*Downloaded from ", p)
             and "onlinelibrary.wiley.com/terms-and-conditions" not in p]
    return "\n\n".join(paras)

HTML_TO_MD_SECTIONS = ["main", "article", "div.post-content", "div.entry-content"]

def _el_to_md(el, out, depth=0):
    """Minimal recursive HTML -> markdown for the blog-essay structures we meet."""
    from bs4 import NavigableString, Tag
    if isinstance(el, NavigableString):
        text = re.sub(r"\s+", " ", str(el))
        out.append(text)
        return
    if not isinstance(el, Tag):
        return
    name = el.name.lower()
    if name in ("script", "style", "nav", "aside", "form", "footer"):
        return
    if name in ("h1", "h2", "h3", "h4"):
        level = int(name[1])
        out.append("\n\n" + "#" * level + " ")
        for c in el.children:
            _el_to_md_inline(c, out)
        out.append("\n\n")
        return
    if name == "p":
        out.append("\n\n")
        for c in el.children:
            _el_to_md_inline(c, out)
        out.append("\n\n")
        return
    if name in ("ul", "ol"):
        out.append("\n\n")
        for i, li in enumerate([c for c in el.children if isinstance(c, Tag)]):
            marker = "- " if name == "ul" else ("%d. " % (i + 1))
            out.append("\n" + marker)
            for c in li.children:
                _el_to_md(c, out)
        out.append("\n\n")
        return
    if name in ("pre",):
        code = el.get_text()
        out.append("\n\n```\n" + code.strip("\n") + "\n```\n\n")
        return
    if name == "br":
        out.append("\n")
        return
    if name == "blockquote":
        out.append("\n\n")
        for c in el.children:
            _el_to_md(c, out)
        return
    for c in el.children:
        _el_to_md(c, out)

def _el_to_md_inline(el, out):
    from bs4 import NavigableString, Tag
    if isinstance(el, NavigableString):
        out.append(re.sub(r"\s+", " ", str(el)))
        return
    if not isinstance(el, Tag):
        return
    name = el.name.lower()
    if name in ("strong", "b"):
        out.append("**")
        for c in el.children: _el_to_md_inline(c, out)
        out.append("**")
        return
    if name in ("em", "i"):
        out.append("*")
        for c in el.children: _el_to_md_inline(c, out)
        out.append("*")
        return
    if name == "a":
        href = el.get("href", "")
        out.append("[")
        for c in el.children: _el_to_md_inline(c, out)
        out.append("](" + href + ")")
        return
    if name == "code":
        out.append("`" + el.get_text() + "`")
        return
    for c in el.children:
        _el_to_md_inline(c, out)

def html_to_md(job):
    """GitHub Blog page -> markdown from the article element."""
    from bs4 import BeautifulSoup
    src = os.path.join(PUB, job["slug"], "references", job["id"] + ".html")
    soup = BeautifulSoup(open(src, encoding="utf-8").read(), "html.parser")
    art = None
    for sel in HTML_TO_MD_SECTIONS:
        art = soup.select_one(sel)
        if art:
            break
    if art is None:
        raise SystemExit("no article element found in " + src)
    for tag in art.select("script, style, aside, form"):
        tag.decompose()
    out = []
    for c in art.children:
        _el_to_md(c, out)
    md = "".join(out)
    md = re.sub(r"[ \t]+\n", "\n", md)
    md = re.sub(r"\n{3,}", "\n\n", md)
    return md

HEADER = """<!--
Reference material for publish/{slug}. Downloaded on 2026-12-16 from:
{source}
{note}
-->

# {title}

**{creators}**

*{venue}*

"""

def main():
    ids = sys.argv[1:]
    done = []
    for job in JOBS:
        if ids and job["id"] not in ids:
            continue
        if "title" not in job:          # link-only entries (no local file)
            continue
        slug_dir = os.path.join(PUB, job["slug"], "references")
        out_path = os.path.join(slug_dir, job["id"] + ".md")
        if job.get("html"):
            body = html_to_md(job)
        else:
            body = pdf_to_md(job)
        with open(out_path, "w", encoding="utf-8", newline="\n") as f:
            f.write(HEADER.format(slug=job["slug"], source=job["source"],
                                  note=job.get("note", ""), title=job["title"],
                                  creators=job["creators"], venue=job["venue"]) + body.strip() + "\n")
        words = len(re.findall(r"\S+", body))
        done.append("%s.md  (%d words)" % (job["id"], words))
    print("\n".join(done) if done else "nothing to do")

if __name__ == "__main__":
    main()
