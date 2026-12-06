#!/usr/bin/env python3
"""Word versions of the two blinded coding forms (6 December 2026), built from the .xlsx forms so that the items, passages and
instructions are identical. Each item is a small table; the answers are clickable tick boxes (Word content-control check boxes,
each tagged "<item>|<column>|<answer>" so that score_fulltext_check.py can read them), and the note is typed into a yellow cell.
Usage: python3 build_fulltext_check_docx.py   (run in the 24_fulltext_human_check folder; needs python-docx and openpyxl)"""
import copy, datetime, os
from docx import Document
from docx.enum.section import WD_ORIENT
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt, RGBColor
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "SEND_TO_CODERS")
H_OPTS = ["Yes", "No", "Unclear"]
I_OPTS = ["System test", "User outcome measured", "Reported concerns or experiences", "Other"]
J_OPTS = ["Yes", "No"]
YELLOW, GREY, BLUE = "FFF2CC", "F2F2F2", "DDEBF7"
W14 = 'xmlns:w14="http://schemas.microsoft.com/office/word/2010/wordml"'


def shade(cell, fill):
    tcPr = cell._tc.get_or_add_tcPr()
    tcPr.append(parse_xml('<w:shd %s w:val="clear" w:color="auto" w:fill="%s"/>' % (nsdecls("w"), fill)))


def checkbox(paragraph, tag, checked=False):
    sym = "☒" if checked else "☐"
    xml = ('<w:sdt %s %s><w:sdtPr><w:rPr><w:rFonts w:ascii="MS Gothic" w:eastAsia="MS Gothic" w:hAnsi="MS Gothic"/>'
           '<w:sz w:val="24"/></w:rPr><w:tag w:val="%s"/><w14:checkbox><w14:checked w14:val="%d"/>'
           '<w14:checkedState w14:val="2612" w14:font="MS Gothic"/><w14:uncheckedState w14:val="2610" w14:font="MS Gothic"/>'
           '</w14:checkbox></w:sdtPr><w:sdtContent><w:r><w:rPr><w:rFonts w:ascii="MS Gothic" w:eastAsia="MS Gothic" '
           'w:hAnsi="MS Gothic"/><w:sz w:val="24"/></w:rPr><w:t>%s</w:t></w:r></w:sdtContent></w:sdt>') % (
        nsdecls("w"), W14, tag, 1 if checked else 0, sym)
    paragraph._p.append(parse_xml(xml))


def options(cell, item, col, opts, chosen=None):
    p = cell.paragraphs[0]
    for k, o in enumerate(opts):
        if k and len(opts) > 3 and k == 2:
            p.add_run().add_break()
        checkbox(p, "%s|%s|%s" % (item, col, o), checked=(o == chosen))
        p.add_run("\u00a0" + o.replace(" ", "\u00a0") + "      ")
    shade(cell, YELLOW)


def keep_rows(table):
    for row in table.rows:
        trPr = row._tr.get_or_add_trPr()
        trPr.append(parse_xml('<w:cantSplit %s/>' % nsdecls("w")))
        for c in row.cells:
            for p in c.paragraphs:
                p.paragraph_format.keep_with_next = True
    for c in table.rows[-1].cells:
        for p in c.paragraphs:
            p.paragraph_format.keep_with_next = False


def widths(table, cms):
    table.autofit = False
    tblPr = table._tbl.tblPr
    tw = tblPr.find(qn("w:tblW"))
    if tw is None:
        tw = parse_xml('<w:tblW %s/>' % nsdecls("w"))
        style = tblPr.find(qn("w:tblStyle"))
        (style.addnext(tw) if style is not None else tblPr.insert(0, tw))
    tw.set(qn("w:w"), str(int(sum(cms) * 567)))
    tw.set(qn("w:type"), "dxa")
    for i, w in enumerate(cms):
        table.columns[i].width = Cm(w)
    for row in table.rows:
        for i, w in enumerate(cms):
            row.cells[i].width = Cm(w)


def label(cell, text, bold=True):
    cell.text = ""
    r = cell.paragraphs[0].add_run(text)
    r.bold = bold


def item_table(doc, it, example=None):
    rows = [("Study title", it["title"]), ("Dimension", it["dim"]), ("PDF file name", it["pdf"]), ("Passage 1", it["p1"])]
    if it["p2"]:
        rows.append(("Passage 2", it["p2"]))
    t = doc.add_table(rows=1 + len(rows) + 4, cols=2)
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    hdr = t.rows[0].cells
    m = hdr[0].merge(hdr[1])
    label(m, "Item %s   (year %s)%s" % (it["item"], it["year"], "   WORKED EXAMPLE, NOT SCORED" if example else ""))
    shade(m, BLUE)
    for i, (k, v) in enumerate(rows, start=1):
        label(t.rows[i].cells[0], k)
        t.rows[i].cells[1].text = v or ""
        shade(t.rows[i].cells[0], GREY)
    n = 1 + len(rows)
    ex = example or {}
    label(t.rows[n].cells[0], "H. Measured in this study?")
    options(t.rows[n].cells[1], it["item"], "H", H_OPTS, ex.get("H"))
    label(t.rows[n + 1].cells[0], "I. Kind of measurement (only if H = Yes)")
    options(t.rows[n + 1].cells[1], it["item"], "I", I_OPTS, ex.get("I"))
    label(t.rows[n + 2].cells[0], "J. Opened the PDF?")
    options(t.rows[n + 2].cells[1], it["item"], "J", J_OPTS, ex.get("J"))
    label(t.rows[n + 3].cells[0], "K. Notes (optional)")
    t.rows[n + 3].cells[1].text = ex.get("K", "")
    shade(t.rows[n + 3].cells[1], YELLOW)
    widths(t, [4.6, 12.4])
    keep_rows(t)
    doc.add_paragraph()


def build(coder):
    wb = load_workbook(os.path.join(SRC, "FullText_Check_60_items_CODER_%s.xlsx" % coder))
    ins = [wb["Instructions"].cell(row=r, column=1).value for r in range(1, 10)]
    defs = [(wb["Definitions"].cell(row=r, column=1).value, wb["Definitions"].cell(row=r, column=2).value) for r in range(2, 11)]
    ws = wb["Items"]
    g = lambda r, c: ws.cell(row=r, column=c).value
    items = [{"item": g(r, 1), "title": g(r, 2), "year": g(r, 3), "dim": g(r, 4), "pdf": g(r, 5), "p1": g(r, 6), "p2": g(r, 7)}
             for r in range(7, 67) if g(r, 1)]
    assert len(items) == 60, len(items)
    exr = 6
    ex_item = {"item": "EX", "title": g(exr, 2), "year": g(exr, 3), "dim": g(exr, 4), "pdf": g(exr, 5), "p1": g(exr, 6), "p2": g(exr, 7)}
    ex_ans = {"H": g(exr, 8), "I": g(exr, 9), "J": g(exr, 10), "K": g(exr, 11)}

    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
    for side in ("left_margin", "right_margin"):
        setattr(sec, side, Cm(2.0))
    sec.top_margin = sec.bottom_margin = Cm(1.8)
    st = doc.styles["Normal"]
    st.font.name = "Arial"
    st.font.size = Pt(10)
    st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
    st.paragraph_format.space_after = Pt(3)

    h = doc.add_paragraph()
    r = h.add_run(ins[0]); r.bold = True; r.font.size = Pt(14)
    p = doc.add_paragraph(); p.add_run(ins[1]).bold = True
    doc.add_paragraph(ins[2])
    doc.add_paragraph("How to answer in this Word file. Each item below is one table. Click a box to tick it (click again to untick); "
                      "if your program does not tick boxes, delete the box and type X in its place. Tick exactly one box in H. "
                      "Tick one box in I only when H is Yes. Type any note in the yellow Notes cell. Do not change the item text.")
    doc.add_paragraph(ins[3].replace("Column H (Measured in this study?)", "H (Measured in this study?)")
                      .replace("(column E gives the file name; the PDFs are in the pdfs folder) and then mark column J Yes",
                               "(the item gives the file name) and then tick Yes in J; if you do not have the PDFs, judge from the passages and tick No in J"))
    doc.add_paragraph(ins[4].replace("Column I (Kind of measurement), only when H is Yes:", "I (Kind of measurement), only when H is Yes:"))
    doc.add_paragraph(ins[5].replace("Column K (Notes)", "K (Notes)"))
    doc.add_paragraph("The first item (EX) is a worked example, already filled in; it is not scored.")
    doc.add_paragraph(ins[7].replace("are on the Definitions sheet", "are in the table below"))
    doc.add_paragraph(ins[8].replace("Return the saved file to the author.",
                                     "Save the file (keep the .docx format) and return it to the author by email. "
                                     "At the end, write how many hours the coding took."))

    dt = doc.add_table(rows=1 + len(defs), cols=2)
    dt.style = "Table Grid"
    label(dt.rows[0].cells[0], "Dimension"); label(dt.rows[0].cells[1], "Counts as this dimension")
    for c in dt.rows[0].cells:
        shade(c, BLUE)
    for i, (k, v) in enumerate(defs, start=1):
        label(dt.rows[i].cells[0], k); dt.rows[i].cells[1].text = v
    widths(dt, [4.6, 12.4])
    doc.add_paragraph()

    item_table(doc, ex_item, example=ex_ans)
    for it in items:
        item_table(doc, it)

    p = doc.add_paragraph(); p.add_run("Finished").bold = True
    ht = doc.add_table(rows=2, cols=2)
    ht.style = "Table Grid"
    label(ht.rows[0].cells[0], "Hours the coding took"); shade(ht.rows[0].cells[1], YELLOW)
    label(ht.rows[1].cells[0], "Did you use any AI tool? (Yes / No)"); shade(ht.rows[1].cells[1], YELLOW)
    widths(ht, [7.0, 10.0])

    cp = doc.core_properties
    cp.author = ""; cp.last_modified_by = ""; cp.title = "Full-text check: blinded coding form (%s)" % ("Coder A" if coder.startswith("A") else "Coder B")
    cp.comments = ""; cp.keywords = ""; cp.subject = ""
    cp.created = cp.modified = datetime.datetime(2026, 12, 6, 13, 0, 0)
    zoom = doc.settings.element.find(qn("w:zoom"))
    if zoom is not None:
        zoom.set(qn("w:percent"), "100")
    out = os.path.join(SRC, "FullText_Check_60_items_CODER_%s.docx" % coder)
    doc.save(out)
    print("saved", out)


if __name__ == "__main__":
    build("A_author")
    build("B_second_coder")
