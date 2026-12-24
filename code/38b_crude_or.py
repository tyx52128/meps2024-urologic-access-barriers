# -*- coding: utf-8 -*-
"""
38b Crude unadjusted odds ratios, survey-weighted with PSU-cluster robust SE (MEPS 2024).
Scope: single binary predictor (case vs control); NO multivariable adjustment (EPV insufficient).
Design: weights PERWT24F / FAMWT24F; cluster variance by VARPSU (MEPS PSU), strata VARSTR.
Fallback: Woolf logit interval if the clustered GLM does not converge / separates.
Output: en_crude_or.csv
"""
import os, warnings
import numpy as np
import pandas as pd
import statsmodels.api as sm
import statsmodels.formula.api as smf

warnings.filterwarnings("ignore")
AN = r"C:\Users\Administrator\Doubao\chats\2026-12-20\new-chat-1\analysis"
MISS = {-1, -2, -7, -8, -10, -15}

b = pd.read_csv(os.path.join(AN, "analytic_base_v2.csv"))
b = b[b["PERWT24F"] > 0].copy()
b["main2"] = ((b["stone"] == 1) | (b["bph"] == 1)) & (b["cancer"] == 0)
b["case"] = (b["main2"] == 1) & (b["cancer"] == 0)
b = b[b["case"] | ((b["main2"] == 0) & (b["cancer"] == 0))].copy()

IND = [
    ("PROBPY42", "Difficulty paying bills", False),
    ("CRFMPY42", "Bills paid in installments", False),
    ("MEDDEBT42", "Medical debt", True),
    ("DLAYCA42", "Delayed medical care", False),
    ("AFRDCA42", "Could not afford medical care", False),
    ("DLAYPM42", "Delayed prescription medicines", False),
    ("AFRDPM42", "Could not afford medicines", False),
]

def woolf(a, b, c, d):
    """2x2: a=case+, b=case-, c=ctrl+, d=ctrl-; OR and logit Woolf CI."""
    if min(a, b, c, d) <= 0:
        return np.nan, np.nan, np.nan
    OR = (a * d) / (b * c)
    se = np.sqrt(1 / a + 1 / b + 1 / c + 1 / d)
    return OR, np.exp(np.log(OR) - 1.96 * se), np.exp(np.log(OR) + 1.96 * se)

rows = []
def fit_layer(d, wcol, group_col, var, label, ge1, layer):
    x = d[var].where(~d[var].isin(MISS))
    y = np.where(np.isnan(x.astype(float)), np.nan,
                 (x.astype(float) >= 1) if ge1 else (x.astype(float) == 1))
    dd = pd.DataFrame({"y": y, "case": d[group_col].astype(int), "w": d[wcol],
                      "psu": d["VARPSU"]})
    dd = dd.dropna(subset=["y"])
    a = int(((dd.case == 1) & (dd.y == 1)).sum())
    bn = int(((dd.case == 1) & (dd.y == 0)).sum())
    c = int(((dd.case == 0) & (dd.y == 1)).sum())
    ddn = int(((dd.case == 0) & (dd.y == 0)).sum())
    note = ""
    OR = lo = hi = np.nan
    if a < 5 or c < 5:
        note = "Fewer than 5 events in a group; estimate unstable, CI very wide"
        OR, lo, hi = woolf(a, bn, c, ddn)
    else:
        try:
            mod = smf.glm("y ~ case", data=dd, family=sm.families.Binomial(),
                          freq_weights=dd["w"])
            fit = mod.fit(cov_type="cluster", cov_kwds={"groups": dd["psu"]})
            OR = float(np.exp(fit.params["case"]))
            ci = fit.conf_int(alpha=0.05).loc["case"]
            lo, hi = float(np.exp(ci[0])), float(np.exp(ci[1]))
            if not (np.isfinite(OR) and np.isfinite(lo) and np.isfinite(hi)):
                raise ValueError("non-finite estimate")
        except Exception as e:
            import traceback
            traceback.print_exc()
            OR, lo, hi = woolf(a, bn, c, ddn)
            note = f"Cluster GLM failed ({type(e).__name__}); Woolf interval shown"
    rows.append({"layer": layer, "outcome": label, "case_pos": a, "ctrl_pos": c,
                 "crude_or": round(OR, 2) if np.isfinite(OR) else np.nan,
                 "ci_low": round(lo, 2) if np.isfinite(lo) else np.nan,
                 "ci_high": round(hi, 2) if np.isfinite(hi) else np.nan, "note": note})

for var, lab, ge1 in IND:
    fit_layer(b, "PERWT24F", "case", var, lab, ge1, "Individual")

fam = pd.read_csv(os.path.join(AN, "family_analytic.csv"))
fam["case"] = fam["case_family"] == 1
FAM = [
    ("PROBPY42_fam", "Difficulty paying bills"),
    ("CRFMPY42_fam", "Bills paid in installments"),
    ("MEDDEBT42_fam", "Medical debt"),
    ("PYUNBL42_fam", "Unable to pay bills (supplementary)"),
]
for var, lab in FAM:
    fit_layer(fam, "FAMWT24F", "case", var, lab, False, "Family")

out = pd.DataFrame(rows)
out.to_csv(os.path.join(AN, "en_crude_or.csv"), index=False, encoding="utf-8-sig")
print(out.to_string(index=False))
print("\nSAVED en_crude_or.csv")
