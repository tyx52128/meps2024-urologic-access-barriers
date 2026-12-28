# -*- coding: utf-8 -*-
import sys, io, csv, os
from docx import Document
from docx.oxml.ns import qn
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
A=r"<WORK_ROOT>\<AUDIT_DIR>"

# 1) marginal cell compare
def rd(p):
    with open(p, newline="", encoding="utf-8-sig") as f:
        return list(csv.reader(f))
a=rd(os.path.join(A,"v3_marginal.csv")); b=rd(os.path.join(A,"rerun_20261226","v3_marginal.csv"))
print("MARGINAL frozen:", a)
print("MARGINAL rerun :", b)
ok = a==b
if not ok:
    for ra,rb in zip(a,b):
        for x,y in zip(ra,rb):
            try:
                if abs(float(x)-float(y))>1e-7: print("DIFF",x,y)
            except:
                if x!=y: print("STRDIFF",repr(x),repr(y))
print("MARGINAL EXACT MATCH:", ok)

# 2) SMD sentence
MS=r"<MEPS_PROJECT_ROOT>\期刊\BMC Health Services Research\Manuscript.docx"
doc=Document(MS)
for p in doc.paragraphs:
    if "Standardized mean differences (SMDs)" in p.text:
        print("\nSMD SENTENCE OK:", p.text[p.text.find("Descriptive statistics"):p.text.find("Subgroup, interaction")][:430])
        break

# 3) Tables docx: body order + Table1 cells + notes
TB=r"<WORK_ROOT>\切口A English Tables (MEPS 2024, v3).docx"
d2=Document(TB)
print("\n===== BODY ELEMENT ORDER (first 24) =====")
body=d2.element.body
ti=0; pi=0
for ch in list(body.iterchildren())[:26]:
    tag=ch.tag.split('}')[1]
    if tag=='p':
        txt="".join(n.text or "" for n in ch.iter(qn('w:t')))
        print(f"  P: {txt[:95]!r}")
    elif tag=='tbl':
        print(f"  >>> TABLE object #{ti}")
        ti+=1
print("\n===== TABLE 0 ALL ROWS =====")
t0=d2.tables[0]
for ri,row in enumerate(t0.rows):
    print(ri, " | ".join(c.text.strip() for c in row.cells))
