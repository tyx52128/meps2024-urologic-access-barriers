# -*- coding: utf-8 -*-
"""
37 Enhanced descriptive tables (MEPS 2024, frozen analytic base).
Scope: survey-weighted description only; NO multivariable adjusted model (EPV insufficient).
Output CSVs in analysis/:
  en_balance_smd.csv     covariate balance, cases vs controls, weighted proportions/means + SMD
  en_standardized.csv    age x sex directly standardized prevalence
  en_oop_detail.csv      OOP quartiles, burden ratio, Rx self-pay
  en_missingness.csv     outcome and covariate missingness
  en_sensitivity.csv      stone / BPH / main2 (overlap excluded) descriptive sensitivity
All figures/tables must reconcile to frozen base; crude percentages checked against en_fig2 / en_personal_outcomes.
"""
import os, json
import pandas as pd
import numpy as np

AN = r"C:\Users\Administrator\Doubao\chats\2026-12-20\new-chat-1\analysis"
SRC = os.path.join(AN, "analytic_base_v2.csv")
MISS = {-1, -2, -7, -8, -10, -15}

b = pd.read_csv(SRC)
b = b[b["PERWT24F"] > 0].copy()
for cc in ["SEX", "RACETHX", "INSURC24", "POVCAT24", "EDUCYR", "AGE24X", "HIDEG",
           "MARRY24X", "REGION24", "EMPST42", "FAMINC24", "TOTSLF24", "RXSLF24",
           "RACETHX", "chronic_count"]:
    if cc in b.columns:
        b.loc[b[cc].isin(MISS), cc] = np.nan

b["main2"] = ((b["stone"] == 1) | (b["bph"] == 1)) & (b["cancer"] == 0)
b["case"] = (b["main2"] == 1)
b["ctrl"] = (b["main2"] == 0) & (b["cancer"] == 0)

# age group x sex standard population
b["agegrp"] = pd.cut(b["AGE24X"], [17, 44, 64, 200], labels=["18-44", "45-64", "65+"], ordered=True)
b["ins_cat"] = b["INSURC24"].map(
    lambda x: "Private" if x in (1, 5) else "Public" if x in (2, 4, 6)
    else "Uninsured" if x in (3, 7, 8) else np.nan)

OUTCOMES = [
    ("PROBPY42", "Difficulty paying bills"),
    ("CRFMPY42", "Bills paid in installments"),
    ("MEDDEBT42", "Medical debt"),
    ("DLAYCA42", "Delayed medical care"),
    ("AFRDCA42", "Could not afford medical care"),
    ("DLAYPM42", "Delayed prescription medicines"),
    ("AFRDPM42", "Could not afford medicines"),
]

def pos_array(x, v):
    x = x.where(~x.isin(MISS))
    xa = np.asarray(x, dtype=float)
    if v == "MEDDEBT42":
        return np.where(np.isnan(xa), np.nan, (xa >= 1).astype(float))
    return np.where(np.isnan(xa), np.nan, (xa == 1).astype(float))

def wprop(mask, w):
    m = ~np.isnan(np.asarray(mask, dtype=float))
    w = np.asarray(w)
    return np.average(np.asarray(mask, dtype=float)[m], weights=w[m])

def wmean(x, w):
    m = x.notna()
    return np.average(x[m], weights=w[m])

def wsd(x, w):
    m = x.notna(); xm, wm = x[m], w[m]
    mu = np.average(xm, weights=wm)
    return np.sqrt(np.sum(wm * (xm - mu) ** 2) / np.sum(wm))

# ---------- A. balance + SMD ----------
case = b[b["case"]]; ctrl = b[b["ctrl"]]
wc = case["PERWT24F"].values; wk = ctrl["PERWT24F"].values

def smd_cont(xc, wk_c, xk, wk_k):
    m1, m2 = wmean(xc, wk_c), wmean(xk, wk_k)
    s1, s2 = wsd(xc, wk_c), wsd(xk, wk_k)
    return (m1 - m2) / np.sqrt((s1 ** 2 + s2 ** 2) / 2)

def smd_cat(p1, p2):
    return (p1 - p2) / np.sqrt((p1 * (1 - p1) + p2 * (1 - p2)) / 2) if (p1 + p2) > 0 else np.nan

bal = []
# continuous
for var, lab in [("AGE24X", "Age, years"), ("EDUCYR", "Education, years (code)"),
                 ("chronic_count", "Chronic conditions, count")]:
    xc, xk = case[var], ctrl[var]
    bal.append({
        "variable": lab, "category": "mean (SD)",
        "case_n": len(xc), "case_stat": f"{wmean(xc, wc):.1f} ({wsd(xc, wc):.1f})",
        "ctrl_n": len(xk), "ctrl_stat": f"{wmean(xk, wk):.1f} ({wsd(xk, wk):.1f})",
        "smd": round(smd_cont(xc, wc, xk, wk), 3)})
# categorical levels
RACE = {1: "Hispanic", 2: "White", 3: "Black", 4: "Asian", 5: "Other race"}
INS = {1: "Private", 5: "Private", 2: "Public", 4: "Public", 6: "Public",
       3: "Uninsured", 7: "Uninsured", 8: "Uninsured"}
POV = {1: "1 (Poor)", 2: "2 (Near-poor)", 3: "3 (Low-income)", 4: "4 (Middle-income)", 5: "5 (High-income)"}
REG = {1: "Northeast", 2: "Midwest", 3: "South", 4: "West"}
MAR = {1: "Married", 2: "Widowed", 3: "Divorced", 4: "Separated", 5: "Never married"}
EMP = {1: "Working", 2: "Working without pay", 3: "Looking for work", 4: "Not in labor force"}

def cat_rows(var, lab, mapping, ordered=None):
    levels = ordered or sorted(mapping.keys())
    for lv in levels:
        pc = wprop(case[var] == lv, wc); pk = wprop(ctrl[var] == lv, wk)
        nc = int((case[var] == lv).sum()); nk = int((ctrl[var] == lv).sum())
        bal.append({
            "variable": lab, "category": mapping[lv],
            "case_n": nc, "case_stat": f"{nc} ({pc*100:.1f}%)",
            "ctrl_n": nk, "ctrl_stat": f"{nk} ({pk*100:.1f}%)",
            "smd": round(smd_cat(pc, pk), 3)})

cat_rows("RACETHX", "Race/ethnicity", RACE)
for lv in ["Private", "Public", "Uninsured"]:
    pc = wprop(case["ins_cat"] == lv, wc); pk = wprop(ctrl["ins_cat"] == lv, wk)
    nc = int((case["ins_cat"] == lv).sum()); nk = int((ctrl["ins_cat"] == lv).sum())
    bal.append({"variable": "Insurance", "category": lv,
                "case_n": nc, "case_stat": f"{nc} ({pc*100:.1f}%)",
                "ctrl_n": nk, "ctrl_stat": f"{nk} ({pk*100:.1f}%)",
                "smd": round(smd_cat(pc, pk), 3)})
cat_rows("POVCAT24", "Poverty category", POV)
cat_rows("REGION24", "Census region", REG)
cat_rows("MARRY24X", "Marital status", MAR)
cat_rows("EMPST42", "Employment status", EMP)

bal_df = pd.DataFrame(bal)
bal_df.to_csv(os.path.join(AN, "en_balance_smd.csv"), index=False, encoding="utf-8-sig")
print("=== Balance SMD rows:", len(bal_df))
print(bal_df.to_string(index=False))

# ---------- B. age x sex directly standardized prevalence ----------
std_w = {}
for ag in ["18-44", "45-64", "65+"]:
    for sx in [1, 2]:
        m = (b["agegrp"] == ag) & (b["SEX"] == sx)
        std_w[(ag, sx)] = b.loc[m, "PERWT24F"].sum() / b["PERWT24F"].sum()

def layer_std(sub, wcol, var):
    crude = 100 * wprop(pos_array(sub[var], var), sub[wcol].values)
    std = 0.0
    for (ag, sx), wt in std_w.items():
        m = (sub["agegrp"] == ag) & (sub["SEX"] == sx)
        g = sub[m]
        if len(g) == 0:
            continue
        pos = pos_array(g[var], var)
        if np.isnan(pos).all():
            continue
        std += wt * 100 * wprop(pos, g[wcol].values)
    return crude, std

std_rows = []
for var, lab in OUTCOMES:
    cc, cs = layer_std(case, "PERWT24F", var)
    kc, ks = layer_std(ctrl, "PERWT24F", var)
    std_rows.append({"outcome": lab, "case_crude_pct": round(cc, 1), "case_std_pct": round(cs, 1),
                     "ctrl_crude_pct": round(kc, 1), "ctrl_std_pct": round(ks, 1)})
std_df = pd.DataFrame(std_rows)
std_df.to_csv(os.path.join(AN, "en_standardized.csv"), index=False, encoding="utf-8-sig")
print("\n=== Standardized prevalence ===")
print(std_df.to_string(index=False))

# ---------- C. OOP detail ----------
def oop_block(sub, wcol, xcol, rxcol=None, inccol=None, label=""):
    x = pd.to_numeric(sub[xcol], errors="coerce")
    x = x.where(~x.isin(MISS))
    pos = x[x > 0]
    row = {"layer": label, "n": len(sub),
           "median": round(float(x.median()), 1) if x.notna().any() else np.nan,
           "q1": round(float(x.quantile(0.25)), 1) if x.notna().any() else np.nan,
           "q3": round(float(x.quantile(0.75)), 1) if x.notna().any() else np.nan,
           "weighted_mean": round(float(np.average(x.dropna(), weights=sub.loc[x.dropna().index, wcol])), 1),
           "zero_pct": round(100 * np.average((x == 0).astype(float), weights=sub[wcol]), 1)}
    if rxcol and rxcol in sub.columns:
        rx = pd.to_numeric(sub[rxcol], errors="coerce"); rx = rx.where(~rx.isin(MISS))
        row["rx_selfpay_median_pos"] = round(float(rx[rx > 0].median()), 1) if (rx > 0).any() else np.nan
    if inccol and inccol in sub.columns:
        inc = pd.to_numeric(sub[inccol], errors="coerce"); inc = inc.where(~inc.isin(MISS) & (inc > 0))
        br = (x / inc).replace([np.inf, -np.inf], np.nan)
        row["burden_ratio_median"] = round(float(br.median()), 3)
    return row

oop_rows = [
    oop_block(case, "PERWT24F", "TOTSLF24", "RXSLF24", "FAMINC24", "Personal — Cases"),
    oop_block(ctrl, "PERWT24F", "TOTSLF24", "RXSLF24", "FAMINC24", "Personal — Controls"),
]
# family layer
fam = pd.read_csv(os.path.join(AN, "family_analytic.csv"))
fam["case"] = fam["case_family"] == 1
fcase = fam[fam["case"]]; fctrl = fam[~fam["case"]]
for sub, lab in [(fcase, "Family — Case families"), (fctrl, "Family — Control families")]:
    x = sub["fam_oop"]; inc = pd.to_numeric(sub["fam_inc"], errors="coerce")
    inc = inc.where(~inc.isin(MISS) & (inc > 0))
    br = (x / inc).replace([np.inf, -np.inf], np.nan)
    oop_rows.append({
        "layer": lab, "n": len(sub),
        "median": round(float(x.median()), 1), "q1": round(float(x.quantile(0.25)), 1),
        "q3": round(float(x.quantile(0.75)), 1),
        "weighted_mean": round(float(np.average(x, weights=sub["FAMWT24F"])), 1),
        "zero_pct": round(100 * np.average((x == 0).astype(float), weights=sub["FAMWT24F"]), 1),
        "rx_selfpay_median_pos": np.nan, "burden_ratio_median": round(float(br.median()), 3)})
oop_df = pd.DataFrame(oop_rows)
oop_df.to_csv(os.path.join(AN, "en_oop_detail.csv"), index=False, encoding="utf-8-sig")
print("\n=== OOP detail ===")
print(oop_df.to_string(index=False))

# ---------- D. missingness ----------
miss_rows = []
for var, lab in OUTCOMES:
    x = b[var]
    reserved = x.isin(MISS)
    miss_rows.append({"variable": lab, "n_total": len(x), "n_valid": int((~reserved).sum()),
                      "n_missing": int(reserved.sum()), "pct_missing": round(100 * reserved.mean(), 1)})
for var, lab in [("AGE24X", "Age"), ("SEX", "Sex"), ("RACETHX", "Race/ethnicity"),
                 ("INSURC24", "Insurance"), ("POVCAT24", "Poverty category"), ("EDUCYR", "Education years"),
                 ("MARRY24X", "Marital status"), ("REGION24", "Region"), ("EMPST42", "Employment"),
                 ("TOTSLF24", "Personal OOP"), ("FAMINC24", "Family income")]:
    x = b[var]; reserved = x.isin(MISS)
    miss_rows.append({"variable": lab, "n_total": len(x), "n_valid": int((~reserved).sum()),
                      "n_missing": int(reserved.sum()), "pct_missing": round(100 * reserved.mean(), 1)})
miss_df = pd.DataFrame(miss_rows)
miss_df.to_csv(os.path.join(AN, "en_missingness.csv"), index=False, encoding="utf-8-sig")
print("\n=== Missingness ===")
print(miss_df.to_string(index=False))

# ---------- E. sensitivity: stone / BPH / main2 excl overlap ----------
sens_groups = {
    "Stone only": (b["stone"] == 1) & (b["bph"] == 0) & (b["cancer"] == 0),
    "BPH only": (b["bph"] == 1) & (b["stone"] == 0) & (b["cancer"] == 0),
    "Both stone & BPH (overlap)": (b["stone"] == 1) & (b["bph"] == 1) & (b["cancer"] == 0),
    "Main2 (all cases)": b["case"],
}
sens_rows = []
for gname, cond in sens_groups.items():
    d = b[cond]
    for var, lab in OUTCOMES:
        pos = pos_array(d[var], var)
        sens_rows.append({"group": gname, "outcome": lab, "n": len(d),
                          "positive": int(np.nansum(pos)),
                          "weighted_pct": round(100 * wprop(pos, d["PERWT24F"].values), 1)})
sens_df = pd.DataFrame(sens_rows)
sens_df.to_csv(os.path.join(AN, "en_sensitivity.csv"), index=False, encoding="utf-8-sig")
print("\n=== Sensitivity ===")
print(sens_df.to_string(index=False))

print("\nSAVED enhanced CSVs in", AN)
