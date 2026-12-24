# -*- coding: utf-8 -*-
"""
15 个人层亚组描述表（hypothesis-generating，EPV 不足不做推断检验）
分层：年龄组 / 性别 / 保险汇总 / 贫困层级；患病组 main2 与对照分别报告。
输出: subgroup_table.csv
"""
import os
import pandas as pd
import numpy as np

SRC = r"C:\Users\Administrator\Doubao\chats\2026-12-20\new-chat-1\analysis\analytic_base_v2.csv"
OUT = r"C:\Users\Administrator\Doubao\chats\2026-12-20\new-chat-1\analysis"
MISS = {-1, -2, -7, -8, -10, -15}

b = pd.read_csv(SRC)
b = b[b["PERWT24F"] > 0].copy()
b["agegrp"] = pd.cut(b["age"], [17, 44, 64, 200], labels=["18-44", "45-64", "65+"])

def ins_cat(x):
    if pd.isna(x): return np.nan
    if x in (1, 5): return "私人"
    if x in (2, 4, 6): return "公共"
    if x in (3, 7, 8): return "无保险"
    return np.nan
b["ins_cat"] = b["INSURC24"].map(ins_cat)

OUTCOMES = [("PROBPY42", "账单困难"), ("CRFMPY42", "账单分期"),
            ("MEDDEBT42", "医疗债务"), ("DLAYCA42", "延误就医"),
            ("AFRDCA42", "付不起就医"), ("DLAYPM42", "延误处方药"),
            ("AFRDPM42", "付不起处方药")]

def wprop(cond, w):
    m = cond.notna(); return np.average(cond[m].astype(float), weights=w[m])

rows = []
for group, d in [("两病组", b[(b["main2"] == 1) & (b["cancer"] == 0)]),
                 ("对照", b[(b["main2"] == 0) & (b["cancer"] == 0)])]:
    for strat_var, strat_name in [("agegrp", "年龄组"), ("SEX", "性别"),
                                  ("ins_cat", "保险"), ("POVCAT24", "贫困层级")]:
        for level, g in d.groupby(strat_var, observed=True):
            if pd.isna(level): continue
            w = g["PERWT24F"].values
            xoop = pd.to_numeric(g["TOTSLF24"], errors="coerce")
            row = {"group": group, "stratum": strat_name, "level": str(level),
                   "n": len(g), "weighted_n": int(round(w.sum())),
                   "oop_median_positive": round(float(xoop[xoop > 0].median()), 1) if (xoop > 0).any() else np.nan}
            for var, lab in OUTCOMES:
                x = g[var].where(~g[var].isin(MISS)); mm = x.notna()
                cond = pd.Series(np.nan, index=g.index)
                cond[mm] = (x[mm] >= 1).astype(float) if var == "MEDDEBT42" else (x[mm] == 1).astype(float)
                row[lab + "_pct"] = round(100 * wprop(cond, w), 1)
            rows.append(row)

out = pd.DataFrame(rows)
out.to_csv(os.path.join(OUT, "subgroup_table.csv"), index=False, encoding="utf-8-sig")
print(out.to_string(index=False))
print("\nSAVED subgroup_table.csv 行数:", len(out))
