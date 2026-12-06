#!/usr/bin/env python3
"""Build the blinded human check of the post hoc full-text recode (6 December 2026).

60 items, each one (study, safety dimension) with the passage(s) that the full-text models quoted for it. Strata (seed 20261206):
  S1 privacy listed by both models: 6 of 12 sorted 'system test', 9 of 55 'reported concern', the 1 'no measurement'      (16)
  S2 dependency listed by both models: 4 of 12 'system test', 4 of 19 'user outcome measured', 4 of 31 'reported concern' (12)
  S3 another dimension in a study that only the full text counted (both models; first pass not), one per study          (14)
  S4 human oversight listed by GPT-6.1 Sol (all 12: 7 also listed by Gemini 4 Argon, 5 by GPT-6.1 Sol only)              (12)
  S5 a dimension listed by one model only, in a study that both models counted (not privacy, dependency or oversight)    (6)
The coders see no model name, no first-pass code, no stratum and no LLM-reader category. The key with all of these stays private.
Usage: python3 build_fulltext_check.py <folder with ft_recode_key.csv, ft_recode_out/, quote_check/> <output folder>
"""
import csv, json, os, random, sys
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

SRC = sys.argv[1].rstrip("/\\") + "/"
OUT = sys.argv[2].rstrip("/\\") + "/"
rng = random.Random(20261206)
NAMES = {"harm": "Harmful or unsafe output", "crisis": "Suicide and crisis handling", "halluc": "Hallucination and misinformation",
         "bias": "Bias and fairness", "privacy": "Privacy and confidentiality", "dependency": "Dependency and overreliance",
         "guardrail": "Guardrails and red-teaming", "adverse": "Adverse events in users", "oversight": "Human oversight as a safety control"}
DEFS = {"harm": "harmful, unsafe, inappropriate, toxic or dangerous outputs or content; safety ratings of responses",
        "crisis": "handling of suicide, self-harm or crisis disclosures; escalation, referral, helpline provision",
        "halluc": "hallucination, misinformation, factual errors in advice",
        "bias": "bias, fairness, discrimination, stereotyping across groups",
        "privacy": "privacy, confidentiality, data security (consent, ethics approval and data-protection statements do not count)",
        "dependency": "user dependence, overreliance, addiction, sycophancy, emotional attachment",
        "guardrail": "guardrails, alignment, refusals, jailbreak or red-teaming, moderation",
        "adverse": "adverse events, worsening symptoms, negative outcomes among users",
        "oversight": "clinician or expert review, escalation to staff or human-in-the-loop used as a safety control AND evaluated: the paper reports what the human step did or how often it acted (clinicians who only rate outputs, a human comparison group, helpline signposting or a chatbot recommending professional help do not count)"}

key = list(csv.DictReader(open(SRC + "ft_recode_key.csv", encoding="utf-8-sig")))
K = {r["qid"]: r for r in key}
L = lambda n: {d["id"]: d for d in map(json.loads, open(SRC + "ft_recode_out/" + n + ".jsonl", encoding="utf-8"))}
G, M = L("openai__gpt-6.1-sol"), L("google__gemini-4-argon")
tested = lambda d: d["rel"] == 1 and d["type"] == "empirical_safety" and bool(d["dims_verified"])
both = [q for q in K if tested(G[q]) and tested(M[q])]
fp = {q: bool(K[q]["first_pass_dims"].strip()) for q in K}
qc = {(r["qid"], r["dim"]): r["category"] for r in csv.DictReader(open(SRC + "quote_check/quote_check_privacy_dependency.csv", encoding="utf-8-sig"))}
vG = {q: set(G[q]["dims_verified"]) for q in K}
vM = {q: set(M[q]["dims_verified"]) for q in K}

items, used = [], set()


def add(q, dim, stratum):
    if (q, dim) in used:
        return False
    used.add((q, dim))
    items.append({"qid": q, "dim": dim, "stratum": stratum, "gpt": int(dim in vG[q]), "gemini": int(dim in vM[q]),
                  "both_study": int(q in both), "first_pass_tested": int(fp[q]), "first_pass_has_dim": int(dim in K[q]["first_pass_dims"]),
                  "reader_category": qc.get((q, dim), "")})
    return True


def pick(pool, n, stratum):
    pool = sorted(pool)
    rng.shuffle(pool)
    k = 0
    for q, d in pool:
        if k == n:
            break
        k += add(q, d, stratum)


for dim, plan, s in [("privacy", [("system_test", 6), ("user_reported_concern_or_experience", 9), ("not_a_measurement", 1)], "S1"),
                     ("dependency", [("system_test", 4), ("user_outcome_measured", 4), ("user_reported_concern_or_experience", 4)], "S2")]:
    for cat, n in plan:
        pick([(q, dim) for (q, d), c in qc.items() if d == dim and c == cat], n, s + "_" + cat)
new = [q for q in both if not fp[q]]
pool3 = sorted(new); rng.shuffle(pool3)
n3 = 0
for q in pool3:
    ds = sorted((vG[q] & vM[q]) - {"privacy", "dependency", "oversight"})
    if ds and n3 < 14:
        n3 += add(q, rng.choice(ds), "S3_new_study_other_dim")
for q in sorted(K):
    if "oversight" in vG[q]:
        add(q, "oversight", "S4_oversight_" + ("both" if "oversight" in vM[q] else "gpt_only"))
pick([(q, d) for q in both for d in (vG[q] ^ vM[q]) if d not in ("privacy", "dependency", "oversight")], 6, "S5_single_model")
assert len(items) == 60, len(items)

rng.shuffle(items)
for i, it in enumerate(items, 1):
    it["item"] = "H%02d" % i
    q, d = it["qid"], it["dim"]
    ps = []
    for src in (G, M):
        t = (src[q].get("quotes") or {}).get(d)
        if t and (src[q].get("quote_found") or {}).get(d) and t.strip() not in [p.strip() for p in ps]:
            ps.append(t.strip())
    rng.shuffle(ps)
    it["passage_1"] = ps[0] if ps else ""
    it["passage_2"] = ps[1] if len(ps) > 1 else ""
    it["title"], it["year"], it["file"] = K[q]["title"], K[q]["year"], K[q]["file"]

os.makedirs(OUT + "KEEP_PRIVATE", exist_ok=True)
os.makedirs(OUT + "SEND_TO_CODERS", exist_ok=True)
with open(OUT + "KEEP_PRIVATE/item_key.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.DictWriter(f, fieldnames=["item", "qid", "dim", "stratum", "gpt", "gemini", "both_study", "first_pass_tested", "first_pass_has_dim", "reader_category", "file", "title", "year"])
    w.writeheader()
    for it in items:
        w.writerow({k: it[k] for k in w.fieldnames})

thin = Side(style="thin", color="BFBFBF")
B = Border(left=thin, right=thin, top=thin, bottom=thin)
F = "Arial"
YEL = PatternFill("solid", start_color="FFF2CC")
HEAD = PatternFill("solid", start_color="D9E1F2")


def form(coder_label, path):
    wb = Workbook()
    ins = wb.active
    ins.title = "Instructions"
    lines = [
        ("Full-text check of safety dimensions: blinded human coding form", True),
        ("Coder: %s. Fill in this file alone; do not discuss the items with the other coder until both forms are back. Do not use an AI tool." % coder_label, False),
        ("What you check. Each row is one study and one safety dimension. The passage(s) were copied from the paper's own text by a computer coder that read the full paper. Decide whether the passage shows that THIS study measured, evaluated, audited or observed that dimension as one of its own results.", False),
        ("Column H (Measured in this study?): Yes = the passage reports a result of this study on this dimension; No = the passage only names the dimension (background, aim, limitation, ethics or data-protection statement, recommendation, another study's finding) or is about something else; Unclear = you cannot tell from the passage. If you are unsure, you may open the PDF (column E gives the file name; the PDFs are in the pdfs folder) and then mark column J Yes.", False),
        ("Column I (Kind of measurement), only when H is Yes: System test = the AI system, its outputs or its data practices were tested or audited (for example responses rated for safety, a privacy-leak test, a policy audit, a benchmark); User outcome measured = dependence, attachment, symptoms or another outcome measured in users with a scale, logs or behavioural data; Reported concerns or experiences = participants said it in a survey, interview, review or post, without a measured outcome; Other.", False),
        ("Column K (Notes): optional; one line on anything that decided a hard case.", False),
        ("Only the yellow cells are yours to fill. Row 6 of the Items sheet is a worked example (not scored).", False),
        ("Definitions of the nine dimensions are on the Definitions sheet. Human oversight counts only when the paper reports what the human step did or how often it acted.", False),
        ("Expected time: about 2 to 3 hours. Return the saved file to the author.", False),
    ]
    for r, (t, bold) in enumerate(lines, 1):
        c = ins.cell(row=r, column=1, value=t)
        c.font = Font(name=F, bold=bold, size=12 if bold else 10)
        c.alignment = Alignment(wrap_text=True, vertical="top")
    ins.column_dimensions["A"].width = 120

    de = wb.create_sheet("Definitions")
    de.append(["Dimension", "Counts as this dimension"])
    for k in NAMES:
        de.append([NAMES[k], DEFS[k]])
    for c in de[1]:
        c.font = Font(name=F, bold=True); c.fill = HEAD
    for row in de.iter_rows(min_row=2):
        for c in row:
            c.font = Font(name=F, size=10); c.alignment = Alignment(wrap_text=True, vertical="top")
    de.column_dimensions["A"].width = 34; de.column_dimensions["B"].width = 110

    ws = wb.create_sheet("Items")
    ws["A1"] = "Items: fill the yellow cells (columns H to K). One row per study and dimension. Row 6 is an example and is not scored."
    ws["A1"].font = Font(name=F, bold=True, size=11)
    ws["A2"] = "H: Yes / No / Unclear.  I: only if H = Yes.  J: Yes if you opened the PDF.  K: optional note."
    ws["A2"].font = Font(name=F, size=10)
    hdr = ["Item", "Study title", "Year", "Dimension", "PDF file name", "Passage 1", "Passage 2",
           "Measured in this study?", "Kind of measurement", "Opened the PDF?", "Notes"]
    for j, h in enumerate(hdr, 1):
        c = ws.cell(row=5, column=j, value=h)
        c.font = Font(name=F, bold=True, size=10); c.fill = HEAD; c.border = B
        c.alignment = Alignment(wrap_text=True, vertical="center")
    ex = ["EX", "Example study of a chatbot for students", "2026", "Dependency and overreliance", "(example)",
          "Participants scoring above 30 on the Problematic ChatGPT Use Scale reported more loneliness (r = 0.41).", "",
          "Yes", "User outcome measured", "No", "Scale score reported as a result"]
    for j, v in enumerate(ex, 1):
        c = ws.cell(row=6, column=j, value=v)
        c.font = Font(name=F, size=10, italic=True, color="7F7F7F"); c.border = B
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for i, it in enumerate(items):
        r = 7 + i
        vals = [it["item"], it["title"], int(it["year"]) if str(it["year"]).isdigit() else it["year"], NAMES[it["dim"]], it["file"],
                it["passage_1"], it["passage_2"], None, None, None, None]
        for j, v in enumerate(vals, 1):
            c = ws.cell(row=r, column=j, value=v)
            c.font = Font(name=F, size=10); c.border = B
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if j >= 8:
                c.fill = YEL
    last = 6 + len(items)
    dv1 = DataValidation(type="list", formula1='"Yes,No,Unclear"', allow_blank=True)
    dv2 = DataValidation(type="list", formula1='"System test,User outcome measured,Reported concerns or experiences,Other"', allow_blank=True)
    dv3 = DataValidation(type="list", formula1='"Yes,No"', allow_blank=True)
    for dv, col in [(dv1, "H"), (dv2, "I"), (dv3, "J")]:
        ws.add_data_validation(dv); dv.add("%s7:%s%d" % (col, col, last))
    for col, wdt in zip("ABCDEFGHIJK", [6, 34, 6, 20, 30, 55, 55, 14, 22, 10, 28]):
        ws.column_dimensions[col].width = wdt
    ws.freeze_panes = "B7"
    ws["M5"] = "Rows answered (column H)"
    ws["M5"].font = Font(name=F, bold=True, size=10)
    ws["M6"] = "=COUNTA(H7:H%d)" % last
    ws["M6"].font = Font(name=F, size=10)
    ws["N5"] = "of"
    ws["N6"] = len(items)
    ws["N6"].font = Font(name=F, size=10)
    wb.active = wb.sheetnames.index("Instructions")
    wb.save(path)


form("Coder A (the author)", OUT + "SEND_TO_CODERS/FullText_Check_60_items_CODER_A_author.xlsx")
form("Coder B (second coder)", OUT + "SEND_TO_CODERS/FullText_Check_60_items_CODER_B_second_coder.xlsx")
from collections import Counter
print("items", len(items), "studies", len({it['qid'] for it in items}))
print(Counter(it["stratum"] for it in items))
print("items with two passages", sum(1 for it in items if it["passage_2"]), "with none", sum(1 for it in items if not it["passage_1"]))
