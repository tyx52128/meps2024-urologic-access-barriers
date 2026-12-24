# -*- coding: utf-8 -*-
"""
79 合并冻结粗 OR 与锁定 aOR，生成 Table 2（个人）/ Table 3（家庭）数据 CSV。
粗 OR 点估计与 CI 以冻结 en_crude_or.csv 为准；复合结局粗 OR 取 77 锁定模型。
aOR/CI/p/EPV 取 locked_individual_or.csv / locked_family_or.csv。
加权阳性比例取冻结 en_fig2 / en_personal_outcomes / en_family_level。
"""
import os, csv
import pandas as pd

AN = r"C:\Users\Administrator\Doubao\chats\2026-12-20\new-chat-1\analysis"

def load(name):
    return pd.read_csv(os.path.join(AN, name))

crude = load("en_crude_or.csv")
ind = load("locked_individual_or.csv")
fam = load("locked_family_or.csv")
fig2 = load("en_fig2.csv")
pers = load("en_personal_outcomes.csv")
famlv = load("en_family_level.csv")

# 个人加权比例（fig2 七结局 + outcomes 复合）
VAR2LAB = {
    "PROBPY42": "Difficulty paying bills",
    "CRFMPY42": "Bills paid in installments",
    "MEDDEBT42": "Medical debt",
    "DLAYCA42": "Delayed medical care",
    "AFRDCA42": "Could not afford medical care",
    "DLAYPM42": "Delayed prescription medicines",
    "AFRDPM42": "Could not afford medicines",
}
case_pct, ctrl_pct = {}, {}
for _, r in fig2.iterrows():
    lab = VAR2LAB.get(r["variable"], r["outcome"])
    case_pct[lab] = r["case_pct"]
    ctrl_pct[lab] = r["control_pct"]
COMP = "Any access barrier (composite, primary)"
for _, r in pers[pers["line"] == "Composite"].iterrows():
    if r["group"] == "Cases":
        case_pct[COMP] = r["weighted_pct"]
    else:
        ctrl_pct[COMP] = r["weighted_pct"]

# 冻结粗 OR 索引
crude_idx = {(r["layer"], r["outcome"]): r for _, r in crude.iterrows()}

IND_LABEL = {
    "PROBPY42": "Difficulty paying bills",
    "CRFMPY42": "Bills paid in installments",
    "MEDDEBT42": "Medical debt",
    "DLAYCA42": "Delayed medical care",
    "AFRDCA42": "Could not afford medical care",
    "DLAYPM42": "Delayed prescription medicines",
    "AFRDPM42": "Could not afford medicines",
    "COMP": "Any access barrier (composite, primary)",
}

ind_rows = []
for _, r in ind.iterrows():
    lab = r["outcome"]
    cr = crude_idx.get(("Individual", lab))
    if cr is not None:
        c_or, c_lo, c_hi = cr["crude_or"], cr["ci_low"], cr["ci_high"]
    else:  # 复合结局，取锁定粗 OR
        c_or, c_lo, c_hi = r["crude_or"], r["crude_lo"], r["crude_hi"]
    ind_rows.append({
        "outcome": lab, "primary": r["primary"], "n": r["n"],
        "case_pos": r["case_pos"], "ctrl_pos": r["ctrl_pos"],
        "case_pct": case_pct.get(lab, ""), "ctrl_pct": ctrl_pct.get(lab, ""),
        "crude_or": c_or, "crude_lo": c_lo, "crude_hi": c_hi,
        "adj_or": r["adj_or"], "adj_lo": r["adj_lo"], "adj_hi": r["adj_hi"],
        "p_case": r["p_case"], "epv": r["epv"], "sig": r["sig"],
        "note": cr["note"] if cr is not None else ""})
ind_df = pd.DataFrame(ind_rows)
ind_df.to_csv(os.path.join(AN, "locked_or_table_ind.csv"), index=False, encoding="utf-8-sig")

# 家庭加权比例
fcase = famlv[famlv["sample"] == "Case families"].iloc[0]
fctrl = famlv[famlv["sample"] == "Control families"].iloc[0]
FAM_MAP = {
    "Difficulty paying bills": ("PROBPY42_pct", "PROBPY42_pos"),
    "Bills paid in installments": ("CRFMPY42_pct", "CRFMPY42_pos"),
    "Medical debt": ("MEDDEBT42_pct", "MEDDEBT42_pos"),
    "Unable to pay bills (supplementary)": ("PYUNBL42_pct", "PYUNBL42_pos"),
}
fam_rows = []
for _, r in fam.iterrows():
    lab = r["outcome"]
    cr = crude_idx.get(("Family", lab))
    pc, pn = FAM_MAP[lab]
    fam_rows.append({
        "outcome": lab, "primary": r["primary"], "n": r["n"],
        "case_pos": r["case_pos"], "ctrl_pos": r["ctrl_pos"],
        "case_pct": fcase[pc], "ctrl_pct": fctrl[pc],
        "crude_or": cr["crude_or"], "crude_lo": cr["ci_low"], "crude_hi": cr["ci_high"],
        "adj_or": r["adj_or"], "adj_lo": r["adj_lo"], "adj_hi": r["adj_hi"],
        "p_case": r["p_case"], "epv": r["epv"], "sig": r["sig"],
        "note": cr["note"]})
fam_df = pd.DataFrame(fam_rows)
fam_df.to_csv(os.path.join(AN, "locked_or_table_fam.csv"), index=False, encoding="utf-8-sig")

print("=== INDIVIDUAL ===")
print(ind_df[["outcome","case_pos","ctrl_pos","case_pct","ctrl_pct","crude_or","crude_lo","crude_hi","adj_or","adj_lo","adj_hi","p_case","epv"]].to_string(index=False))
print("\n=== FAMILY ===")
print(fam_df[["outcome","case_pos","ctrl_pos","case_pct","ctrl_pct","crude_or","crude_lo","crude_hi","adj_or","adj_lo","adj_hi","p_case","epv"]].to_string(index=False))
print("\nSAVED locked_or_table_ind.csv / locked_or_table_fam.csv")
