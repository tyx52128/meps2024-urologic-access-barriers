# -*- coding: utf-8 -*-
"""
13 家庭层汇总与关联分析（MEPS 2024，降级定位：描述 + 极简调整；交互/亚组 hypothesis-generating）
输入: analytic_base_v2.csv（成人 PERWT24F>0）
输出: family_analytic.csv（家庭级底表）、family_level_table.csv（家庭层描述）
口径:
  家庭键 DUID+FAMID24；家庭权重 FAMWT24F；设计 VARSTR/VARPSU
  病例家庭：含 ≥1 名 main2=1 且 cancer=0 成人；对照家庭：无 main2 成员且 cancer=0
  保险归类 私人={1,5} 公共={2,4,6} 无保险={3,7,8}
  缺失编码 {-1,-2,-7,-8,-10,-15} 转缺失；TOTSLF24 无负值/保留编码（已核验）
"""
import os, json
import pandas as pd
import numpy as np

SRC = r"C:\Users\Administrator\Doubao\chats\2026-12-20\new-chat-1\analysis\analytic_base_v2.csv"
OUT = r"C:\Users\Administrator\Doubao\chats\2026-12-20\new-chat-1\analysis"
MISS = {-1, -2, -7, -8, -10, -15}

b = pd.read_csv(SRC)
b = b[(b["PERWT24F"] > 0) & (b["FAMWT24F"] > 0)].copy()

# 缺失编码转 NaN
for cc in ["SEX", "RACETHX", "INSURC24", "POVCAT24", "EDUCYR", "AGE24X",
           "FAMINC24", "TOTSLF24", "REFRL24X"]:
    b.loc[b[cc].isin(MISS), cc] = np.nan

def ins_class(x):
    if pd.isna(x):
        return np.nan
    if x in (1, 5):
        return "priv"
    if x in (2, 4, 6):
        return "publ"
    if x in (3, 7, 8):
        return "unins"
    return np.nan

b["ins_class"] = b["INSURC24"].map(ins_class)

def fam_flag(s, debt=False):
    vals = [x for x in s if not pd.isna(x)]
    if len(vals) == 0:
        return np.nan
    if debt:
        return int(any(x >= 1 for x in vals))
    if all(v == vals[0] for v in vals):
        return int(vals[0])
    return 1  # 1/2 并存：any-adult 报告困难=1

rows = []
for (duid, fam), g in b.groupby(["DUID", "FAMID24"]):
    ref = g[g["REFRL24X"] == 1]
    ref = ref.iloc[0] if len(ref) else g.iloc[0]
    ins = g["ins_class"].dropna().tolist()
    if "unins" in ins:
        ins_cat = "含无保险成员"
    elif len(ins) == 0:
        ins_cat = np.nan
    elif all(x == "priv" for x in ins):
        ins_cat = "全员私人"
    elif all(x == "publ" for x in ins):
        ins_cat = "全员公共"
    else:
        ins_cat = "私人公共混合"

    case = int(((g["main2"] == 1) & (g["cancer"] == 0)).any())
    n_case = int(((g["main2"] == 1) & (g["cancer"] == 0)).sum())
    rows.append({
        "DUID": duid, "FAMID24": fam,
        "FAMWT24F": g["FAMWT24F"].iloc[0],
        "VARSTR": g["VARSTR"].iloc[0], "VARPSU": g["VARPSU"].iloc[0],
        "family_size": len(g),
        "fam_size_code": g["FAMSZE24"].iloc[0],
        "fam_inc": ref["FAMINC24"] if not pd.isna(ref["FAMINC24"]) else g["FAMINC24"].median(),
        "povcat": ref["POVCAT24"] if not pd.isna(ref["POVCAT24"]) else g["POVCAT24"].median(),
        "ref_age": ref["AGE24X"], "ref_sex": ref["SEX"], "ref_race": ref["RACETHX"],
        "ref_edu": ref["EDUCYR"],
        "n_case_adults": n_case,
        "female_pct": round((g["SEX"] == 2).mean(), 3),
        "fam_oop": float(g["TOTSLF24"].sum()),
        "ins_cat": ins_cat,
        "case_family": case,
        "PROBPY42_fam": fam_flag(g["PROBPY42"]),
        "CRFMPY42_fam": fam_flag(g["CRFMPY42"]),
        "PYUNBL42_fam": fam_flag(g["PYUNBL42"]),
        "MEDDEBT42_fam": fam_flag(g["MEDDEBT42"], debt=True),
    })

fam = pd.DataFrame(rows)
fam.to_csv(os.path.join(OUT, "family_analytic.csv"), index=False, encoding="utf-8-sig")

# ---------- 家庭层描述 ----------
def wmean(x, w):
    m = x.notna(); return np.average(x[m], weights=w[m])

def wprop(cond, w):
    m = cond.notna(); return np.average(cond[m].astype(float), weights=w[m])

case = fam[fam["case_family"] == 1]
ctrl = fam[fam["case_family"] == 0]
print("家庭层：病例家庭", len(case), "加权", int(round(case["FAMWT24F"].sum())),
      "| 对照家庭", len(ctrl), "加权", int(round(ctrl["FAMWT24F"].sum())))

OUTCOMES = [("PROBPY42_fam", "付账单困难"), ("CRFMPY42_fam", "账单分期支付"),
            ("MEDDEBT42_fam", "有医疗债务"), ("PYUNBL42_fam", "无力付账单(备注)")]

desc = []
for label, d in [("病例家庭", case), ("对照家庭", ctrl)]:
    w = d["FAMWT24F"].values
    row = {"sample": label, "n_family": len(d), "weighted_family": int(round(w.sum())),
           "mean_size": round(wmean(d["family_size"], w), 2),
           "median_oop": round(float(d["fam_oop"].median()), 1),
           "mean_ref_age": round(wmean(d["ref_age"], w), 1)}
    for cat in ["全员私人", "全员公共", "私人公共混合", "含无保险成员"]:
        row[f"ins_{cat}"] = round(100 * wprop(d["ins_cat"] == cat, w), 1)
    for v, lab in OUTCOMES:
        row[v + "_pct"] = round(100 * wprop(d[v] == 1, w), 1)
        row[v + "_pos"] = int((d[v] == 1).sum())
    desc.append(row)

desc_df = pd.DataFrame(desc)
desc_df.to_csv(os.path.join(OUT, "family_level_table.csv"), index=False, encoding="utf-8-sig")
print("\n=== 家庭层描述 ===")
print(desc_df.to_string(index=False))

# ---------- 家庭层 EPV 粗算 ----------
p_est = 17
epv_rows = []
for v, lab in OUTCOMES:
    pos = int((case[v] == 1).sum())
    epv_rows.append({"outcome": lab, "variable": v, "case_families": len(case),
                     "positive": pos, "epv_rough_p17": round(pos / p_est, 1),
                     "note": "家庭层粗估占位；EPV=阳性家庭/实际参数(哑变量+交互项)"})
epv_df = pd.DataFrame(epv_rows)
epv_df.to_csv(os.path.join(OUT, "family_epv.csv"), index=False, encoding="utf-8-sig")
print("\n=== 家庭层 EPV 粗算 ===")
print(epv_df.to_string(index=False))

# 家庭保险构成分布（病例/对照）
print("\n=== 家庭保险构成（加权 %）===")
for label, d in [("病例", case), ("对照", ctrl)]:
    w = d["FAMWT24F"].values
    print(label, {c: round(100 * wprop(d["ins_cat"] == c, w), 1)
                  for c in ["全员私人", "全员公共", "私人公共混合", "含无保险成员"]})

print("\nSAVED family_analytic.csv / family_level_table.csv / family_epv.csv")
