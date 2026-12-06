#!/usr/bin/env python3
"""Score the blinded human check of the full-text recode. Rules fixed before any form was filled (6 December 2026):

1. Unit: the 60 items (study, dimension) in item_key.csv. The example row (EX) is ignored.
2. Confirmation: an item is confirmed by a coder when column H is "Yes". "Unclear" and blanks count as not confirmed in the main
   analysis and are reported separately; a sensitivity analysis drops them.
3. Reported per coder, for both coders together (both Yes), and for the adjudicated answer once disagreements are settled:
   the share confirmed in each stratum, with Wilson 95% CIs: S1 privacy, S2 dependency, S3 a dimension of a study that only the
   full text counted, S4 human oversight (both models, GPT-6.1 Sol only), S5 a dimension listed by one model only.
4. Agreement between the two coders on H (Yes against not Yes): percent agreement and Cohen kappa.
5. For S1 and S2 (and any confirmed item), the kind of measurement (column I) against the LLM reader's category
   (system_test, user_outcome_measured, user_reported_concern_or_experience; not_a_measurement against H not Yes): percent agreement
   and Cohen kappa per coder and for the adjudicated answer.
6. Every result goes into the paper whatever its direction, as a check of a sample of quoted passages, not of full-text coding as a
   whole. The coders saw no model name, first-pass code, stratum or reader category.

Usage (each form may be the .xlsx or the .docx version; the Word form's tick boxes are read):
  python score_fulltext_check.py --a CODER_A_filled.docx --b CODER_B_filled.docx [--adjudicated Adjudication_filled.docx or .csv]
Writes score_results.txt and adjudication_list.csv (items where the coders differ on H or, when both say Yes, on I; no model codes).
Needs openpyxl, and python-docx for Word forms.
"""
import argparse, csv, math, os
from collections import Counter
from openpyxl import load_workbook

HERE = os.path.dirname(os.path.abspath(__file__))
z = 1.959963985
CAT = {"system_test": "System test", "user_outcome_measured": "User outcome measured",
       "user_reported_concern_or_experience": "Reported concerns or experiences", "not_a_measurement": "NOT MEASURED"}


def wilson(x, n):
    if n == 0:
        return float("nan"), float("nan")
    p = x / n; d = 1 + z * z / n; c = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return 100 * (c - h), 100 * (c + h)


def kappa(a, b):
    n = len(a)
    if n == 0:
        return float("nan"), float("nan")
    po = sum(x == y for x, y in zip(a, b)) / n
    ca, cb = Counter(a), Counter(b)
    pe = sum(ca[k] * cb[k] for k in set(a) | set(b)) / (n * n)
    return 100 * po, (po - pe) / (1 - pe) if pe < 1 else float("nan")


H_OPTS = ["Yes", "No", "Unclear"]
I_OPTS = ["System test", "User outcome measured", "Reported concerns or experiences", "Other"]
J_OPTS = ["Yes", "No"]
MULTI = []


def read_docx_form(path):
    """Word form (build_fulltext_check_docx.py): a box counts as ticked when its check box is checked, or when the cell text has
    a tick mark (☒, ☑, ✓, ✔, ■, X or x) just before the option, as when a coder deleted a box and typed X. More than one ticked
    option in H, I or J is returned as "MULTIPLE" (H then does not count as Yes) and listed."""
    import re
    from docx import Document
    from docx.oxml.ns import qn
    W14 = "{http://schemas.microsoft.com/office/word/2010/wordml}"
    doc = Document(path)
    tagged = {}
    for sdt in doc.element.body.iter(qn("w:sdt")):
        pr = sdt.find(qn("w:sdtPr"))
        tag = pr.find(qn("w:tag")) if pr is not None else None
        if tag is None or tag.get(qn("w:val"), "").count("|") != 2:
            continue
        cb = pr.find(W14 + "checkbox")
        chk = cb.find(W14 + "checked") if cb is not None else None
        val = chk.get(W14 + "val") if chk is not None else "0"
        text = "".join(t.text or "" for t in sdt.iter(qn("w:t")))
        tagged[tag.get(qn("w:val"))] = val in ("1", "true") or any(m in text for m in "☒☑✓✔■")

    def pick(item, col, opts, cell_text):
        got = {o for o in opts if tagged.get("%s|%s|%s" % (item, col, o))}
        for o in opts:
            pat = r"(?:^|[\s ])[☒☑✓✔■Xx][\s ]*" + r"[\s ]+".join(map(re.escape, o.split())) + r"(?![A-Za-z])"
            if re.search(pat, cell_text):
                got.add(o)
        if len(got) > 1:
            MULTI.append("%s %s (%s)" % (item, col, ", ".join(sorted(got))))
            return "MULTIPLE"
        return got.pop() if got else ""

    out = {}
    for t in doc.tables:
        m = re.match(r"Item\s+(H\d\d)\b", t.rows[0].cells[0].text.strip())
        if not m:
            continue
        item = m.group(1)
        rows = {r.cells[0].text.strip()[:2]: r.cells[1].text for r in t.rows[1:]}
        out[item] = {"H": pick(item, "H", H_OPTS, rows.get("H.", "")), "I": pick(item, "I", I_OPTS, rows.get("I.", "")),
                     "J": pick(item, "J", J_OPTS, rows.get("J.", "")), "K": rows.get("K.", "").strip()}
    return out


def read_adjudication_docx(path):
    """Adjudication form (build_adjudication_docx.py): tick boxes tagged ADJ|<item>|H|<answer> and ADJ|<item>|I|<answer>."""
    from docx import Document
    from docx.oxml.ns import qn
    W14 = "{http://schemas.microsoft.com/office/word/2010/wordml}"
    doc = Document(path)
    got = {}
    for sdt in doc.element.body.iter(qn("w:sdt")):
        pr = sdt.find(qn("w:sdtPr"))
        tag = pr.find(qn("w:tag")) if pr is not None else None
        if tag is None or not tag.get(qn("w:val"), "").startswith("ADJ|"):
            continue
        _, item, col, opt = tag.get(qn("w:val")).split("|")
        cb = pr.find(W14 + "checkbox")
        chk = cb.find(W14 + "checked") if cb is not None else None
        text = "".join(t.text or "" for t in sdt.iter(qn("w:t")))
        if (chk is not None and chk.get(W14 + "val") in ("1", "true")) or any(m in text for m in "☒☑✓✔■"):
            got.setdefault(item, {}).setdefault(col, []).append(opt)
    out = {}
    for item, d in got.items():
        h, i = d.get("H", []), d.get("I", [])
        if len(h) != 1 or len(i) > 1:
            raise SystemExit("adjudication form: item %s needs exactly one agreed H and at most one agreed I" % item)
        out[item] = {"H": h[0], "I": i[0] if i and h[0] == "Yes" else ""}
    return out


def read_form(path):
    if path.lower().endswith(".docx"):
        return read_docx_form(path)
    ws = load_workbook(path, data_only=True)["Items"]
    out = {}
    for r in range(7, ws.max_row + 1):
        item = ws.cell(row=r, column=1).value
        if not item or item == "EX":
            continue
        g = lambda c: (ws.cell(row=r, column=c).value or "").strip() if isinstance(ws.cell(row=r, column=c).value, str) else (ws.cell(row=r, column=c).value or "")
        out[item] = {"H": g(8), "I": g(9), "J": g(10), "K": g(11)}
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--a", required=True); ap.add_argument("--b", required=True); ap.add_argument("--adjudicated")
    ap.add_argument("--key", default=os.path.join(HERE, "item_key.csv"))
    x = ap.parse_args()
    key = list(csv.DictReader(open(x.key, encoding="utf-8")))
    A, Bf = read_form(x.a), read_form(x.b)
    missing = [k["item"] for k in key if not A.get(k["item"], {}).get("H") or not Bf.get(k["item"], {}).get("H")]
    adj = {}
    if x.adjudicated:
        # The adjudicated answer of an item is the coders' common answer where they agreed (on H, and on I when both said Yes),
        # and the settled answer from the adjudication file where they differed. (Fix of 6 Dec 2026, made before any
        # adjudication was filled: the first version used only the settled items, which would have counted every item the
        # coders agreed on as not confirmed.)
        settled = {}
        if x.adjudicated.lower().endswith(".docx"):
            settled = read_adjudication_docx(x.adjudicated)
        else:
            for r in csv.DictReader(open(x.adjudicated, encoding="utf-8-sig")):
                settled[r["item"]] = {"H": r["agreed_H"].strip(), "I": r["agreed_I"].strip()}
        for k in key:
            it = k["item"]
            a_, b_ = A.get(it, {}), Bf.get(it, {})
            if it in settled:
                adj[it] = settled[it]
            elif a_.get("H") == b_.get("H") and (a_.get("H") != "Yes" or a_.get("I") == b_.get("I")):
                adj[it] = {"H": a_.get("H"), "I": a_.get("I") if a_.get("H") == "Yes" else ""}
        unsettled = [k["item"] for k in key if k["item"] not in adj]
        if unsettled:
            raise SystemExit("adjudication file has no agreed answer for: %s" % ", ".join(unsettled))
    lines = []
    P = lines.append
    P("Blinded human check of the full-text recode: 60 items")
    P("items without an answer in column H: A %d, B %d (%s)" % (sum(1 for k in key if not A.get(k["item"], {}).get("H")),
                                                                 sum(1 for k in key if not Bf.get(k["item"], {}).get("H")), ", ".join(missing[:20])))
    if MULTI:
        P("more than one box ticked (counted as not confirmed; settle at adjudication): %s" % "; ".join(MULTI))
    P("answers in H: coder A %s | coder B %s" % (dict(Counter(A[k["item"]]["H"] for k in key if k["item"] in A)), dict(Counter(Bf[k["item"]]["H"] for k in key if k["item"] in Bf))))

    def conf(src, it):
        return src.get(it, {}).get("H") == "Yes"
    refs = [("coder A", lambda it: conf(A, it)), ("coder B", lambda it: conf(Bf, it)), ("both coders", lambda it: conf(A, it) and conf(Bf, it))]
    if adj:
        refs.append(("adjudicated", lambda it: adj.get(it, {}).get("H") == "Yes"))
    groups = [("S1 privacy (both models)", lambda k: k["stratum"].startswith("S1")),
              ("  S1 reader: system test", lambda k: k["stratum"] == "S1_system_test"),
              ("  S1 reader: reported concern", lambda k: k["stratum"] == "S1_user_reported_concern_or_experience"),
              ("S2 dependency (both models)", lambda k: k["stratum"].startswith("S2")),
              ("S3 dimension of a newly counted study", lambda k: k["stratum"].startswith("S3")),
              ("S4 oversight, both models", lambda k: k["stratum"] == "S4_oversight_both"),
              ("S4 oversight, GPT-6.1 Sol only", lambda k: k["stratum"] == "S4_oversight_gpt_only"),
              ("S5 dimension listed by one model only", lambda k: k["stratum"].startswith("S5")),
              ("All items listed by both models (S1-S3, S4 both)", lambda k: k["gpt"] == "1" and k["gemini"] == "1"),
              ("All 60 items", lambda k: True)]
    P("\n1. Share of items confirmed (column H = Yes), Wilson 95% CI")
    for gl, gf in groups:
        ks = [k for k in key if gf(k)]
        row = []
        for rl, rf in refs:
            c = sum(rf(k["item"]) for k in ks); lo, hi = wilson(c, len(ks))
            row.append("%s %d/%d (%.0f%%, %.0f-%.0f)" % (rl, c, len(ks), 100 * c / len(ks) if ks else 0, lo, hi))
        P("  %-46s %s" % (gl, " | ".join(row)))
    P("\n   sensitivity: items marked Unclear by a coder left out")
    for rl, src in [("coder A", A), ("coder B", Bf)]:
        ks = [k for k in key if src.get(k["item"], {}).get("H") in ("Yes", "No")]
        c = sum(src[k["item"]]["H"] == "Yes" for k in ks)
        P("  %-10s %d/%d confirmed (%.0f%%)" % (rl, c, len(ks), 100 * c / len(ks) if ks else 0))

    P("\n2. Agreement between the coders on H (Yes against not Yes)")
    a = [conf(A, k["item"]) for k in key]; b = [conf(Bf, k["item"]) for k in key]
    pa, kp = kappa(a, b)
    P("  %.0f%% agreement, kappa %.2f (n=%d)" % (pa, kp, len(key)))

    P("\n3. Kind of measurement against the LLM reader's category (S1 and S2)")
    for rl, src in [("coder A", A), ("coder B", Bf)] + ([("adjudicated", adj)] if adj else []):
        h, r = [], []
        for k in key:
            if not k["reader_category"]:
                continue
            ans = src.get(k["item"], {})
            h.append(ans.get("I") if ans.get("H") == "Yes" else "NOT MEASURED")
            r.append(CAT[k["reader_category"]])
        pa, kp = kappa(h, r)
        P("  %-12s %.0f%% agreement, kappa %.2f (n=%d) | human: %s" % (rl, pa, kp, len(h), dict(Counter(h))))
    P("  reader: %s" % dict(Counter(CAT[k["reader_category"]] for k in key if k["reader_category"])))

    rows = []
    for k in key:
        ha, hb = A.get(k["item"], {}), Bf.get(k["item"], {})
        if ha.get("H") != hb.get("H") or (ha.get("H") == "Yes" and ha.get("I") != hb.get("I")):
            rows.append({"item": k["item"], "title": k["title"], "dimension": k["dim"], "A_H": ha.get("H"), "A_I": ha.get("I"), "A_note": ha.get("K"),
                         "B_H": hb.get("H"), "B_I": hb.get("I"), "B_note": hb.get("K"), "agreed_H": "", "agreed_I": ""})
    with open(os.path.join(HERE, "adjudication_list.csv"), "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["item", "title", "dimension", "A_H", "A_I", "A_note", "B_H", "B_I", "B_note", "agreed_H", "agreed_I"])
        w.writeheader(); w.writerows(rows)
    P("\nitems for adjudication (coders differ): %d -> adjudication_list.csv (no model codes)" % len(rows))
    txt = "\n".join(lines)
    print(txt)
    open(os.path.join(HERE, "score_results.txt"), "w", encoding="utf-8").write(txt + "\n")


if __name__ == "__main__":
    main()
