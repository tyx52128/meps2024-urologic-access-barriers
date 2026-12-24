# -*- coding: utf-8 -*-
"""
81 Rebuild English submission tables (scheme 2): crude OR + adjusted aOR dual columns.
Table 1 baseline/SMD; Table 2 individual; Table 3 family; Table 4 OOP; S1 missingness; S2 sensitivity.
Sources: locked_or_table_ind/fam.csv, en_balance_smd.csv, en_oop_detail.csv,
         en_missingness.csv, en_sensitivity.csv (frozen).
"""
import os, csv
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

AN = r"C:\Users\Administrator\Doubao\chats\2026-12-20\new-chat-1\analysis"
OUTDIR = r"C:\Users\Administrator\Doubao\chats\2026-12-20\new-chat-1"

def load(name):
    with open(os.path.join(AN, name), encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))

bal   = load("en_balance_smd.csv")
oop   = load("en_oop_detail.csv")
miss  = load("en_missingness.csv")
sens  = load("en_sensitivity.csv")
mutex = load("en_mutex_dist.csv")
ind   = load("locked_or_table_ind.csv")
fam   = load("locked_or_table_fam.csv")

doc = Document()
st = doc.styles["Normal"]
st.font.name = "Times New Roman"
st.font.size = Pt(10.5)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
for sec in doc.sections:
    sec.top_margin = Cm(2.0); sec.bottom_margin = Cm(2.0)
    sec.left_margin = Cm(2.0); sec.right_margin = Cm(2.0)

def set_border(cell, edge, sz="6", val="single"):
    tcPr = cell._tc.get_or_add_tcPr()
    borders = tcPr.find(qn("w:tcBorders"))
    if borders is None:
        borders = OxmlElement("w:tcBorders"); tcPr.append(borders)
    e = OxmlElement(f"w:{edge}")
    e.set(qn("w:val"), val); e.set(qn("w:sz"), sz); e.set(qn("w:space"), "0")
    e.set(qn("w:color"), "000000")
    borders.append(e)

def add_title(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(10); p.paragraph_format.space_after = Pt(4)
    r = p.add_run(text); r.bold = True; r.font.size = Pt(10.5)

def style_table(tbl, header_rows=1):
    tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
    tbl.autofit = True
    n_rows = len(tbl.rows)
    for ri, row in enumerate(tbl.rows):
        for cell in row.cells:
            for para in cell.paragraphs:
                para.paragraph_format.space_before = Pt(1)
                para.paragraph_format.space_after = Pt(1)
                for run in para.runs:
                    run.font.name = "Times New Roman"; run.font.size = Pt(9.5)
            tcPr = cell._tc.get_or_add_tcPr()
            old = tcPr.find(qn("w:tcBorders"))
            if old is not None: tcPr.remove(old)
            borders = OxmlElement("w:tcBorders")
            for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
                e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), "nil"); borders.append(e)
            tcPr.append(borders)
            if ri < header_rows:
                set_border(cell, "top", sz="12"); set_border(cell, "bottom", sz="6")
                for para in cell.paragraphs:
                    for run in para.runs: run.bold = True
            if ri == n_rows - 1:
                set_border(cell, "bottom", sz="12")

def fill_row(row, values, bold=False):
    for cell, v in zip(row.cells, values):
        cell.text = ""
        p = cell.paragraphs[0]; r = p.add_run(str(v))
        r.font.name = "Times New Roman"; r.font.size = Pt(9.5)
        if bold: r.bold = True

def note(text):
    p = doc.add_paragraph(); p.paragraph_format.space_before = Pt(3)
    r = p.add_run(text); r.font.size = Pt(8.5); r.italic = True

def fmt(x):
    if x is None or x == "" or x == "NA":
        return "—"
    try:
        f = float(x)
        return str(int(f)) if f == int(f) else f"{f:g}"
    except ValueError:
        return x

def fmt2(x):
    if x is None or x == "" or x == "NA":
        return "—"
    try:
        return f"{float(x):.2f}"
    except ValueError:
        return x

def fmt_p(x):
    if x is None or x == "" or x == "NA":
        return "—"
    try:
        f = float(x)
        return "<0.001" if f < 0.001 else f"{f:.3f}"
    except ValueError:
        return x

def ci(lo, hi):
    return f"{fmt2(lo)}–{fmt2(hi)}" if lo not in ("", None) else "—"

# ---------------- Table 1 ----------------
add_title("Table 1. Baseline characteristics and SMD by case status, MEPS 2024")
cols1 = ["Characteristic", "Category", "Cases (n=322)", "Controls (n=12529)", "SMD"]
tbl1 = doc.add_table(rows=1 + len(bal), cols=len(cols1))
fill_row(tbl1.rows[0], cols1, bold=True)
for i, r in enumerate(bal, start=1):
    fill_row(tbl1.rows[i], [r["variable"], r["category"], r["case_stat"], r["ctrl_stat"], r["smd"]])
style_table(tbl1)
note("Note: Counts are unweighted; proportions and means/SD are survey-weighted using PERWT24F. SMDs are computed "
     "from survey-weighted proportions, means, and SDs, comparing cases with controls. SMDs retain their sign to "
     "indicate the direction of the case–control difference; imbalance is judged by the absolute value, with "
     "|SMD| > 0.1 indicating a notable imbalance. No P values are reported. Cases are adults with kidney stones "
     "(GEN005) or benign prostatic hyperplasia (GEN012); adults with cancer (CANCERDX=1) were excluded.")

# ---------------- Table 2 individual ----------------
add_title("Table 2. Individual-level hardship and access outcomes: case vs control, MEPS 2024")
cols2 = ["Outcome", "Cases, n (%)", "Controls, n (%)", "Crude OR (95% CI)", "Adjusted aOR (95% CI)", "p", "EPV"]
tbl2 = doc.add_table(rows=1 + len(ind), cols=len(cols2))
fill_row(tbl2.rows[0], cols2, bold=True)
for i, r in enumerate(ind, start=1):
    out_lab = r["outcome"] + ("†" if r["outcome"] == "Could not afford medical care" else "")
    fill_row(tbl2.rows[i], [
        out_lab,
        f"{fmt(r['case_pos'])} ({r['case_pct']}%)",
        f"{fmt(r['ctrl_pos'])} ({r['ctrl_pct']}%)",
        f"{fmt2(r['crude_or'])} ({ci(r['crude_lo'], r['crude_hi'])})",
        f"{fmt2(r['adj_or'])} ({ci(r['adj_lo'], r['adj_hi'])})",
        fmt_p(r["p_case"]), fmt(r["epv"])])
style_table(tbl2)
note("Note: Models are survey-weighted with PERWT24F, with PSU-cluster robust standard errors (VARPSU, strata VARSTR), "
     "fit by survey-weighted logistic regression. Covariates in the adjusted model: age, sex, race/ethnicity, "
     "insurance category (private/public/uninsured), poverty category, and chronic-condition count. "
     "The composite any-access-barrier outcome (primary) is positive if any of delayed medical care, "
     "could not afford medical care, delayed prescription medicines, or could not afford medicines is positive. "
     "EPV = events per variable (total positive events / model coefficients, including the exposure, excluding intercept). "
     "Observational associations are reported as 'associated with'; no causal or risk-inference wording is used. "
     "† Sparse outcome (four case events); the estimate is unstable with a very wide CI and should not be read as a "
     "protective effect.")

# ---------------- Table 3 family ----------------
add_title("Table 3. Family-level hardship and access outcomes: case vs control, MEPS 2024")
cols3 = ["Outcome", "Case families, n (%)", "Control families, n (%)", "Crude OR (95% CI)", "Adjusted aOR (95% CI)", "p", "EPV"]
tbl3 = doc.add_table(rows=1 + len(fam), cols=len(cols3))
fill_row(tbl3.rows[0], cols3, bold=True)
for i, r in enumerate(fam, start=1):
    out_lab = r["outcome"] + ("†" if r["outcome"].startswith("Unable to pay bills") else "")
    fill_row(tbl3.rows[i], [
        out_lab,
        f"{fmt(r['case_pos'])} ({r['case_pct']}%)",
        f"{fmt(r['ctrl_pos'])} ({r['ctrl_pct']}%)",
        f"{fmt2(r['crude_or'])} ({ci(r['crude_lo'], r['crude_hi'])})",
        f"{fmt2(r['adj_or'])} ({ci(r['adj_lo'], r['adj_hi'])})",
        fmt_p(r["p_case"]), fmt(r["epv"])])
style_table(tbl3)
note("Note: Family-level models are survey-weighted with FAMWT24F, PSU-cluster robust standard errors (VARPSU, strata VARSTR). "
     "Covariates in the adjusted model: reference-person age, proportion of female members, poverty category, "
     "family insurance category, and family size. Difficulty paying bills is the primary family outcome; "
     "unable to pay bills is supplementary. † Sparse outcome (six case families); the estimate is unstable "
     "with a very wide CI and should not be read as a protective effect.")

# ---------------- Table 4 OOP ----------------
add_title("Table 4. Personal and family out-of-pocket expenditure (USD), MEPS 2024")
cols4 = ["Layer", "n", "Median", "Q1", "Q3", "Weighted mean", "Zero OOP %",
         "Rx self-pay median (positive)", "Burden ratio median"]
tbl4 = doc.add_table(rows=1 + len(oop), cols=len(cols4))
fill_row(tbl4.rows[0], cols4, bold=True)
for i, r in enumerate(oop, start=1):
    vals = [r["layer"], fmt(r["n"]), fmt(r["median"]), fmt(r["q1"]), fmt(r["q3"]),
            fmt(r["weighted_mean"]), r["zero_pct"], fmt(r["rx_selfpay_median_pos"]), r["burden_ratio_median"]]
    fill_row(tbl4.rows[i], vals)
style_table(tbl4)
note("Note: Personal OOP = TOTSLF24; family OOP = summed member TOTSLF24 within the family. Median, Q1, Q3, and weighted mean are "
     "calculated over the full sample, including respondents with zero OOP; zero OOP % is the weighted share reporting no spending. "
     "Rx self-pay median is conditional on a positive Rx self-payment. Burden ratio = self-pay expenditure / family income "
     "(FAMINC24); the median is reported because the ratio is right-skewed. Weighted statistics use PERWT24F (personal) or FAMWT24F (family).")

# ---------------- S1 missingness ----------------
add_title("Table S1. Missingness of outcomes and covariates, MEPS 2024")
colsS1 = ["Variable", "Total N", "Valid N", "Missing N", "Missing %"]
tblS1 = doc.add_table(rows=1 + len(miss), cols=len(colsS1))
fill_row(tblS1.rows[0], colsS1, bold=True)
for i, r in enumerate(miss, start=1):
    fill_row(tblS1.rows[i], [r["variable"], fmt(r["n_total"]), fmt(r["n_valid"]),
                             fmt(r["n_missing"]), r["pct_missing"]])
style_table(tblS1)
note("Note: Reserved MEPS codes (-1, -2, -7, -8, -10, -15) are treated as missing. Complete-case analysis was used; no imputation was performed. "
     "Education, marital status, region, and employment status are reported as baseline descriptors only and were not included in the adjusted models.")

# ---------------- S2 mutual-exclusive joint distribution ----------------
add_title("Table S2. Mutual-exclusive joint distribution of care and medication barriers, MEPS 2024")
cats = ["Both", "Care only", "Medication only", "Neither"]
cat_label = {"Both": "Both care and medication barrier",
             "Care only": "Care barrier only",
             "Medication only": "Medication barrier only",
             "Neither": "Neither barrier"}
def mrow(layer, cat):
    r = next(x for x in mutex if x["layer"] == layer and x["category"] == cat)
    return f"{fmt(r['n'])} ({float(r['weighted_pct']):.2f}%)"
colsS3 = ["Joint category", "All n (%)", "Cases n (%)", "Controls n (%)"]
tblS3 = doc.add_table(rows=1 + len(cats), cols=len(colsS3))
fill_row(tblS3.rows[0], colsS3, bold=True)
for i, c in enumerate(cats, start=1):
    fill_row(tblS3.rows[i], [cat_label[c], mrow("All", c), mrow("Cases", c), mrow("Controls", c)])
style_table(tblS3)
note("Note: Care barrier = delayed medical care or inability to afford medical care; medication barrier = delayed prescription medicines "
     "or inability to afford medicines. Categories are mutually exclusive and exhaustive among respondents with at least one non-missing "
     "component. Counts are unweighted; percentages are survey-weighted using PERWT24F. The composite any-access-barrier outcome comprises "
     "the first three categories.")

# ---------------- S3 sensitivity ----------------
add_title("Table S3. Descriptive sensitivity by subgroup, MEPS 2024")
colsS2 = ["Group", "Outcome", "n", "Positive", "Weighted %"]
tblS2 = doc.add_table(rows=1 + len(sens), cols=len(colsS2))
fill_row(tblS2.rows[0], colsS2, bold=True)
for i, r in enumerate(sens, start=1):
    fill_row(tblS2.rows[i], [r["group"], r["outcome"], fmt(r["n"]), fmt(r["positive"]), r["weighted_pct"]])
style_table(tblS2)
note("Note: Weighted proportions use PERWT24F. The overlap group (both stone and BPH) contains 3 adults and is descriptive only.")

out_path = os.path.join(OUTDIR, "tables (MEPS 2024, locked).docx")
doc.save(out_path)
print("SAVED", out_path)

