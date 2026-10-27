"""Tests for the paper export (T17) and slide builder (T18)."""
from docx import Document
from pptx import Presentation

from tools import export_paper, make_slides

MD = """# A Title

Author One
Dept
author@x.edu

---

**Abstract**—Short *abstract*.

**Keywords**—a, b

## I. Introduction
A paragraph with **bold** and `code`.
1. First
2. Second

### A. Sub
RMSE = √( (1/n) Σ e² )

TABLE I. A TABLE

| A | B |
|---|---:|
| 1 | 2 |

## References
[1] A. Author, "Paper," 2020.
"""


def test_parse_finds_every_block_kind():
    kinds = [b.kind for b in export_paper.parse(MD)]
    assert kinds == ["title", "author", "abstract", "keywords", "h1", "para", "list", "h2", "eq",
                     "caption", "table", "h1", "ref"]
    table = next(b for b in export_paper.parse(MD) if b.kind == "table")
    assert table.items == [["A", "B"], ["1", "2"]]  # separator row dropped


def test_render_writes_two_column_body(tmp_path):
    doc = export_paper.render(export_paper.parse(MD), tmp_path)
    out = tmp_path / "p.docx"
    doc.save(out)
    d = Document(out)
    assert len(d.sections) == 2
    cols = d.sections[1]._sectPr.find("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}cols")
    assert cols.get("{http://schemas.openxmlformats.org/wordprocessingml/2006/main}num") == "2"
    text = "\n".join(p.text for p in d.paragraphs)
    assert "Abstract—Short abstract." in text and "1)\tFirst" in text


def test_slides_build_with_notes(tmp_path):
    out = make_slides.build(tmp_path / "s.pptx")
    prs = Presentation(out)
    assert len(prs.slides) == len(make_slides.SLIDES)
    assert all(s.notes_slide.notes_text_frame.text.startswith("[") for s in prs.slides)
