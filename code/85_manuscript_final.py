# -*- coding: utf-8 -*-
"""
82 BMC Health Services Research manuscript (scheme 2, locked values).
All numbers reconcile to frozen CSVs in analysis/. Observational wording only; no causal inference.
"""
import os
import re
from docx import Document
from docx.shared import Pt, Cm
from docx.enum.text import WD_LINE_SPACING
from docx.oxml.ns import qn
from docx.oxml import OxmlElement

OUTDIR = r"C:\Users\Administrator\Doubao\chats\2026-12-20\new-chat-1"

doc = Document()
st = doc.styles["Normal"]
st.font.name = "Times New Roman"
st.font.size = Pt(11)
st.element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")
for sec in doc.sections:
    sec.top_margin = Cm(2.5); sec.bottom_margin = Cm(2.5)
    sec.left_margin = Cm(2.5); sec.right_margin = Cm(2.5)
    # page number in footer
    fp = sec.footer.paragraphs[0]
    fr = fp.add_run()
    fc1 = OxmlElement("w:fldChar"); fc1.set(qn("w:fldCharType"), "begin")
    it = OxmlElement("w:instrText"); it.set(qn("xml:space"), "preserve"); it.text = "PAGE"
    fc2 = OxmlElement("w:fldChar"); fc2.set(qn("w:fldCharType"), "end")
    fr._r.append(fc1); fr._r.append(it); fr._r.append(fc2)
    # Continuous line numbering disabled: the submission manuscript is double-spaced;
    # line numbers are not carried in the Word file to avoid duplication if the
    # journal system adds its own line numbering at the proof stage. Page numbers
    # in the footer remain enabled via the PAGE field above.

def _fmt(run, size=11, bold=False, italic=False):
    run.font.name = "Times New Roman"
    run.font.size = Pt(size)
    run.bold = bold
    run.italic = italic
    run._element.rPr.rFonts.set(qn("w:eastAsia"), "Times New Roman")

def title(text):
    p = doc.add_paragraph(); p.alignment = 1
    p.paragraph_format.space_after = Pt(10)
    _fmt(p.add_run(text), size=14, bold=True)

def heading(text):
    p = doc.add_paragraph()
    p.paragraph_format.space_before = Pt(12); p.paragraph_format.space_after = Pt(4)
    _fmt(p.add_run(text), size=12, bold=True)

def para(text, bold_lead=None, italic=False):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE
    p.paragraph_format.space_after = Pt(6)
    if bold_lead:
        _fmt(p.add_run(remap(bold_lead)), bold=True)
    _fmt(p.add_run(remap(text)), italic=italic)
    return p

def ref(text):
    p = doc.add_paragraph()
    p.paragraph_format.line_spacing_rule = WD_LINE_SPACING.DOUBLE
    p.paragraph_format.space_after = Pt(4)
    _fmt(p.add_run(text), size=10)

# Vancouver numbering: remap old reference numbers to first-appearance order.
CITE_MAP = {9: 1, 10: 2, 11: 3, 2: 4, 6: 5, 15: 6, 1: 7, 3: 8, 14: 9,
            18: 10, 16: 11, 19: 12, 17: 13, 8: 14, 20: 15, 4: 16, 5: 17,
            21: 18, 12: 19, 13: 20, 7: 22, 22: 21}

def remap(text):
    def repl(m):
        nums = [x.strip() for x in m.group(1).split(",") if x.strip()]
        new = [str(CITE_MAP[int(n)]) for n in nums]
        return "[" + ",".join(new) + "]"
    return re.sub(r"\[([0-9,\s]+)\]", repl, text)

# ============================== TITLE ==============================
title("Social gradients in cost-related access barriers and out-of-pocket expenditure among "
      "adults with kidney stones or benign prostatic hyperplasia: a cross-sectional analysis of "
      "MEPS 2024")

# ---------------- AUTHOR BLOCK ----------------
def _author_line(text, center=True, size=11, italic=False):
    p = doc.add_paragraph()
    p.alignment = 1 if center else 0
    p.paragraph_format.space_after = Pt(4)
    _fmt(p.add_run(text), size=size, italic=italic)
    return p

_author_line("Huan Liao 1 MMed, Yaxiong Tang 1* MMed, Cheng Ren 1 MMed")
_author_line("1 Department of Urology, The First People's Hospital of Neijiang, Neijiang, "
             "Sichuan Province 641000, China", size=10)
_author_line("* Corresponding author: Yaxiong Tang, Department of Urology, The First People's "
             "Hospital of Neijiang, Sichuan 641000, China. Email: 22974530@qq.com. "
             "ORCID: 0009-0000-4374-9642.", size=10)
_author_line("ORCID: Huan Liao 0009-0000-6613-8369; Cheng Ren "
             "0009-0008-2479-2432; Yaxiong Tang 0009-0000-4374-9642.", size=10)

# ============================== ABSTRACT ==============================
heading("Abstract")

para("Adults with common benign urologic conditions may require repeated care and sustained "
     "spending, yet nationally representative U.S. estimates of their financial hardship and "
     "cost-related barriers are limited. This study examined whether a recorded kidney stone "
     "or BPH diagnosis was associated with such barriers "
     "after adjustment, and characterized the associated insurance, income, and morbidity "
     "gradients.",
     bold_lead="Background. ")

para("Cross-sectional analysis of the 2024 Medical Expenditure Panel Survey (MEPS). Adults aged "
     "18 years or older with a positive personal weight were cases if they had a kidney stone "
     "(GEN005) or BPH (GEN012) and no recorded cancer; controls had neither condition. "
     "Survey-weighted logistic regression estimated crude odds ratios (OR) and adjusted ORs "
     "(aOR) with 95% confidence intervals (CI), accounting for the stratified, clustered "
     "design.",
     bold_lead="Methods. ")

para("The sample comprised 12851 individuals (322 cases, weighted 4800257; 12529 "
     "controls, weighted 229102899) and 8358 families (301 case families; 8057 control "
     "families). After adjustment, case status was not associated with the composite barrier "
     "(aOR 0.90, 95% CI 0.57–1.42; p = 0.647), and all individual adjusted CIs spanned 1. "
     "In the composite outcome, uninsured respondents had higher odds than the privately "
     "insured (aOR 2.82, 95% CI 2.14–3.73), and high-income respondents had lower odds than "
     "those in poverty (aOR 0.52, 95% CI 0.39–0.69); female sex, more chronic conditions, and "
     "younger age were also associated with the barrier. On the adjusted standardized "
     "probability scale, the barrier was present in 23.32% of uninsured versus 10.19% of privately "
     "insured respondents (absolute difference 13.13 percentage points, bootstrap 95% CI "
     "9.73–15.67). Family case status was not associated "
     "with difficulty paying bills (aOR 0.81, 95% CI 0.43–1.52; p = 0.503).",
     bold_lead="Results. ")

para("After adjustment for social and clinical factors, case status for kidney stones or "
     "BPH was not independently associated with financial hardship or cost-related barriers. "
     "Barriers followed insurance, income, morbidity, sex, and age gradients that remained "
     "associated after adjustment for disease status. Targeting financial vulnerability may therefore rest "
     "on socioeconomic position rather than a urologic diagnosis.",
     bold_lead="Conclusions. ")

para("Healthcare access; Cost-related barrier; Out-of-pocket expenditure; Urologic diseases; "
     "Cross-sectional study; Social determinants of health.",
     bold_lead="Keywords. ")

# ============================== BACKGROUND ==============================
heading("Background")

para("Kidney stones and benign prostatic hyperplasia are among the most common benign urologic "
     "conditions in adults; in the United States, each condition generates substantial inpatient, "
     "outpatient, and prescription spending [9,10,11]. Both may involve repeated outpatient "
     "visits, diagnostic testing, medication, and procedural treatment, and can contribute to "
     "sustained out-of-pocket (OOP) spending. Prior MEPS-based work has recorded differences in "
     "healthcare expenditures and utilization across common benign urologic conditions [2], and "
     "financial toxicity has been reported in self-reported samples of men with lower urinary "
     "tract symptoms [6] and of adults with kidney stone disease [15]. Whether adults living "
     "with these conditions carry a disproportionate "
     "burden of financial hardship or forego necessary care because of cost is not well "
     "established in nationally representative U.S. data.")

para("In MEPS-based studies of other chronic conditions, insurance status and household income "
     "have been associated with delays in care and inability to obtain necessary care, "
     "illustrating that cost-related barriers follow social gradients within defined disease "
     "populations [1]. MEPS has also been used to examine healthcare expenditures and "
     "utilization among adults with common benign urologic conditions, with differences "
     "documented by race [2]. A separate MEPS analysis of the post-Affordable Care Act period "
     "reported a decline in affordability-related barriers alongside a rise in coverage-related "
     "barriers, with the income gradient in access flattening over time [3]. Whether these "
     "insurance and income gradients persist after accounting for urologic case status—and "
     "whether they are specific to the urologic diagnosis—remains unexamined in nationally "
     "representative U.S. data, motivating the present analysis.")

para("The present study addressed two linked questions. First, after adjustment for age, sex, "
     "race/ethnicity, insurance, poverty, and chronic morbidity, was case status for "
     "kidney stones or BPH independently associated with financial hardship or cost-related access "
     "barriers? Second, which insurance, income, morbidity, sex, and age gradients were present "
     "in these outcomes, and did they persist after adjustment for disease status? The analysis "
     "is observational and reports associations only; it does not estimate causal effects.")

# ============================== METHODS ==============================
heading("Methods")

para("Data source", bold_lead=None)
para("This cross-sectional secondary analysis used the 2024 Medical Expenditure Panel Survey "
     "(MEPS), a nationally representative household survey of the U.S. non-institutionalized "
     "civilian population, maintained by the Agency for Healthcare Research and Quality "
     "(AHRQ). Data were drawn from "
     "the Full-Year Consolidated file (HC-256), the Medical Conditions file (HC-255), and the "
     "Condition–Event Link file (HC-254I). MEPS collects survey weights, strata (VARSTR), and "
     "primary sampling units (VARPSU) to support estimation that accounts for the complex survey "
     "design [14]; this was the most recent available methodology report at the time of analysis. The dataset is publicly available and de-identified; this secondary analysis does "
     "not contact participants or access identifiable information.")

para("Study population", bold_lead=None)
para("Adults aged 18 years or older with a positive personal weight (PERWT24F > 0) were "
     "eligible. Cases were adults with a recorded kidney stone (GEN005) or BPH (GEN012), "
     "verified through the condition–event link; adults with a recorded cancer "
     "(CANCERDX = 1) were excluded. Controls had neither kidney stones nor BPH and no recorded "
     "cancer. Family-level analysis aggregated eligible individuals within families using the "
     "family identifier and FAMWT24F. Urinary tract infection records (GEN004) comprised 10.4% "
     "N30 (cystitis) and 89.6% N39 (three-digit codes not separable into N39.0/N39.3/N39.4), "
     "with no upper-tract codes; the category could not be reliably separated and was retained "
     "only as supplementary description.")

para("Outcomes", bold_lead=None)
para("Financial hardship outcomes were difficulty paying bills (PROBPY42), bills paid in "
     "installments (CRFMPY42), medical debt (MEDDEBT42, positive for any reported debt), and "
     "unable to pay bills at the family level (PYUNBL42_fam). Cost-related access barriers were "
     "delayed medical care (DLAYCA42), inability to afford medical care (AFRDCA42), delayed "
     "prescription medicines (DLAYPM42), and inability to afford medicines (AFRDPM42). For "
     "binary MEPS items, a response of 1 (yes) was counted as positive and 2 (no) as negative; "
     "reserved codes (-1, -2, -7, -8, -10, -15) were treated as missing. The composite "
     "any-access-barrier outcome (primary individual outcome) was positive if any of the four "
     "access-barrier items was positive, provided at least one component was non-missing. "
     "Personal OOP expenditure was TOTSLF24; family OOP was the sum of member TOTSLF24 within "
     "the family. Medical financial hardship has previously been characterized into material "
     "(e.g., unpaid bills, medical debt), psychological, and behavioral coping domains [18]. "
     "Out-of-pocket spending reflects an objective direct medical payment, whereas "
     "bill difficulty, installment billing, medical debt, and foregone care are self-reported "
     "subjective measures; the objective and subjective domains distinguished in prior "
     "financial-toxicity frameworks were retained separately [16], and validated "
     "patient-reported instruments such as the COmprehensive Score for financial Toxicity "
     "(COST) have been developed for the subjective dimension [19]. The recorded self-pay "
     "measure captures direct medical out-of-pocket payments and does not include nonmedical or "
     "indirect costs such as transportation or lost productivity [17].")

para("Covariates", bold_lead=None)
para("Covariates were organized around the predisposing, enabling, and need dimensions of the "
     "behavioral model of healthcare use [8], covering demographic, socioeconomic, and clinical "
     "dimensions recognized as determinants of healthcare access in prior MEPS-based studies. "
     "Individual-level adjusted models included age (continuous), sex, race/ethnicity, "
     "insurance category (private, public, uninsured), poverty category (five levels), and "
     "chronic-condition count. Insurance was derived from INSURC24: private (codes 1, 5), "
     "public (codes 2, 4, 6), and uninsured (codes 3, 7, 8). The chronic-condition count summed "
     "thirteen reported diagnosis segments (hypertension, coronary heart disease, angina, "
     "heart attack, other heart disease, stroke, emphysema, high cholesterol, diabetes, "
     "arthritis, asthma, chronic bronchitis, joint pain), excluded cancer, and did not include "
     "stone or BPH codes. Family-level adjusted models included reference-person age, proportion "
     "of female members, poverty category, family insurance category, and family size.")

para("Statistical analysis", bold_lead=None)
para("We used the 2024 cross-section rather than a pooled multi-year sample because the "
     "primary aim was to characterize contemporary gradients in the most recent available data; "
     "pooling across years would conflate secular trends in insurance composition and access "
     "barriers, the subject of prior multi-year MEPS analyses [3], with the cross-sectional "
     "gradients that are the focus here, and would require "
     "cross-year variance-linking adjustments beyond the scope of this descriptive analysis.")
para("Because each hardship and access outcome was binary, survey-weighted logistic regression "
     "was fitted to estimate odds ratios (ORs) with 95% confidence intervals (CIs), using the "
     "MEPS design (ids = VARPSU, strata = VARSTR, weights = PERWT24F or FAMWT24F, nested = "
     "TRUE), with the lonely-PSU adjustment applied. Crude ORs and adjusted aORs were reported "
     "in parallel for each outcome. Events per variable (EPV) were calculated as the number of "
     "positive events divided by the number of model coefficients (including the exposure, "
     "excluding the intercept). Descriptive statistics used survey weights; means and standard "
     "deviations were weighted. Subgroup, interaction, and rare family-level outcomes were "
     "treated as descriptive and hypothesis-generating. Outcome missingness was low (≤1.5% for "
     "each item) and covariates had no missing records, so complete-case analysis was used "
     "without imputation (Table S1, Additional file 1). Out-of-pocket expenditure was treated "
     "as a descriptive companion outcome: its zero-inflated, right-skewed distribution would "
     "require a separate two-part modeling framework, which was beyond the scope of this "
     "analysis focused on binary hardship and access barriers. For the composite primary "
     "outcome, adjusted standardized predicted probabilities were obtained by retaining the "
     "observed covariate distribution and setting each insurance group in turn; the weighted mean "
     "predicted probability was compared across groups, with a PSU-cluster nonparametric "
     "bootstrap (500 resamples; PSU clusters drawn with replacement) for the 95% confidence "
     "interval of the uninsured–private "
     "difference. All analyses were performed in R version 4.6.2 using the survey package.")

para("Reporting follows the Strengthening the Reporting of Observational Studies in Epidemiology "
     "(STROBE) statement. Observational associations are described as being 'associated with'; "
     "no causal, risk-inference, or generalizability wording is used.")

# ============================== RESULTS ==============================
heading("Results")

para("Sample and baseline characteristics", bold_lead=None)
para("The individual analytic sample included 12851 adults: 322 cases (weighted 4800257) "
     "and 12529 controls (weighted 229102899). The family analytic sample included 8358 "
     "families: 301 case families (weighted 4686832) and 8057 control families (weighted "
     "138248235) (Figure 1). Cases were older (weighted mean age 64.1 [SD 14.9] vs 45.6 "
     "[SD 17.8] years), had more chronic conditions (2.8 vs 1.4), and were more often covered "
     "by public insurance (44.6% vs 24.3%) and less often in the labor force. Standardized mean "
     "differences were largest for age (1.127), chronic-condition count (0.804), public "
     "insurance (0.438), and non-labor-force status (0.598), indicating notable baseline "
     "imbalance that adjustment was intended to address (Table 1).")

para("Weighted proportions for the seven hardship and access outcomes were broadly similar "
     "between cases and controls (Figure 2). In cases versus controls, difficulty paying bills "
     "was reported by 5.3% vs 7.5%, bills paid in installments by 12.9% vs 14.4%, medical debt "
     "by 13.3% vs 15.5%, delayed medical care by 5.9% vs 8.0%, inability to afford medical "
     "care by 1.4% vs 4.3%, delayed prescription medicines by 5.4% vs 3.9%, and inability to "
     "afford medicines by 3.7% vs 3.2%.")

para("Individual-level social gradients and case-status association", bold_lead=None)
para("In the composite any-access-barrier outcome, the strongest social gradients were "
     "insurance and income: relative to privately insured respondents, uninsured respondents had "
     "higher odds of the barrier (aOR 2.82, 95% CI 2.14–3.73), while high-income respondents "
     "had lower odds than respondents in poverty (aOR 0.52, 95% CI 0.39–0.69). Female sex "
     "(aOR 1.48, 95% CI 1.30–1.68) and a higher chronic-condition count (aOR 1.37 per condition, "
     "95% CI 1.31–1.44) were also associated with the barrier. Younger age carried a slightly "
     "lower adjusted odds (aOR 0.98 per year, 95% CI 0.98–0.99). Across the access-barrier components, uninsured respondents "
     "had elevated odds for delayed medical care (aOR 2.79, 95% CI 2.05–3.80), inability to "
     "afford medical care (aOR 3.75, 95% CI 2.61–5.38), delayed prescription medicines "
     "(aOR 2.78, 95% CI 1.87–4.14), and inability to afford medicines (aOR 3.02, 95% CI "
     "2.01–4.55); high-income respondents had lower odds for these components "
     "(aOR 0.32–0.50). The composite barrier decomposed into mutually exclusive categories: "
     "2.47% reported both a care and a medication barrier, 6.33% a care barrier only, 2.00% a "
     "medication barrier only, and 89.20% neither; among cases the corresponding shares were "
     "2.35%, 3.96%, 3.02%, and 90.67% (Table S2, Additional file 2). The adjusted standardized "
     "probability of the barrier was 23.32% for uninsured and 10.19% for privately insured "
     "respondents, an absolute "
     "difference of 13.13 percentage points (bootstrap 95% CI 9.73–15.67).")

para("For the composite barrier, the unadjusted OR was 0.85 (95% CI 0.55–1.29); after "
     "adjustment for these social and clinical factors, case status was not independently "
     "associated with the composite barrier (aOR 0.90, 95% CI 0.57–1.42; p = 0.647). "
     "Individual-level adjusted estimates for the separate outcomes were 0.71 (95% CI "
     "0.37–1.38) for difficulty paying bills, 0.98 (0.62–1.53) for bills paid in installments, "
     "0.91 (0.59–1.40) for medical debt, 0.83 (0.47–1.46) for delayed medical care, "
     "0.34 (0.11–1.04) for inability to afford medical care, 1.28 (0.71–2.31) for delayed "
     "prescription medicines, and 1.03 (0.52–2.05) for inability to afford medicines; all 95% "
     "CIs spanned 1 and all p values exceeded 0.05 (Table 2; Figure 3). EPV ranged from 33.9 "
     "to 130.1 across individual models.")

para("Family-level results", bold_lead=None)
para("At the family level, the unadjusted OR for difficulty paying bills, the primary family "
     "outcome, was 0.68 (95% CI 0.54–0.86); after adjustment, case status was not independently "
     "associated with this outcome (aOR 0.81, 95% CI 0.43–1.52; p = 0.503). Adjusted "
     "estimates were 1.12 (95% CI 0.69–1.81) for bills paid in installments, 1.00 "
     "(0.63–1.60) for medical debt, and 0.70 (0.22–2.22) for unable to pay bills; all CIs "
     "spanned 1 (Table 3). In the family difficulty-paying-bills model, high-income families had "
     "lower odds than families in poverty (aOR 0.34, 95% CI 0.24–0.49), and a higher proportion "
     "of female members was associated with the outcome (aOR 1.84, 95% CI 1.38–2.45); no "
     "family insurance category level was associated with the outcome. Family "
     "EPV ranged from 28.6 to 100.0.")

para("Out-of-pocket expenditure", bold_lead=None)
para("Personal OOP expenditure across the full sample had a median of "
     "US$708 (Q1 219.8, Q3 2015.8) in cases (weighted mean US$1736.6) and US$238 (Q1 5.0, "
     "Q3 1030.0) in controls (weighted mean US$1127.8); 2.5% of cases and 25.2% of controls "
     "reported zero personal OOP. At the family level, OOP expenditure had a median of US$1513 "
     "(Q1 365.0, Q3 3812.0) in case families (weighted mean US$3031.5) and US$720 (Q1 115.0, "
     "Q3 2364.0) in control families (weighted mean US$2242.9); 0.8% of case families and "
     "11.7% of control families reported zero family OOP (Table 4).")

para("Descriptive sensitivity analyses stratified cases into stone-only (n = 112), BPH-only "
     "(n = 207), and the three adults with both conditions; weighted proportions were "
     "consistent with the overall case group, and the overlap group was too small for "
     "inferential comparison (Table S3, Additional file 3).")

# ============================== DISCUSSION ==============================
heading("Discussion")

para("Principal findings", bold_lead=None)
para("In this cross-sectional analysis of MEPS 2024, case status for kidney stones or BPH "
     "was not independently associated with financial hardship or cost-related access barriers "
     "after adjustment for age, sex, race/ethnicity, insurance, poverty, and chronic morbidity. "
     "The associations that remained statistically significant were organized along social gradients: "
     "uninsured and low-income respondents, those with more chronic conditions, women, and "
     "younger respondents reported higher odds of cost-related barriers. These gradients "
     "remained associated after adjustment for disease status, which suggests that the barriers were not "
     "specific to the urologic diagnosis. Mapping onto the predisposing, enabling, and need "
     "dimensions of Andersen's behavioral model [8], the gradients observed after adjustment lay chiefly in "
     "enabling factors (insurance, poverty) and need (chronic morbidity), with additional "
     "predisposing associations (sex, age).")

para("Comparison with previous literature", bold_lead=None)
para("The pattern is consistent with MEPS-based evidence that insurance and socioeconomic "
     "position shape access barriers within defined chronic-disease populations [1]; a "
     "MEPS analysis of 2018–2022 likewise identified uninsured status and lower income as "
     "correlates of delayed care and healthcare expenditures [20]. Socioeconomic factors are "
     "likewise associated with out-of-pocket spending among populations with multimorbidity [4], "
     "and survey-weighted logistic analyses report adjusted odds ratios for cost-related "
     "unmet care [5]; in non-oncology chronic-disease populations, medical-bill hardship has "
     "also been concentrated among uninsured and lower-income nonelderly adults [21]. MEPS-based work further shows that "
     "high OOP burden, medical debt, and barriers to needed care co-occur within families [12], "
     "and evidence from a separate national survey links medical debt to deferred medical care [13]. "
     "League and Mahmoudi Meymand reported that coverage-related barriers rose even "
     "as affordability barriers declined [3]; consistent with that macro trend, in this analytic "
     "sample of adults with and without an event-linked kidney stone or BPH diagnosis, uninsured "
     "status had the largest adjusted odds ratio among socioeconomic factors for the composite "
     "cost-related access barrier. Prior MEPS work in benign urologic conditions "
     "compared expenditures and utilization across racial groups [2], a small self-reported "
     "web survey reported financial toxicity in men with BPH-associated lower urinary tract "
     "symptoms [6], and a separate survey found disease-specific financial toxicity among "
     "about a quarter of adults with kidney stone disease, with higher odds among women, "
     "Medicaid enrollees, and those who had passed a stone in the prior year [15]. The Cabo et al. "
     "measure was a validated disease-specific financial-toxicity instrument (the 11-item COST), whereas the "
     "present MEPS outcomes capture general financial hardship and cost-related barriers that are "
     "not attributable to the urologic condition; this distinction limits direct numerical "
     "comparison but broadens the policy relevance of the findings.")
para("The uninsured odds ratios observed here (2.78–3.75 across the four access-barrier components) are of comparable magnitude to uninsured or public-insurance gradients reported in other MEPS-based chronic-disease populations [1,20], which suggests that cost-related barriers cluster by socioeconomic vulnerability rather than by urologic diagnosis. The present "
     "analysis extends this work to a nationally representative, "
     "clinically coded, multi-condition sample and reports both individual- and family-level "
     "estimates. A 2026 MEPS analysis of treated cholelithiasis likewise used condition-linked "
     "diagnoses, insurance categories, and complex-survey models to examine expenditures and "
     "utilization [22]; the present analysis extends that treated-condition MEPS paradigm by "
     "taking financial hardship and cost-related access barriers as the primary outcomes.")

para("Interpretation", bold_lead=None)
para("The crude case–control differences in several hardship outcomes were below 1 "
     "(difficulty paying bills 0.68, bills paid in installments 0.88, medical debt 0.83, "
     "delayed medical care 0.73, inability to afford medical care 0.27), and moved toward 1 "
     "after adjustment. The crude estimates below 1 reflect the exclusion of adults who did not seek care from the case sample and the case group's age, morbidity, and insurance composition. Two parallel mechanisms plausibly push the crude comparisons downward. "
     "First, the case definition relies on links to medical visits and medication events; "
     "adults who did not seek care or did not obtain medication because of cost were excluded "
     "from the case sample, so the case group's barriers are likely estimated conservatively, "
     "toward a lower bound. Second, the groups differed markedly in age, chronic-condition "
     "count, and insurance structure "
     "(SMD 1.127 for age, 0.804 for chronic conditions, 0.438 for public insurance), and these compositional differences "
     "can themselves suppress reported cost-related hardship in unadjusted comparisons. The "
     "movement of crude estimates toward the null after adjustment is consistent with both "
     "detection bias and this age, morbidity, insurance, and poverty imbalance being partly "
     "corrected.")

para("Observed differences in financial hardship were largely accounted for by age, "
     "chronic morbidity, insurance, and poverty structure. The urologic case status "
     "itself did not carry independent explanatory weight. Because the insurance and income "
     "gradients remained associated after adjustment for disease status, policies and programs aimed at "
     "reducing cost-related barriers may be more effectively anchored on socioeconomic "
     "vulnerability—low income, uninsured status, and multimorbidity—than on a "
     "particular urologic diagnosis. Expanding coverage alone may therefore be insufficient; "
     "reducing out-of-pocket spending and cost-related barriers may require targeted support for "
     "uninsured, low-income, and multimorbid adults rather than a diagnosis-specific approach. "
     "The public-insurance association in this sample was not "
     "interpreted as a protective effect, given the age and eligibility composition of public "
     "coverage.")

para("Strengths and limitations", bold_lead=None)
para("Strengths include the use of a nationally representative survey with survey weights and "
     "stratified, clustered variance estimation, parallel reporting of crude and adjusted "
     "estimates, transparent EPV reporting, reporting of both a composite outcome and its "
     "components, and a complementary family-level analysis. Carefully designed null studies "
     "can contribute substantively to the evidence base [7]—but only when true nulls are "
     "separated from underpowered or poorly analyzed ones.")

para("Several limitations apply. First, the design is cross-sectional, so temporality and "
     "causal effects cannot be inferred. The control group comprised adults without kidney "
     "stones, BPH, or cancer; it serves only as a comparison reference and, given its "
     "structural differences in age and insurance structure, does not constitute a causal "
     "comparator. Second, the outcomes are not disease-specific; this "
     "analysis cannot distinguish whether any reported hardship originated from the urologic "
     "condition or from overall illness burden. Third, residual confounding from unmeasured "
     "factors such as disease severity, symptom duration, care-seeking preferences, and "
     "unmeasured socioeconomic circumstances may explain some between-group difference. "
     "Fourth, two outcomes were sparse: inability to afford medical care included only four "
     "cases, and unable to pay bills at the family level included only six case families. Their "
     "wide CIs are compatible with effects ranging from null to moderate, so the null findings "
     "for these outcomes are imprecise rather than proof of no effect. Fifth, the event-linked "
     "case definition may exclude adults who forwent care or medication because of cost, "
     "biasing case-group barrier estimates toward conservative values. Sixth, the sample is "
     "limited to non-institutionalized U.S. adults in MEPS 2024 and should not be extrapolated "
     "to other health systems or settings. Subgroup and interaction analyses are descriptive "
     "and hypothesis-generating.")

para("The adjusted aORs for all outcomes had CIs spanning 1 with p values above 0.05; the null "
     "conclusions are therefore robust to Bonferroni or false-discovery-rate correction, which "
     "would only make significance harder to attain. This robustness should be weighed against "
     "the precision limits imposed by the sparse outcomes noted above.")

para("Conclusions", bold_lead=None)
para("In this MEPS 2024 cross-sectional sample, case status for kidney stones or BPH was "
     "not independently associated with financial hardship or cost-related access barriers after "
     "adjustment for social and clinical factors. Cost-related barriers instead followed "
     "insurance-, income-, morbidity-, sex-, and age-related gradients that remained associated after "
     "adjustment for disease status. Longitudinal studies are needed to clarify temporality and "
     "to evaluate whether targeted support for financially vulnerable groups reduces "
     "cost-related foregone care.")

# ============================== DECLARATIONS ==============================
heading("Declarations")

para("Ethics approval and consent to participate", bold_lead=None)
para("This study was a secondary analysis of publicly available, de-identified records from "
     "the MEPS 2024 dataset. The data contain no individually identifiable participant "
     "information, and no contact with participants occurred. Accordingly, in line with "
     "ethical review practice for secondary analysis of publicly available de-identified "
     "survey data, separate institutional ethics review and individual informed consent were "
     "not required.")

para("Consent for publication", bold_lead=None)
para("Not applicable; the manuscript contains no individual identifiable data.")

para("Competing interests", bold_lead=None)
para("The authors declare that they have no competing interests.")

para("Funding", bold_lead=None)
para("This research received no specific grant from any funding agency in the public, "
     "commercial, or not-for-profit sectors.")

para("Authors' contributions", bold_lead=None)
para("Huan Liao: Conceptualization, Data curation, Formal analysis, Methodology, Writing – "
     "original draft. Cheng Ren: Validation, Data curation, Writing – review and editing. "
     "Yaxiong Tang: Conceptualization, Supervision, Project administration, Resources, "
     "Writing – review and editing. "
     "All authors read and approved the final manuscript.")

para("Acknowledgements", bold_lead=None)
para("The authors thank the Agency for Healthcare Research and Quality for making the "
     "Medical Expenditure Panel Survey publicly available. No additional acknowledgements apply.")

para("Use of artificial intelligence", bold_lead=None)
para("During preparation of this manuscript, the authors used Doubao, an AI assistant "
     "developed by ByteDance (accessed December 2026), to assist "
     "with language polishing and structural feedback on an early draft. The tool was not "
     "used to generate original hypotheses, analyze data, or draft the Discussion. All outputs "
     "were reviewed and verified against the source data and references by the authors, who "
     "take full responsibility for the accuracy and integrity of the work.")

para("Availability of data and materials", bold_lead=None)
para("The MEPS 2024 datasets are publicly available from the AHRQ MEPS website "
     "(https://meps.ahrq.gov/). Analysis scripts and derived datasets supporting the conclusions "
     "of this article are included within the article and its additional files; archived versions "
     "will be deposited in a compliant repository, with a persistent identifier to be assigned "
     "upon acceptance.")

para("Additional files", bold_lead=None)
para("Additional file 1: Table S1. Missingness by outcome and covariate in the adult analytic "
     "sample.")
para("Additional file 2: Table S2. Mutual-exclusive joint distribution of care and medication "
     "barriers.")
para("Additional file 3: Table S3. Descriptive sensitivity analyses by stone-only, BPH-only, "
     "and overlap subgroups.")

# ============================== FIGURE LEGENDS ==============================
heading("Figure legends")

para("Figure 1. Participant flow diagram, MEPS 2024 cross-sectional study", bold_lead=None)
para("Adults aged 18 years or older with a positive personal weight (PERWT24F > 0) were "
     "eligible. Cases had a kidney stone (GEN005) or benign prostatic hyperplasia (GEN012) "
     "verified through the condition–event link; controls had neither condition. Adults with a "
     "recorded cancer (CANCERDX = 1) were excluded. Other urologic conditions, including "
     "urinary incontinence (GEN008), erectile dysfunction (GEN014), and pelvic organ prolapse "
     "(GEN020), were retained only as supplementary labels and were not part of the primary "
     "case definition; urinary tract infection records (GEN004) did not meet prespecified "
     "diagnostic criteria and were treated as descriptive only. Counts are unweighted "
     "deduplicated adults; weighted population estimates use PERWT24F.")

para("Figure 2. Weighted hardship and access barrier proportions by case status", bold_lead=None)
para("Blue bars denote cases (kidney stones or BPH); grey bars denote controls. Proportions "
     "are survey-weighted descriptive estimates and were not tested for between-group "
     "significance. Crude and adjusted odds ratios are reported in Table 2 and Figure 3.")

para("Figure 3. Crude and adjusted odds ratios for hardship and access barriers", bold_lead=None)
para("Open grey circles show unadjusted crude ORs; filled blue circles show survey-weighted "
     "adjusted aORs. The upper panel lists seven individual components plus the composite "
     "any-access-barrier outcome (primary); the lower panel lists four family-level "
     "outcomes. Odds ratios are plotted on a log scale; the dashed vertical line marks OR = 1. "
     "Adjusted models included the covariates listed in the Table 2 and Table 3 notes.")

# ============================== REFERENCES ==============================
heading("References")

# Reference entries keyed by OLD number; emitted in new first-appearance order below.
REFS = {
    1: "Sadrolashrafi K, Hao A, Yamamoto RK, Guo L, Kikuchi R, Tolson HC, et al. The impact of insurance status on "
       "psoriasis patients' healthcare-seeking behavior: a population-based study in the United "
       "States. BMC Health Serv Res. 2024;24(1):1504. doi:10.1186/s12913-024-11992-z.",
    2: "Rezaee ME, Ward CE, Gross MS. Differences in healthcare expenditures, visits, and "
       "prescriptions by race for common benign urologic conditions. Urology. 2022;162(1):70–76. "
       "doi:10.1016/j.urology.2021.06.026.",
    3: "League R, Mahmoudi Meymand M. Shifting barriers to health care access: from "
       "affordability to coverage issues. BMC Health Serv Res. 2026;26(1):647. "
       "doi:10.1186/s12913-026-14376-7.",
    4: "Xu T, Munoz AE, Tran TA, Adepoju OE. Socioeconomic factors and out-of-pocket "
       "healthcare spending among older adults with hypertension and type 2 diabetes in the US: "
       "findings from the 2018-2022 MEPS data. BMC Health Serv Res. 2026;26(1):1450. "
       "doi:10.1186/s12913-026-15188-5.",
    5: "Qeadan F, Faucher A, Thornquist R. Co-occurring pain-related functional limitation and "
       "tobacco/alcohol use is associated with unmet care in U.S. adults. BMC Health Serv Res. "
       "2026;26(1):1707. doi:10.1186/s12913-026-15535-6.",
    6: "Sui W, Suarez P, Yang H, Velasquez Escobar MC, Camargo Maluf F, Hall T, et al. Financial toxicity in lower urinary tract symptoms "
       "amongst men. BMC Urol. 2025;25(1):213. doi:10.1186/s12894-025-01895-4.",
    7: "Petkova E, Ciarleglio A, Casey P, Poole N, Kaufman K, Lawrie SM, et al. Positive thinking about negative studies. "
       "Br J Psychiatry. 2024;224(3):79–81. doi:10.1192/bjp.2023.155.",
    8: "Andersen RM. Revisiting the Behavioral Model and Access to Medical Care: Does it "
       "Matter? J Health Soc Behav. 1995;36(1):1–10. doi:10.2307/2137284. PMID 7738325.",
    9: "Pearle MS, Calhoun EA, Curhan GC. Urologic Diseases in America Project: urolithiasis. "
       "J Urol. 2005;173(3):848–857. doi:10.1097/01.ju.0000152082.14384.d7.",
    10: "Wei JT, Calhoun E, Jacobsen SJ. Urologic Diseases in America Project: benign prostatic "
        "hyperplasia. J Urol. 2005;173(4):1256–1261. "
        "doi:10.1097/01.ju.0000155709.37840.fe.",
    11: "Saigal CS, Joyce G. Economic costs of benign prostatic hyperplasia in the private "
        "sector. J Urol. 2005;173(4):1309–1313. doi:10.1097/01.ju.0000152318.79184.6f. "
        "PMID 15758787.",
    12: "Bernard DM, Selden TM, Fang Z. The joint distribution of high out-of-pocket burdens, "
        "medical debt, and financial barriers to needed care. Health Aff (Millwood). "
        "2023;42(11):1517–1526. doi:10.1377/hlthaff.2023.00604.",
    13: "Moon KJ, Becker NV, Miller KEM, Ettman CK. Medical debt and deferred care for physical "
        "health, mental health, and dental needs among U.S. adults. J Gen Intern Med. "
        "2026;41(11):3133–3141. doi:10.1007/s11606-026-10215-x. PMID 41806081.",
    14: "Agency for Healthcare Research and Quality. Methodology Report #38: Estimation "
        "Procedures for the 2023 Medical Expenditure Panel Survey Household Component. Rockville "
        "(MD): AHRQ; 2025. https://meps.ahrq.gov/mepsweb/data_files/publications/mr38/mr38.shtml.",
    15: "Cabo J, Gelikman DG, Hsi RS. The financial burden of nephrolithiasis and predictors of "
        "disease-specific financial toxicity. Urology. 2023;171:57–63. "
        "doi:10.1016/j.urology.2022.08.053. PMID 36252733.",
    16: "Khera R, Valero-Elizondo J, Nasir K. Financial toxicity in atherosclerotic cardiovascular "
        "disease in the United States: current state and future directions. J Am Heart Assoc. "
        "2020;9(19):e017793. doi:10.1161/JAHA.120.017793. PMID 32924728.",
    17: "Schmidt T, Juday C, Patel P, Karmarkar T, Smith-Howell ER, Fendrick AM. Expanding the "
        "catalog of patient and caregiver out-of-pocket costs: a systematic literature review. "
        "Popul Health Manag. 2024;27(1):70–83. doi:10.1089/pop.2023.0238. PMID 38099925.",
    18: "Yabroff KR, Zhao J, Han X, Zheng Z. Prevalence and correlates of medical financial "
        "hardship in the USA. J Gen Intern Med. 2019;34(8):1494–1502. "
        "doi:10.1007/s11606-019-05002-w. PMID 31044413.",
    19: "de Souza JA, Yap BJ, Wroblewski K, Blinder V, Araujo FS, Hlubocky FJ, et al. Measuring financial toxicity as a clinically "
        "relevant patient-reported outcome: the validation of the COmprehensive Score for "
        "financial Toxicity (COST). Cancer. 2017;123(3):476–484. "
        "doi:10.1002/cncr.30369. PMID 27716900; PMC5298039.",
    20: "Olatunde KO. Socioeconomic disparities in access to care and healthcare expenditures "
        "among U.S. adults: evidence from the Medical Expenditure Panel Survey, 2018-2022. "
        "Ann Med Surg (Lond). 2026;88(10):6460–6466. "
        "doi:10.1097/ms9.0000000000005692. PMID 42866295; PMC13657463.",
    21: "Caraballo C, Valero-Elizondo J, Khera R, Mahajan S, Grandhi GR, Virani SS, et al. Burden and consequences of financial "
        "hardship from medical bills among nonelderly adults with diabetes mellitus in the "
        "United States. Circ Cardiovasc Qual Outcomes. 2020;13(2):e006139. "
        "doi:10.1161/circoutcomes.119.006139. PMID 32069093.",
    22: "Chen YP, Lin CZ. Insurance coverage, healthcare utilization, and annual healthcare "
        "expenditures among U.S. adults with treated cholelithiasis: a repeated cross-sectional "
        "MEPS study, 2008\u20132022. BMC Health Serv Res. 2026. "
        "doi:10.1186/s12913-026-16240-0.",
}
# new order 1..21 maps back to these old numbers.
INV = {1: 9, 2: 10, 3: 11, 4: 2, 5: 6, 6: 15, 7: 1, 8: 3, 9: 14,
       10: 18, 11: 16, 12: 19, 13: 17, 14: 8, 15: 20, 16: 4, 17: 5,
       18: 21, 19: 12, 20: 13, 21: 22, 22: 7}
for new in range(1, 23):
    ref(f"{new}. {REFS[INV[new]]}")

out_path = os.path.join(OUTDIR, "manuscript (MEPS 2024, locked).docx")
doc.save(out_path)
print("SAVED", out_path)
