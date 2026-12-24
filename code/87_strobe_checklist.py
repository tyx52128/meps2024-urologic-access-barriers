# -*- coding: utf-8 -*-
"""STROBE checklist supplementary document for the MEPS 2024 cross-sectional study."""
import os
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUTDIR = r"C:\Users\Administrator\Doubao\chats\2026-12-20\new-chat-1"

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

# Title
p = doc.add_paragraph(); p.paragraph_format.space_after = Pt(4)
r = p.add_run("STROBE Statement—Checklist of Items"); r.bold = True; r.font.size = Pt(12)
p2 = doc.add_paragraph(); p2.paragraph_format.space_after = Pt(8)
r2 = p2.add_run("Cross-sectional study: Social gradients in cost-related access barriers and out-of-pocket expenditure among adults with kidney stones or BPH, MEPS 2024.")
r2.font.size = Pt(10)

rows = [
    ("Item", "STROBE recommendation", "Location in manuscript"),
    ("1. Title and abstract",
     "(a) Indicate the study's design with a commonly used term in the title or the abstract; (b) provide in the abstract an informative and balanced summary of what was done and what was found.",
     "Title; Abstract (Background, Methods, Results, Conclusions)"),
    ("2. Background and rationale",
     "Explain the scientific background and rationale for the reported study.",
     "Background"),
    ("3. Objectives",
     "State specific objectives, including any prespecified hypotheses.",
     "Background, final paragraph (two linked questions)"),
    ("4. Study design",
     "Describe the study design, explaining how the design was reflected in the report.",
     "Methods; Abstract, Methods"),
    ("5. Setting and dates",
     "Describe the setting, locations, and relevant dates, including periods of recruitment, exposure, follow-up, and data collection.",
     "Methods, Data source (MEPS 2024: Full-Year Consolidated, Medical Conditions, and Condition–Event Link files)"),
    ("6. Eligibility and selection",
     "Give the eligibility criteria, and the sources and methods of selection of participants; describe methods of follow-up, if any.",
     "Methods, Study population"),
    ("7. Variables and outcomes",
     "Clearly define all outcomes, exposures, predictors, and other variables, if relevant.",
     "Methods, Outcomes; Methods, Covariates"),
    ("8. Data sources and measurement",
     "For each variable of interest, give sources of data and details of methods of assessment (measurement), including comparability of groups.",
     "Methods, Data source; Methods, Outcomes"),
    ("9. Bias",
     "Describe any efforts to address potential sources of bias.",
     "Discussion, Interpretation; Discussion, Strengths and limitations"),
    ("10. Study size",
     "Explain how the study size was arrived at.",
     "Methods, Statistical analysis (EPV reporting); Results, Sample and baseline characteristics"),
    ("11. Handling of quantitative variables",
     "Explain how quantitative variables were handled in the analyses, and whether and how continuous variables were categorized.",
     "Methods, Covariates; Methods, Statistical analysis"),
    ("12. Statistical methods",
     "Describe all statistical methods, including those used to control for confounding; explain how groups were compared; describe subgroup and interaction analyses; describe any other analyses, e.g., bootstrap.",
     "Methods, Statistical analysis"),
    ("13. Participants and flow",
     "Report the number of individuals at each stage of the study; describe participants at the start of the study in terms of eligibility and characteristics.",
     "Results, Sample and baseline characteristics; Figure 1"),
    ("14. Descriptive characteristics",
     "Give descriptive characteristics of study participants and information about exposures and potential confounders.",
     "Results, Sample and baseline characteristics; Table 1"),
    ("15. Outcome data and missingness",
     "Report the number of participants for whom each outcome was assessed, and report missing data.",
     "Results, Weighted proportions; Table S1 (Additional file 1)"),
    ("16. Main results",
     "Report main results with unadjusted estimates and, if applicable, adjusted estimates, with 95% confidence intervals; present categories of exposures and the reference group; report categories of exposures for predictors.",
     "Results, Individual-level social gradients; Results, Family-level results; Table 2; Table 3; Figure 3"),
    ("17. Other and subgroup analyses",
     "Report any other analyses performed, including subgroup and interaction analyses, specifying which were prespecified and which were exploratory.",
     "Results, Descriptive sensitivity analyses; Table S3 (Additional file 3)"),
    ("18. Key results",
     "Summarize key results with reference to study objectives.",
     "Discussion, Principal findings"),
    ("19. Limitations",
     "Discuss limitations, taking into account sources of potential bias or imprecision, and their likely direction and magnitude.",
     "Discussion, Strengths and limitations"),
    ("20. Interpretation",
     "Give a cautious overall interpretation of results, considering objectives, limitations, and consistency with other studies.",
     "Discussion, Interpretation"),
    ("21. Generalizability",
     "Discuss the generalizability (external validity) of the study results.",
     "Discussion, Strengths and limitations"),
    ("22. Funding",
     "Give the source of funding and the role of the funder, if any; describe the role of the sponsor.",
     "Declarations, Funding; Declarations, Authors' contributions"),
]

tbl = doc.add_table(rows=len(rows), cols=3)
tbl.alignment = WD_TABLE_ALIGNMENT.CENTER
tbl.autofit = True
widths = [Cm(3.2), Cm(8.6), Cm(5.2)]
for ri, rowvals in enumerate(rows):
    row = tbl.rows[ri]
    for ci, val in enumerate(rowvals):
        cell = row.cells[ci]
        cell.text = ""
        para = cell.paragraphs[0]
        para.paragraph_format.space_before = Pt(1); para.paragraph_format.space_after = Pt(1)
        run = para.add_run(val)
        run.font.name = "Times New Roman"; run.font.size = Pt(9.5)
        if ri == 0:
            run.bold = True
        tcPr = cell._tc.get_or_add_tcPr()
        old = tcPr.find(qn("w:tcBorders"))
        if old is not None: tcPr.remove(old)
        borders = OxmlElement("w:tcBorders")
        for edge in ("top", "left", "bottom", "right", "insideH", "insideV"):
            e = OxmlElement(f"w:{edge}"); e.set(qn("w:val"), "nil"); borders.append(e)
        tcPr.append(borders)
        if ri == 0:
            set_border(cell, "top", sz="12"); set_border(cell, "bottom", sz="6")
        if ri == len(rows) - 1:
            set_border(cell, "bottom", sz="12")

note = doc.add_paragraph(); note.paragraph_format.space_before = Pt(6)
nr = note.add_run("Checklist follows the Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement. Page numbers are to be confirmed against the final typeset PDF.")
nr.font.size = Pt(8.5); nr.italic = True

out_path = os.path.join(OUTDIR, "STROBE Checklist (MEPS 2024).docx")
doc.save(out_path)
print("SAVED", out_path)
