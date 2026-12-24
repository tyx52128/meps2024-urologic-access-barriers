# meps2024-urologic-access-barriers

**Social gradients in cost-related access barriers and out-of-pocket expenditure among adults with kidney stones or benign prostatic hyperplasia: a cross-sectional analysis of MEPS 2024.**

Reproducible code, derived-data snapshots and final figures for the above cross-sectional study submitted to *BMC Health Services Research*.

---

## 1. Study summary

- **Design:** Cross-sectional secondary analysis of the 2024 Medical Expenditure Panel Survey (MEPS), a nationally representative household survey of the U.S. non-institutionalized civilian population maintained by the Agency for Healthcare Research and Quality (AHRQ).
- **Exposure:** Case status for a recorded and event-linked diagnosis of kidney stone (MEPS condition code GEN005) or benign prostatic hyperplasia (GEN012); adults with any cancer diagnosis were excluded.
- **Outcomes:** Cost-related financial hardship and access barriers (delayed/foregone medical care, medicines, medical debt, bill-payment difficulty), and out-of-pocket (OOP) expenditure.
- **Estimation:** Survey-weighted logistic regression (design: `VARPSU` clusters, `VARSTR` strata; personal weight `PERWT24F`, family weight `FAMWT24F`). Crude and adjusted odds ratios are reported together. Observational associations only; no causal interpretation is made.
- **Analytic sample:** 12,851 adults (322 cases / 12,529 controls) at the individual level; 8,358 families (301 case families / 8,057 control families) at the family level.

### Locked headline estimates (reconcile to `data/derived/`)

| Quantity | Locked value |
|---|---|
| Composite any access barrier, case vs control (adjusted OR) | 0.90 (95% CI 0.57–1.42), p = 0.647 |
| Composite barrier, uninsured vs private insurance (aOR) | 2.82 (2.14–3.73) |
| Composite barrier, highest income vs poor (aOR) | 0.52 (0.39–0.69) |
| Composite barrier, female vs male (aOR) | 1.48 (1.30–1.68) |
| Composite barrier, chronic conditions per count (aOR) | 1.37 (1.31–1.44) |
| Standardized predicted probability, uninsured vs private | 23.32% vs 10.19%; adjusted difference 13.13 pp (9.73–15.67) |
| Family bill-payment difficulty, case vs control (aOR) | 0.81 (0.43–1.52), p = 0.503 |

---

## 2. Repository layout

```
meps2024-urologic-access-barriers/
├── README.md
├── requirements.txt            # Python dependencies
├── install_packages.R          # R package installation
├── .gitignore
├── code/                       # Analysis scripts, in execution order (see §4)
├── data/
│   ├── derived/                # Locked/derived result tables and descriptors (CSV/JSON snapshot)
│   └── analysis/               # Family-level analytic base (family_analytic.csv)
└── figures/                    # Final locked figures (PNG 300 DPI, TIF, EPS)
```

## 3. Data source and access

MEPS 2024 data are public, de-identified and must be downloaded directly from AHRQ; they are **not** redistributed in this repository.

- AHRQ MEPS website: <https://meps.ahrq.gov/>
- Files used:
  - Full-Year Consolidated file, **HC-256** (`h256.dta`)
  - Medical Conditions file, **HC-255** (`H255.dta`)
  - Condition–Event Link file, **HC-254I** (`h254if1.dta`)

Place the three `.dta` files in a local folder and point the raw-data path in the Stage 1 scripts (`RAW = ...`) to that folder.

## 4. Reproduction environment

### R (4.6.2)

Required packages: `survey`, `ggplot2`, `dplyr`, `haven`. Install once:

```r
source("install_packages.R")
```

### Python (3.13)

Required packages: `pandas`, `numpy`, `statsmodels`, `python-docx`. Install:

```bash
pip install -r requirements.txt
```

### Script execution order

Scripts are numbered by stage. Paths in the scripts were recorded on the original analysis machine; update the local `RAW`/`AN`/`OUTDIR` constants before running.

**Stage 1 — Raw MEPS to analytic base (Python, reads `.dta`)**

1. `01_load_screen.py` — screening and condition counts (`01_disease_counts.csv`, `02_hardship_sample.csv`).
2. `01_analytic_sample.py` — individual analytic sample and disease register (`analytic_base.csv`, `disease_register.csv`).
3. `02_hardship_uti.py` — hardship/access diagnosis linkage and family-derived variables (`hardship_access_diagnosis.csv`, `family_hardship_derived.csv`, `income_oop_check.json`).
4. `03_strata_table1.py` — strata, sample sizes, EPV rough counts and descriptive Table 1 (`table1_descriptive.csv`; the individual wide base `analytic_base_v2.csv` is regenerated from raw MEPS and is not redistributed).

**Stage 2 — Derived descriptive tables and family base**

5. `13_family.py` — family analytic sample and family-level descriptors (`family_analytic.csv` in `data/analysis/`).
6. `14_outcomes_oop.py` — OOP summaries; the early Python recompute snapshots are not retained in this archive (final OOP tables are `en_oop_detail.csv`, `en_family_oop.csv`).
7. `15_subgroup.py` — subgroup descriptive table; the early Python snapshot is not retained (final subgroup table is `en_subgroup.csv`).
8. `17_english_tables.R` — English descriptive tables (`en_table1.csv`, `en_fig2.csv`, `en_personal_outcomes.csv`, `en_family_level.csv`, `en_family_oop.csv`).
9. `26_r_subgroup_epv.R` — subgroup, EPV and register exports (`en_subgroup.csv`, `en_epv_ind.csv`, `en_epv_fam.csv`, `en_register.csv`).
10. `37_enhanced_tables.py` — balance/SMD, standardized probabilities, OOP detail, missingness, sensitivity (`en_balance_smd.csv`, `en_standardized.csv`, `en_oop_detail.csv`, `en_missingness.csv`, `en_sensitivity.csv`).
11. `check_mutex_dist.py` — mutual-exclusive joint distribution of care and medication barriers (`en_mutex_dist.csv`).

**Stage 3 — Locked models**

12. `38b_crude_or.py` — crude ORs with PSU-cluster robust SE (`en_crude_or.csv`).
13. `77_locked_models.R` — locked individual- and family-level adjusted models (`locked_individual_or.csv`, `locked_individual_sdoh.csv`, `locked_family_or.csv`).
14. `78_family_sdoh_lock.R` — locked family SDOH coefficients (`locked_family_sdoh.csv`).
15. `79_lock_or_table.py` — assembled locked OR tables (`locked_or_table_ind.csv`, `locked_or_table_fam.csv`).
16. `100_marginal.R` — survey-weighted standardized predicted probabilities and bootstrap difference (`en_marginal.csv`).

**Stage 4 — Figures and document-generation scripts**

17. `84_figures_final.R` — final locked Figures 1–3 (`figures/*_final.png/.tif/.eps`).
18. `86_tables_final.py` — builds the English three-line tables DOCX (generated on reproduction; manuscript DOCX files are not redistributed in this archive).
19. `85_manuscript_final.py` — builds the manuscript DOCX (generated on reproduction; not redistributed here).
20. `87_strobe_checklist.py` — builds the STROBE checklist DOCX (generated on reproduction; not redistributed here).

## 5. Derived-data snapshot

`data/derived/` contains the locked result tables and descriptive exports used to build the figures and tables. These are included so reviewers can verify the reported estimates without re-running the full cleaning and modeling chain. The individual-level wide analytic bases (`analytic_base.csv`, `analytic_base_v2.csv`, ~15k rows × hundreds of MEPS variables) are not redistributed here; they can be regenerated from the raw MEPS files via Stage 1 scripts. The family-level analytic base is retained in `data/analysis/`. Early Python recompute snapshots carrying legacy Chinese labels are not retained in this archive; the corresponding final English tables listed above are kept, and the early snapshots can be regenerated by re-running the Stage 1–2 scripts.

## 6. Notes on scope and exclusions

- This is a single-year (2024) cross-sectional analysis; no multi-year pooled sample, propensity-score matching, or case-only SDOH inference was performed.
- Audit/coherence-check scripts, journal-selection retrieval caches, intermediate draft tables, and older figure versions were kept out of this archive.
- All reported numbers trace to the frozen CSV snapshots in `data/derived/`; no result should be edited after reproduction without updating the underlying snapshot.

## 7. Ethics, consent and redistribution

This study was a secondary analysis of publicly available, de-identified MEPS records. No individually identifiable participant information was accessed, and no contact with participants occurred; separate institutional ethics review and individual informed consent were not required. The manuscript contains no identifiable individual data.

MEPS microdata are subject to AHRQ's data-use terms; redistribution of the public raw files should follow AHRQ guidance. Code and derived summaries in this archive are provided for transparency and reproducibility of the published analysis.

## 8. Correspondence

**Yaxiong Tang (corresponding author)** — Department of Urology, The First People's Hospital of Neijiang, Sichuan 641000, China. Email: 22974530@qq.com. ORCID: 0009-0000-4374-9642.

Authors: Huan Liao (0009-0000-6613-8369), Yaxiong Tang (0009-0000-4374-9642), Cheng Ren (0009-0008-2479-2432).
