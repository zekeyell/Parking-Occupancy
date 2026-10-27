"""T17: export ``paper/paper.md`` to an IEEE conference-style Word document.

Layout follows the IEEE conference template (US Letter, Times New Roman 10 pt, title
and authors across the page, body in two 3.5-inch columns, small-caps section heads,
8 pt table/figure captions and references). If Prof. Lee's own template is provided,
pass it with ``--template``: its styles are used as the base document.

The Markdown is the single source of truth; re-run this after every paper edit.

Run: ``python -m tools.export_paper`` (add ``--pdf`` to also save a PDF and count pages
with Microsoft Word, Windows only).
"""
from __future__ import annotations

import argparse
import re
from dataclasses import dataclass, field
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt

FONT = "Times New Roman"
COLUMN_WIDTH = Inches(3.45)
MAX_FIG_HEIGHT = Inches(2.8)


# ---------- Markdown parsing ----------

@dataclass
class Block:
    kind: str                 # title, author, abstract, keywords, h1, h2, h3, para, eq, list, table, caption, figure, ref
    text: str = ""
    items: list = field(default_factory=list)   # list items or table rows
    path: str = ""            # figure image path
    ordered: bool = False


EQUATION = re.compile(r"^[^.|#!\-\[*][^|]{0,160} = [^|]*[^.:]$")


def parse(md: str) -> list[Block]:
    lines = re.sub(r"<!--.*?-->", "", md, flags=re.S).splitlines()
    blocks: list[Block] = []
    i, in_header = 0, True
    while i < len(lines):
        line = lines[i].rstrip()
        s = line.strip()
        if not s or s == "---":
            if s == "---":
                in_header = False
            i += 1
            continue
        if s.startswith("# "):
            blocks.append(Block("title", s[2:]))
        elif in_header:
            # author block: consecutive lines until a blank line
            group = []
            while i < len(lines) and lines[i].strip():
                group.append(lines[i].strip())
                i += 1
            blocks.append(Block("author", items=group))
            continue
        elif s.startswith("**Abstract**"):
            blocks.append(Block("abstract", re.sub(r"^\*\*Abstract\*\*\s*[â€”-]\s*", "", s)))
        elif s.startswith("**Keywords**"):
            blocks.append(Block("keywords", re.sub(r"^\*\*Keywords\*\*\s*[â€”-]\s*", "", s)))
        elif s.startswith("#### "):
            blocks.append(Block("h3", s[5:]))
        elif s.startswith("### "):
            blocks.append(Block("h2", s[4:]))
        elif s.startswith("## "):
            blocks.append(Block("h1", s[3:]))
        elif s.startswith("!["):
            m = re.match(r"!\[[^\]]*\]\(([^)]+)\)", s)
            blocks.append(Block("figure", path=m.group(1) if m else ""))
        elif re.match(r"^(TABLE [IVXLC]+\.|Fig\. \d+\.)", s):
            blocks.append(Block("caption", s))
        elif s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].strip().startswith("|"):
                cells = [c.strip() for c in lines[i].strip().strip("|").split("|")]
                if not all(re.fullmatch(r":?-{2,}:?", c) for c in cells):
                    rows.append(cells)
                i += 1
            blocks.append(Block("table", items=rows))
            continue
        elif re.match(r"^\[\d+\] ", s):
            blocks.append(Block("ref", s))
        elif re.match(r"^(\d+\.|-) ", s):
            ordered = s[0].isdigit()
            items = []
            while i < len(lines) and re.match(r"^(\d+\.|-) ", lines[i].strip()):
                items.append(re.sub(r"^(\d+\.|-) ", "", lines[i].strip()))
                i += 1
            blocks.append(Block("list", items=items, ordered=ordered))
            continue
        elif EQUATION.match(s):
            blocks.append(Block("eq", s))
        else:
            blocks.append(Block("para", s))
        i += 1
    return blocks


INLINE = re.compile(r"(\*\*[^*]+\*\*|\*[^*]+\*|`[^`]+`)")


def add_runs(p, text: str, size: float | None = None, bold: bool = False, italic: bool = False):
    """Add text with **bold**, *italic* and `code` markup as runs."""
    for part in INLINE.split(text):
        if not part:
            continue
        b, it, code = bold, italic, False
        if part.startswith("**") and part.endswith("**"):
            part, b = part[2:-2], True
        elif part.startswith("*") and part.endswith("*") and len(part) > 1:
            part, it = part[1:-1], not italic
        elif part.startswith("`") and part.endswith("`"):
            part, code = part[1:-1], True
        r = p.add_run(part)
        r.bold, r.italic = b, it
        r.font.name = "Courier New" if code else FONT
        if size:
            r.font.size = Pt(size - (1 if code else 0))
    return p


# ---------- Word helpers ----------

def set_cols(section, num: int, space_in: float = 0.25):
    cols = section._sectPr.find(qn("w:cols"))
    if cols is None:
        cols = OxmlElement("w:cols")
        section._sectPr.append(cols)
    cols.set(qn("w:num"), str(num))
    cols.set(qn("w:space"), str(int(space_in * 1440)))


def small_caps(run):
    rpr = run._element.get_or_add_rPr()
    sc = OxmlElement("w:smallCaps")
    rpr.append(sc)


def fmt(p, size=10, align=WD_ALIGN_PARAGRAPH.JUSTIFY, before=0, after=0, first=0.0, left=0.0, hanging=0.0,
        keep_next=False):
    pf = p.paragraph_format
    p.alignment = align
    pf.space_before, pf.space_after = Pt(before), Pt(after)
    pf.first_line_indent = Inches(-hanging) if hanging else Inches(first)
    pf.left_indent = Inches(left + hanging) if hanging or left else None
    pf.line_spacing = 1.0
    pf.keep_with_next = keep_next
    for r in p.runs:
        if r.font.size is None:
            r.font.size = Pt(size)
    return p


def table_borders(table):
    """Simple IEEE-like table: thin borders on all cells."""
    tbl = table._tbl
    tblPr = tbl.tblPr
    borders = OxmlElement("w:tblBorders")
    for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
        el = OxmlElement(f"w:{edge}")
        el.set(qn("w:val"), "single")
        el.set(qn("w:sz"), "4")
        el.set(qn("w:color"), "000000")
        borders.append(el)
    tblPr.append(borders)


def setup(doc):
    st = doc.styles["Normal"]
    st.font.name = FONT
    st.font.size = Pt(10)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), FONT)
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    sec.top_margin, sec.bottom_margin = Inches(0.75), Inches(1.0)
    sec.left_margin = sec.right_margin = Inches(0.625)
    set_cols(sec, 1)


# ---------- rendering ----------

def render(blocks: list[Block], paper_dir: Path, template: Path | None = None) -> Document:
    doc = Document(str(template)) if template else Document()
    if template:
        for p in list(doc.paragraphs):        # keep the template's styles, drop its sample text
            p._element.getparent().remove(p._element)
        for t in list(doc.tables):
            t._element.getparent().remove(t._element)
    setup(doc)
    two_col_started = False
    authors = []

    def start_two_columns():
        nonlocal two_col_started
        if two_col_started:
            return
        if authors:
            render_authors(doc, authors)
        sec = doc.add_section(WD_SECTION.CONTINUOUS)
        set_cols(sec, 2)
        two_col_started = True

    for b in blocks:
        if b.kind == "title":
            p = doc.add_paragraph()
            add_runs(p, b.text, size=24)
            fmt(p, 24, WD_ALIGN_PARAGRAPH.CENTER, after=12)
        elif b.kind == "author":
            authors.append(b.items)
        elif b.kind == "abstract":
            start_two_columns()
            p = doc.add_paragraph()
            r = p.add_run("Abstractâ€”")
            r.bold, r.italic, r.font.size = True, True, Pt(9)
            add_runs(p, b.text, size=9, bold=True)
            fmt(p, 9, after=6, first=0.14)
        elif b.kind == "keywords":
            p = doc.add_paragraph()
            r = p.add_run("Keywordsâ€”")
            r.bold, r.italic, r.font.size = True, True, Pt(9)
            add_runs(p, b.text, size=9, bold=True, italic=True)
            fmt(p, 9, after=8, first=0.14)
        elif b.kind == "h1":
            start_two_columns()
            p = doc.add_paragraph()
            r = p.add_run(b.text)
            r.font.size = Pt(10)
            small_caps(r)
            fmt(p, 10, WD_ALIGN_PARAGRAPH.CENTER, before=6, after=3, keep_next=True)
        elif b.kind == "h2":
            p = doc.add_paragraph()
            add_runs(p, b.text, size=10, italic=True)
            fmt(p, 10, WD_ALIGN_PARAGRAPH.LEFT, before=6, after=3, keep_next=True)
        elif b.kind == "h3":
            p = doc.add_paragraph()
            add_runs(p, b.text, size=10, italic=True)
            fmt(p, 10, WD_ALIGN_PARAGRAPH.LEFT, before=3, after=2, first=0.14, keep_next=True)
        elif b.kind == "para":
            p = doc.add_paragraph()
            add_runs(p, b.text, size=10)
            fmt(p, 10, first=0.14)
        elif b.kind == "eq":
            p = doc.add_paragraph()
            add_runs(p, b.text, size=10, italic=False)
            fmt(p, 10, WD_ALIGN_PARAGRAPH.CENTER, before=3, after=3)
        elif b.kind == "list":
            for n, item in enumerate(b.items, 1):
                p = doc.add_paragraph()
                p.add_run(f"{n})\t" if b.ordered else "â€¢\t").font.size = Pt(10)
                add_runs(p, item, size=10)
                fmt(p, 10, hanging=0.2, left=0.1)
        elif b.kind == "caption" and b.text.startswith("TABLE"):
            num, _, title = b.text.partition(". ")
            p = doc.add_paragraph()
            r = p.add_run(num)
            r.font.size = Pt(8)
            r.add_break(WD_BREAK.LINE)
            r2 = p.add_run(title.rstrip("."))
            r2.font.size = Pt(8)
            small_caps(r2)
            fmt(p, 8, WD_ALIGN_PARAGRAPH.CENTER, before=6, after=3, keep_next=True)
        elif b.kind == "caption":
            p = doc.add_paragraph()
            add_runs(p, b.text, size=8)
            fmt(p, 8, WD_ALIGN_PARAGRAPH.JUSTIFY, before=2, after=6)
        elif b.kind == "figure":
            img = (paper_dir / b.path).resolve()
            from PIL import Image  # noqa: PLC0415  (installed with python-docx/python-pptx)

            with Image.open(img) as im:
                w, h = im.size
            width = min(COLUMN_WIDTH, int(MAX_FIG_HEIGHT * w / h))  # tall charts: limit height
            p = doc.add_paragraph()
            p.add_run().add_picture(str(img), width=width)
            fmt(p, 10, WD_ALIGN_PARAGRAPH.CENTER, before=4, after=0, keep_next=True)
        elif b.kind == "table":
            rows = b.items
            ncols = max(len(r) for r in rows)
            size = 8 if ncols <= 3 else 6.5
            t = doc.add_table(rows=len(rows), cols=ncols)
            t.alignment = WD_TABLE_ALIGNMENT.CENTER
            table_borders(t)
            for ri, row in enumerate(rows):
                for ci in range(ncols):
                    cell = t.cell(ri, ci)
                    cell.paragraphs[0].text = ""
                    p = cell.paragraphs[0]
                    add_runs(p, row[ci] if ci < len(row) else "", size=size, bold=(ri == 0))
                    fmt(p, size, WD_ALIGN_PARAGRAPH.LEFT if ci == 0 else WD_ALIGN_PARAGRAPH.CENTER,
                        keep_next=ri < len(rows) - 1)  # keep the table on one page/column
                trPr = t.rows[ri]._tr.get_or_add_trPr()
                trPr.append(OxmlElement("w:cantSplit"))
            gap = doc.add_paragraph()  # small gap after a table
            gap.paragraph_format.space_after = Pt(0)
            gap.add_run().font.size = Pt(4)
        elif b.kind == "ref":
            p = doc.add_paragraph()
            add_runs(p, b.text, size=8)
            fmt(p, 8, WD_ALIGN_PARAGRAPH.JUSTIFY, hanging=0.25)
            p.paragraph_format.line_spacing = Pt(9)  # IEEE references: 8 pt on a 9 pt line
    return doc


def render_authors(doc, authors: list[list[str]]):
    t = doc.add_table(rows=1, cols=len(authors))
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    for ci, lines in enumerate(authors):
        cell = t.cell(0, ci)
        for li, line in enumerate(lines):
            p = cell.paragraphs[0] if li == 0 else cell.add_paragraph()
            r = p.add_run(line)
            r.font.size = Pt(11 if li == 0 else 10)
            r.italic = 0 < li < len(lines) - 1
            fmt(p, 10, WD_ALIGN_PARAGRAPH.CENTER)
    doc.add_paragraph().paragraph_format.space_after = Pt(6)


def word_pdf(docx_path: Path) -> tuple[int, Path | None]:
    """Count pages with Microsoft Word and try to save a PDF next to the .docx (Windows only).

    Uses Word through PowerShell COM, so no extra Python package is needed."""
    import subprocess  # noqa: PLC0415

    src, pdf = docx_path.resolve(), docx_path.with_suffix(".pdf").resolve()
    ps = (
        "$w = New-Object -ComObject Word.Application; $w.Visible = $false; "
        f"$d = $w.Documents.Open('{src}'); $d.Repaginate(); $n = $d.ComputeStatistics(2); "
        f"try {{ $d.ExportAsFixedFormat('{pdf}', 17); $ok = 1 }} catch {{ $ok = 0 }}; "
        "$d.Close($false); $w.Quit(); Write-Output \"$n $ok\""
    )
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True,
                         timeout=300).stdout.split()
    pages, ok = int(out[-2]), out[-1] == "1"
    return pages, (pdf if ok and pdf.exists() else None)


def main(argv: list[str] | None = None) -> Path:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--input", default="paper/paper.md")
    ap.add_argument("--output", default="paper/paper_ieee.docx")
    ap.add_argument("--template", default=None, help="optional .docx template whose styles to use")
    ap.add_argument("--pdf", action="store_true", help="also count pages / save PDF with Microsoft Word")
    a = ap.parse_args(argv)
    src = Path(a.input)
    doc = render(parse(src.read_text(encoding="utf-8")), src.parent, Path(a.template) if a.template else None)
    out = Path(a.output)
    out.parent.mkdir(parents=True, exist_ok=True)
    doc.save(out)
    print(f"Saved {out}")
    if a.pdf:
        pages, pdf = word_pdf(out)
        print(f"Pages: {pages}" + (f"; saved {pdf}" if pdf else "; PDF export not available in this Word"))
    return out


if __name__ == "__main__":
    main()
