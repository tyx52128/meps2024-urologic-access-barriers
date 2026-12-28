# meps2024-urologic-access-barriers

**Social gradients in cost-related access barriers and financial hardship among adults with kidney stones or benign prostatic hyperplasia: a cross-sectional analysis of MEPS 2024.**

Reproducible code, frozen derived-data snapshots, the independent Stata verification, and final figures for the cross-sectional study submitted to *BMC Health Services Research* (manuscript v5; repository maintenance snapshot v5.1, 27 December 2026).

> **Version note.** The locked estimates below are the final v3/v5 values and trace to `data/derived/v3_frozen/` and `data/derived/af5/`. Earlier snapshots under `data/derived/` (`en_*`, `locked_*`) and the Stage 1–4 scripts are retained for provenance; they predate the 26 December 2026 recomputation and should not be used for the manuscript tables. The v5 revision added only the common-support / age-restriction diagnostics in `data/derived/af5/` (Additional file 5); the main tables and figures are unchanged.

> **v5.1 maintenance (27 December 2026).** Machine-local absolute paths in the archived R scripts were replaced with the placeholders listed in §3 (no analysis logic or result changed); `data/derived/af5/r16_stata_models.csv` now contains exactly the 23 fitted models (a trailing log-status line was removed), and `code/af5_common_support/r16_parse_stata.py` reads the archived log and writes the CSV using repository-relative paths.

---

## 1. Study summary

- **Design:** Cross-sectional secondary analysis of the 2024 Medical Expenditure Panel Survey (MEPS), a nationally representative household survey of the U.S. non-institutionalized civilian population maintained by the Agency for Healthcare Research and Quality (AHRQ).
- **Exposure:** Case status for a recorded, event-linked diagnosis of kidney stone (MEPS condition code **GEN005**) or benign prostatic hyperplasia (**GEN012**). At the individual level, adults with any cancer diagnosis were excluded from both cases and controls. At the family level, the primary analysis excluded families containing an adult with cancer; an all-family sensitivity analysis is also reported.
- **Outcomes:** Cost-related access barriers (delayed medical care, inability to afford medical care, delayed prescription medicines, inability to afford prescription medicines, and a composite of any barrier) and family financial hardship (difficulty paying bills, bills paid in installments, medical debt, and inability to pay family bills). Out-of-pocket (OOP) expenditure is reported descriptively.
- **Estimation:** Survey-weighted logistic regression with `VARPSU` clusters and `VARSTR` strata, personal weight `PERWT24F` and family weight `FAMWT24F`; R `survey` with `nest = TRUE` and `options(survey.lonely.psu = "adjust")`. Crude and adjusted odds ratios (ORs) are reported. Standardized predicted probabilities use g-computation with a 500-replicate PSU bootstrap. Observational associations only; no causal interpretation is made.
- **Analytic samples:**
  - Individual diagnostic/descriptive cohort: **12,851 adults** (322 cases / 12,529 controls) after cancer exclusion. The composite outcome was missing for four adults whose four access items were all missing, so the composite model used **n = 12,837** (30 case / 1,406 control events); item-specific models used n = 12,807–12,827.
  - Family primary (cancer-free) cohort: **6,547 families** (246 case / 6,301 control); complete-case models used n = 6,471–6,524 depending on the outcome. All-family sensitivity cohort: **8,358 families** (301 / 8,057); models n = 8,257–8,334.

### Locked headline estimates (v3/v5; reconcile to `data/derived/v3_frozen/`)

| Quantity | Locked value |
|---|---|
| **Individual composite any access barrier, case vs control** (aOR) | **0.90 (95% CI 0.57–1.42), p = 0.648**; crude OR 0.85 (0.55–1.29); weighted positivity 9.33% vs 10.85%; EPV 102.6 |
| Composite barrier, **uninsured vs private insurance** (aOR) | **2.85 (2.16–3.77)** |
| Composite barrier, **highest income vs poor** (aOR) | **0.52 (0.39–0.69)** |
| Composite barrier, female vs male (aOR) | 1.48 (1.30–1.68) |
| Composite barrier, per additional chronic condition (aOR) | 1.37 (1.30–1.44) |
| Standardized probability of composite barrier: uninsured / public / private | **23.50% / 8.65% / 10.21%**; uninsured − private difference **13.30 percentage points** (bootstrap 95% CI 10.02–15.79; B = 500) |
| Delayed medical care, case vs control (aOR) | 0.83 (0.47–1.46), p = 0.522 |
| Could not afford medical care, case vs control (aOR) | 0.34 (0.11–1.04), p = 0.0594 |
| Delayed prescription medicines, case vs control (aOR) | 1.28 (0.71–2.31), p = 0.413 |
| Could not afford prescription medicines, case vs control (aOR) | 1.03 (0.52–2.05), p = 0.930 |
| **Family difficulty paying bills, cancer-free primary** (aOR) | **0.80 (0.39–1.63), p = 0.540**; EPV 45.5 |
| Family bills paid in installments (aOR) | 1.12 (0.63–1.97), p = 0.698 |
| Family medical debt (aOR) | 1.04 (0.61–1.79), p = 0.882 |
| Family unable to pay family bills, all-family denominator (aOR) | 0.54 (0.19–1.54), p = 0.250 |
| Family difficulty paying bills, **all-family sensitivity** (aOR) | 0.81 (0.43–1.53), p = 0.513 |

### Common-support and age-restriction diagnostics (v5 Additional file 5; `data/derived/af5/`)

- Full-covariate diagnostic frame (n = 12,851; 322 cases): propensity-score common support **0.0007–0.3426**; 100.0% of cases and 98.0% of controls fell within it; no participant had PS > 0.99. PS < 0.01 applied to 13.5% of cases and 57.2% of controls, reflecting low disease prevalence rather than a positivity violation.
- Case age P1/P50/P99 = 23/68/85 years; 90.9% of controls were within the case P1–P99 range (23–85), and 100% of cases were within the control range (18–85).
- Composite barrier under age restriction (complete-case set): **23–85 years, n = 11,987, aOR 0.91 (0.57–1.44), p = 0.690**; **≥45 years, n = 7,524, aOR 1.01 (0.60–1.67), p = 0.982**. The ≥45 restriction changes the estimand and is not an effect-modification test.
- Family reference-person age ≥45 restriction is **exploratory only** (reference-person age is a proxy for the affected adult's age; few events, minimum EPV 14.5): difficulty paying bills aOR 0.69 (0.32–1.50), p = 0.348.
- An independent **StataNow 19 MP** rerun of all 23 models (15 individual + 8 family) reproduced the R estimates to three decimals; see `code/af5_common_support/logs/r14_stata_out.log` and `r16_stata_models.csv`.
- These analyses are overlap diagnostics and age-restriction sensitivities. **No propensity-score matching or inverse-probability weighting was performed.**

---

## 2. Repository layout

```
meps2024-urologic-access-barriers/
├── README.md
├── MANIFEST_sha256.txt        # SHA-256 and byte size of every archived file (excluding itself)
├── requirements.txt           # Python dependencies
├── install_packages.R         # R package installation
├── .gitignore
├── code/
│   ├── 01_*.py … 87_*.py / *.R   # Stage 1–4 pipeline (raw MEPS → tables/figures; see §4)
│   ├── v3_frozen/                # Stage 5: final 26 Dec 2026 recomputation (R/Python)
│   └── af5_common_support/       # Stage 6: v5 overlap & age-restriction diagnostics
│       └── logs/                 # R console and Stata run logs (independent verification)
├── data/
│   ├── analysis/
│   │   └── family_analytic.csv   # Stage 2 family-level analytic base (8,358 families)
│   └── derived/
│       ├── en_*.csv, locked_*.csv, *.json, *.csv   # Stage 1–4 snapshots (provenance)
│       ├── v3_frozen/            # FINAL tables underlying the v3–v5 manuscript
│       └── af5/                  # Common-support / age-restriction results (Additional file 5)
└── figures/                      # Final Figures 1–3 (PNG 300 DPI, TIF, PDF)
```

The family-level bases retain the public MEPS de-identified identifiers (`DUID`, `FAMID24`) and survey weights needed to reproduce family models. The individual-level wide analytic base (`analytic_base_v2.csv`, ~57 MB) is **not** redistributed; it is regenerated from the raw MEPS files by the Stage 1 scripts (see §5).

## 3. Data source and access

MEPS 2024 data are public, de-identified and must be downloaded directly from AHRQ; they are **not** redistributed in this repository.

- AHRQ MEPS website: <https://meps.ahrq.gov/>
- Files used:
  - Full-Year Consolidated file, **HC-256** (`h256.dta`)
  - Medical Conditions file, **HC-255** (`H255.dta`)
  - Condition–Event Link file, **HC-254I** (`h254if1.dta`)

Download the three `.dta` files and point the raw-data path constants in the scripts to that folder. Machine-local paths in the archived scripts have been replaced with placeholders (`<MEPS_RAW_DIR>`, `<WORK_ROOT>`, `<AUDIT_DIR>`, `<MEPS_PROJECT_ROOT>`); replace them with your own locations before running.

## 4. Reproduction environment and script order

### R 4.6.2

Required packages: `survey`, `ggplot2`, `dplyr`, `haven` (`grDevices` is part of base R).

```r
source("install_packages.R")
```

### Python 3.13

Required packages: `pandas`, `numpy`, `statsmodels`, `matplotlib`, `python-docx`.

```bash
pip install -r requirements.txt
```

### StataNow 19 MP (optional, independent verification only)

Used for the Stage 6 dual-track verification (`code/af5_common_support/r14_stata.do`). It is not required to reproduce the R results.

### Stage 1–4 — original pipeline (provenance; `code/` numbered scripts)

1. `01_load_screen.py`, `01_analytic_sample.py` — screening, condition counts, individual analytic sample and disease register.
2. `02_hardship_uti.py`, `03_strata_table1.py` — hardship/access linkage, family-derived variables, strata/EPV and descriptive Table 1.
3. `13_family.py`, `14_outcomes_oop.py`, `15_subgroup.py` — family base, OOP and subgroup summaries.
4. `17_english_tables.R`, `26_r_subgroup_epv.R`, `37_enhanced_tables.py`, `check_mutex_dist.py` — English descriptive tables, EPV, balance/SMD, standardized probabilities, missingness, sensitivity and mutual-exclusion distribution.
5. `38b_crude_or.py`, `77_locked_models.R`, `78_family_sdoh_lock.R`, `79_lock_or_table.py`, `100_marginal.R` — crude and adjusted models and marginal probabilities (earlier locked snapshot).
6. `84_figures_final.R`, `86_tables_final.py`, `85_manuscript_final.py`, `87_strobe_checklist.py` — earlier figure/table/document generation. Manuscript, table and STROBE `.docx` outputs are not redistributed.

### Stage 5 — final frozen recomputation (26 Dec 2026; `code/v3_frozen/`)

These scripts produce the final CSV snapshots in `data/derived/v3_frozen/` that underlie the v3–v5 manuscript and tables.

1. `build_family_v3.py` — builds the cancer-status-aware family base (`family_base_v3.csv`); `mutex_v3.py` and `missing_audit.py` — mutual-exclusion distribution and cleaned missingness detail (`v3_mutex.csv`, `v3_missingness_detail.csv`); `102_s1_s3.py` — supplemental S1/S3 tables.
2. `90_recompute_v3.R` — individual five-outcome models and family primary/all-family models, weighted quantiles and SDOH coefficients (`v3_individual_or.csv`, `v3_individual_sdoh.csv`, `v3_family_or.csv`, `v3_family_sdoh.csv`, `v3_oop_weighted.csv`). It reads the individual wide base `analytic_base_v2.csv` (regenerated by Stage 1) and the family base.
3. `91_oop_fix.R`, `92_bootstrap500.R` — OOP correction and g-computation standardized probabilities with the 500-replicate PSU bootstrap (`v3_marginal.csv`).
4. `205_prep_rerun.py` (rerun-path preparation), `207_diag_meddebt.py` (medical-debt coding check), `217_marginal_and_t1.py`, `210_table1_smd_uti_check.py`, `211_diag_edu_emp.py`, `249_uti_final_cohort.py`, `204_source_column_reconcile.py`, `209_compare_rerun.py`, `100_source_audit.py` — marginal/Table 1 recomputation, UTI cohort, education/employment and medical-debt diagnostics, 43-item source-column reconciliation and independent rerun comparison.
5. `106_figures_v3.R`, `111_fig1_v3.py` — final Figures 2–3 and Figure 1. The archived `figures/` files are the exact outputs (PNG/TIF/PDF).

### Stage 6 — v5 common-support and age-restriction diagnostics (`code/af5_common_support/`)

1. `r15_fullsample_diagnostics.R` — full-covariate diagnostic frame (n = 12,851): age and propensity-score overlap and weighted SMD balance (`r15_*.csv`).
2. `r14_overlap.R` — complete-case frame overlap, balance and the individual/family age-restriction models (`r14_*.csv`).
3. `r14_stata.do` — independent StataNow 19 MP rerun of all 23 models; run after setting the input paths. The log is archived in `logs/r14_stata_out.log`.
4. `r16_parse_stata.py` — parses `logs/r14_stata_out.log` into `r16_stata_models.csv` for R–Stata comparison, using paths relative to the script location; display-only status lines without a fitted coefficient are skipped.

## 5. Derived-data snapshots

- `data/derived/v3_frozen/` contains the final model, marginal, SDOH, mutual-exclusion, missingness, OOP, subgroup and reconciliation tables, plus the family analytic base. These are included so reviewers can verify every reported estimate without re-running the full cleaning chain.
- `data/derived/af5/` contains the common-support, balance and age-restriction results behind Additional file 5.
- `data/derived/en_*.csv` and `locked_*.csv` are the earlier Stage 1–4 snapshots retained for audit trail; they are superseded by `v3_frozen/` for manuscript reporting.
- The early Stage 1–4 snapshots (`data/analysis/family_analytic.csv`, `data/derived/en_*.csv`) retain some Chinese source value labels and console text from the original working environment; they are provenance-only and are not used for manuscript tables. The final English-labeled snapshots are in `data/derived/v3_frozen/`.
- The individual-level wide analytic base `analytic_base_v2.csv` (~57 MB, hundreds of MEPS variables) is not redistributed. It can be regenerated from the raw MEPS files via the Stage 1 scripts. The family-level base is retained in `data/derived/v3_frozen/family_base_v3.csv` (and the earlier `data/analysis/family_analytic.csv`).

## 6. Scope and exclusions

- Single-year (2024) cross-sectional analysis; no multi-year pooled sample and no causal inference.
- Propensity-score work is limited to **common-support/overlap diagnostics** and age-restriction sensitivities; no propensity-score matching or inverse-probability weighting was performed. The family reference-person age restriction is exploratory.
- One-off manuscript/table/STROBE document-editing scripts, packaging and zip scripts, literature/DOI retrieval caches, local template extracts, intermediate dumps, older figure versions, and the superseded `audit_models.csv` / un-cleaned `v3_missingness.csv` / audit-only `family_audit.csv` were kept out of this archive.
- All reported numbers trace to the frozen CSV snapshots; any reproduction that changes a value should update the corresponding snapshot and the manuscript together.

## 7. Ethics, consent and redistribution

This study was a secondary analysis of publicly available, de-identified MEPS records. No individually identifiable participant information was accessed and no contact with participants occurred; separate institutional ethics review and individual informed consent were not required. The manuscript contains no identifiable individual data.

MEPS microdata are subject to AHRQ's data-use terms; redistribution of the public raw files should follow AHRQ guidance. Code and derived summaries in this archive are provided for transparency and reproducibility of the published analysis.

During preparation of this manuscript, the authors used an AI assistant for language polishing and formatting only; all data analysis, interpretation and content are the responsibility of the authors.

## 8. Correspondence

**Yaxiong Tang (corresponding author)** — Department of Urology, The First People's Hospital of Neijiang, Sichuan 641000, China. Email: 22974530@qq.com. ORCID: 0009-0000-4374-9642.

Authors: Huan Liao (0009-0000-6613-8369), Yaxiong Tang (0009-0000-4374-9642), Cheng Ren (0009-0008-2479-2432).
