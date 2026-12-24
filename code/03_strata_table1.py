# -*- coding: utf-8 -*-
"""
03 两病主分析人群 + 亚组样本量 + EPV 粗算 + Table 1 加权描述（描述性，不做推断检验）
"""
import pandas as pd
import numpy as np
import os, json

RAW = r"D:\date\MEPS"
OUT = r"C:\Users\Administrator\Doubao\chats\2026-12-20\new-chat-1\analysis"
MISSING = {-1, -2, -7, -8, -10, -15}

h = pd.read_stata(os.path.join(RAW, "h256.dta"), convert_categoricals=False)
c = pd.read_stata(os.path.join(RAW, "H255.dta"), convert_categoricals=False)

h["age"] = pd.to_numeric(h["AGE24X"], errors="coerce")
adult = h[(h["age"] >= 18) & (h["PERWT24F"] > 0)].copy()

DISEASES = {"stone": "GEN005", "bph": "GEN012", "uti": "GEN004",
            "ui": "GEN008", "ed": "GEN014", "pop": "GEN020"}
for key, lab in DISEASES.items():
    ids = set(c.loc[c["CCSR1X"] == lab, "DUPERSID"])
    adult[key] = adult["DUPERSID"].isin(ids).astype(int)
adult["cancer"] = (adult["CANCERDX"] == 1).astype(int)

# 主分析：结石 + BPH（UTI 已判据降补充）
adult["main2"] = ((adult["stone"] == 1) | (adult["bph"] == 1)).astype(int)
main2 = adult[(adult["main2"] == 1) & (adult["cancer"] == 0)].copy()
control = adult[(adult["main2"] == 0) & (adult["cancer"] == 0)].copy()

print("成人正权重:", len(adult))
print("两病主分析(无肿瘤):", len(main2), " 加权:", int(round(main2["PERWT24F"].sum())))
print("  结石:", (main2["stone"] == 1).sum(), " BPH:", (main2["bph"] == 1).sum(),
      " 重叠:", ((main2["stone"] == 1) & (main2["bph"] == 1)).sum())
print("对照(无两病无肿瘤):", len(control), " 加权:", int(round(control["PERWT24F"].sum())))

# ---------- 亚组样本量（交互层 ≥30 判定，未加权）----------
def strata_table(df, label):
    rows = []
    # 年龄组
    df = df.copy()
    df["agegrp"] = pd.cut(df["age"], [18, 44, 64, 200], labels=["18-44", "45-64", "65+"], right=True)
    for col, label_col in [("agegrp", "年龄组"), ("SEX", "性别"), ("RACETHX", "种族族裔"),
                          ("INSURC24", "保险类型"), ("POVCAT24", "贫困层级")]:
        vc = df[col].value_counts(dropna=False)
        for k, v in vc.items():
            rows.append({"sample": label, "strata_var": label_col, "level": str(k), "n": int(v)})
    return rows

strata = strata_table(main2, "main2") + strata_table(control, "control")
strata_df = pd.DataFrame(strata)
strata_df.to_csv(os.path.join(OUT, "strata_sample_size.csv"), index=False)

# ---------- 结局阳性数与 EPV 粗算 ----------
OUTCOMES = {
    "PROBPY42": "bill_prob_pay",
    "CRFMPY42": "bills_over_time",
    "PYUNBL42": "unable_pay",
    "MEDDEBT42": "medical_debt",
    "DLAYCA42": "delay_care",
    "AFRDCA42": "afford_care",
    "DLAYPM42": "delay_rx",
    "AFRDPM42": "afford_rx",
}
epv_rows = []
for v, name in OUTCOMES.items():
    s = pd.to_numeric(main2[v], errors="coerce")
    valid = s[~s.isin(MISSING)]
    if v == "MEDDEBT42":
        pos = valid.isin([1,2,3,4,5,6,7]).sum()
    else:
        pos = (valid == 1).sum()
    # 粗估参数 p：年龄1+性别1+种族4+婚姻3+教育1+就业2+保险5+贫困4+慢病计数1 ≈ 22（占位，实际按模型哑变量数）
    p_est = 22
    epv_rows.append({"outcome": name, "variable": v, "valid_n": int(len(valid)),
                     "positive": int(pos), "epv_rough_p22": round(pos / p_est, 1),
                     "note": "p 为粗估占位；实际 EPV=最小组别阳性/实际哑变量+交互项数"})
epv_df = pd.DataFrame(epv_rows)
epv_df.to_csv(os.path.join(OUT, "epv_rough.csv"), index=False)
print("\n=== 两病人群结局阳性 / EPV 粗算(p≈22) ===")
print(epv_df.to_string(index=False))

# ---------- Table 1 加权描述 ----------
def w_prop(df, col, val):
    w = df["PERWT24F"]
    mask = pd.to_numeric(df[col], errors="coerce").isin(MISSING) | df[col].isna()
    d = df[~mask]
    ww = d["PERWT24F"]
    return round(100 * ww[d[col] == val].sum() / ww.sum(), 1)

def w_mean(df, col):
    d = df[~pd.to_numeric(df[col], errors="coerce").isin(MISSING)]
    return round(np.average(d[col], weights=d["PERWT24F"]), 1)

groups = {"stone": main2[main2["stone"] == 1], "bph": main2[main2["bph"] == 1],
          "main2": main2, "control": control}
t1 = []
for gname, gdf in groups.items():
    row = {"group": gname, "n_unweighted": len(gdf), "n_weighted": int(round(gdf["PERWT24F"].sum())),
           "age_mean": w_mean(gdf, "age"),
           "female_pct": w_prop(gdf, "SEX", 2),
           "hispanic_pct": w_prop(gdf, "RACETHX", 1),
           "white_pct": w_prop(gdf, "RACETHX", 2), "black_pct": w_prop(gdf, "RACETHX", 3),
           "asian_pct": w_prop(gdf, "RACETHX", 4),
           "private_pct": w_prop(gdf, "INSURC24", 1),
           "public_pct": w_prop(gdf, "INSURC24", 2),
           "uninsured_pct": w_prop(gdf, "INSURC24", 3),
           "poor_pct": w_prop(gdf, "POVCAT24", 1),
           "edu_years_mean": w_mean(gdf, "EDUCYR")}
    t1.append(row)
t1_df = pd.DataFrame(t1)
t1_df.to_csv(os.path.join(OUT, "table1_descriptive.csv"), index=False)
print("\n=== Table 1 加权描述 ===")
print(t1_df.to_string(index=False))

# ---------- 慢病计数（PE 段 DX，排除 CANCERDX）----------
DX = ["HIBPDX", "CHDDX", "ANGIDX", "MIDX", "OHRTDX", "STRKDX", "EMPHDX", "CHOLDX",
      "DIABDX_M18", "ARTHDX", "ASTHDX", "CHBRON31", "JTPAIN31_M18"]
DX = [x for x in DX if x in adult.columns]
for d in DX:
    adult[d + "_b"] = (pd.to_numeric(adult[d], errors="coerce") == 1).astype(int)
adult["chronic_count"] = adult[[d + "_b" for d in DX]].sum(axis=1)
main2 = adult[(adult["main2"] == 1) & (adult["cancer"] == 0)]
print("\n慢病计数(主病人群) 均值(加权):", round(np.average(main2["chronic_count"], weights=main2["PERWT24F"]), 2))

# 保存更新底表
adult.to_csv(os.path.join(OUT, "analytic_base_v2.csv"), index=False)
print("\n已保存 strata_sample_size / epv_rough / table1_descriptive / analytic_base_v2")
