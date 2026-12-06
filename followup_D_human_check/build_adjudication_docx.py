#!/usr/bin/env python3
"""Word adjudication form for the items on which the two coders differ (6 December 2026).
Reads KEEP_PRIVATE/adjudication_list.csv (written by score_fulltext_check.py; no model codes) and the item text of the forms, and
writes ADJUDICATION/Adjudication_<n>_items.docx: for each item the passages, each coder's answers and notes, and tick boxes for
the agreed H and I (tagged ADJ|<item>|H|<answer>, read by score_fulltext_check.py --adjudicated).
Usage: python3 build_adjudication_docx.py   (run in the 24_fulltext_human_check folder)"""
import csv, datetime, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from docx import Document
from docx.oxml import parse_xml
from docx.oxml.ns import nsdecls, qn
from docx.shared import Cm, Pt
from openpyxl import load_workbook
import build_fulltext_check_docx as B

HERE = os.path.dirname(os.path.abspath(__file__))
rows = list(csv.DictReader(open(os.path.join(HERE, "KEEP_PRIVATE", "adjudication_list.csv"), encoding="utf-8")))
ws = load_workbook(os.path.join(HERE, "SEND_TO_CODERS", "FullText_Check_60_items_CODER_A_author.xlsx"))["Items"]
text = {ws.cell(row=r, column=1).value: {"title": ws.cell(row=r, column=2).value, "year": ws.cell(row=r, column=3).value,
                                          "dim": ws.cell(row=r, column=4).value, "pdf": ws.cell(row=r, column=5).value,
                                          "p1": ws.cell(row=r, column=6).value, "p2": ws.cell(row=r, column=7).value}
        for r in range(7, 67)}


def ans(h, i):
    return h + (" / " + i if h == "Yes" and i else "")


doc = Document()
sec = doc.sections[0]
sec.page_width, sec.page_height = Cm(21.0), Cm(29.7)
sec.left_margin = sec.right_margin = Cm(2.0)
sec.top_margin = sec.bottom_margin = Cm(1.8)
st = doc.styles["Normal"]
st.font.name = "Arial"; st.font.size = Pt(10)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Arial")
st.paragraph_format.space_after = Pt(3)
p = doc.add_paragraph(); r = p.add_run("Full-text check: adjudication of the %d items on which the coders differ" % len(rows)); r.bold = True; r.font.size = Pt(14)
doc.add_paragraph("Coder A and coder B settle each item together, by discussion, from the passages and the PDF if needed. "
                  "Tick one agreed answer in H, and one in I only when the agreed H is Yes. Do not use an AI tool. "
                  "Then save the file (keep .docx) and send it back.")
doc.add_paragraph("I (kind of measurement): System test = the AI system, its outputs or its data practices were tested or audited; "
                  "User outcome measured = an outcome measured in users with a scale, logs or behavioural data; Reported concerns or "
                  "experiences = participants said it, without a measured outcome; Other = anything else (for example a human safety "
                  "step whose actions are reported).")
for rw in rows:
    it = text[rw["item"]]
    lines = [("Study title", it["title"]), ("Dimension", it["dim"]), ("PDF file name", it["pdf"]), ("Passage 1", it["p1"])]
    if it["p2"]:
        lines.append(("Passage 2", it["p2"]))
    lines += [("Coder A", ans(rw["A_H"], rw["A_I"])), ("Coder A note", rw["A_note"]),
              ("Coder B", ans(rw["B_H"], rw["B_I"])), ("Coder B note", rw["B_note"])]
    t = doc.add_table(rows=1 + len(lines) + 2, cols=2)
    t.style = "Table Grid"
    m = t.rows[0].cells[0].merge(t.rows[0].cells[1])
    B.label(m, "Item %s   (year %s)" % (rw["item"], it["year"])); B.shade(m, B.BLUE)
    for k, (a, v) in enumerate(lines, start=1):
        B.label(t.rows[k].cells[0], a); t.rows[k].cells[1].text = v or ""; B.shade(t.rows[k].cells[0], B.GREY)
    n = 1 + len(lines)
    B.label(t.rows[n].cells[0], "Agreed H")
    B.options(t.rows[n].cells[1], "ADJ|" + rw["item"], "H", B.H_OPTS)
    B.label(t.rows[n + 1].cells[0], "Agreed I (only if H = Yes)")
    B.options(t.rows[n + 1].cells[1], "ADJ|" + rw["item"], "I", B.I_OPTS)
    B.widths(t, [4.6, 12.4])
    B.keep_rows(t)
    doc.add_paragraph()
zoom = doc.settings.element.find(qn("w:zoom"))
if zoom is not None:
    zoom.set(qn("w:percent"), "100")
cp = doc.core_properties
cp.author = ""; cp.last_modified_by = ""; cp.title = "Full-text check: adjudication"; cp.comments = ""
cp.created = cp.modified = datetime.datetime(2026, 12, 6, 15, 30, 0)
os.makedirs(os.path.join(HERE, "ADJUDICATION"), exist_ok=True)
out = os.path.join(HERE, "ADJUDICATION", "Adjudication_%d_items.docx" % len(rows))
doc.save(out)
print("saved", out)
