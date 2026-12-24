# -*- coding: utf-8 -*-
"""
14 个人层可及性三线结局 + 个人/家庭 OOP 描述（MEPS 2024）
口径：EPV 不足，仅加权描述；不拟合推断性多变量模型，不做交互检验。
输出: outcomes_oop_table.csv；family_oop_summary.csv
"""
import os
import pandas as pd
import numpy as np

SRC = r"C:\Users\Administrator\Doubao\chats\2026-12-20\new-chat-1\analysis\analytic_base_v2.csv"
FSRC = r"C:\Users\Administrator\Doubao\chats\2026-12-20\new-chat-1\analysis\family_analytic.csv"
OUT = r"C:\Users\Administrator\Doubao\chats\2026-12-20\new-chat-1\analysis"
MISS = {-1, -2, -7, -8, -10, -15}

b = pd.read_csv(SRC)
b = b[b["PERWT24F"] > 0].copy()
main2 = b[(b["main2"] == 1) & (b["cancer"] == 0)]
ctrl = b[(b["main2"] == 0) & (b["cancer"] == 0)]

ACCESS = [
    ("DLAYCA42", "延误就医（医疗）"),
    ("AFRDCA42", "付不起就医（医疗）"),
    ("DLAYPM42", "延误处方药"),
    ("AFRDPM42", "付不起处方药"),
]

def wprop(cond, w):
    m = cond.notna(); return np.average(cond[m].astype(float), weights=w[m])

rows = []
# 复合可及性障碍：任一可及性条目阳性
for lab, d in [("两病组", main2), ("对照", ctrl)]:
    w = d["PERWT24F"].values
    any_bar = pd.Series(False, index=d.index)
    for var, _ in ACCESS:
        x = d[var].where(~d[var].isin(MISS))
        any_bar = any_bar | (x == 1).fillna(False)
    valid_any = d[[v for v, _ in ACCESS]].notna().any(axis=1)
    rows.append({"group": lab, "outcome": "复合可及性障碍（任一）", "line": "复合",
                 "valid_n": int(valid_any.sum()), "positive_n": int(any_bar.sum()),
                 "weighted_pct": round(100 * wprop(any_bar, w), 1)})
    for var, name in ACCESS:
        x = d[var].where(~d[var].isin(MISS)); m = x.notna()
        cond = pd.Series(np.nan, index=d.index)
        cond[m] = (x[m] == 1).astype(float)
        line = "医疗" if var in ("DLAYCA42", "AFRDCA42") else "处方药"
        rows.append({"group": lab, "outcome": name, "line": line,
                     "valid_n": int(m.sum()), "positive_n": int((x[m] == 1).sum()),
                     "weighted_pct": round(100 * wprop(cond, w), 1)})

# OOP 描述
for lab, d in [("两病组", main2), ("对照", ctrl)]:
    x = pd.to_numeric(d["TOTSLF24"], errors="coerce"); w = d["PERWT24F"]
    pos = x[x > 0]
    rows.append({"group": lab, "outcome": "个人自付支出（OOP）", "line": "支出",
                 "valid_n": int(x.notna().sum()), "positive_n": int((x > 0).sum()),
                 "weighted_pct": round(100 * np.average((x > 0).astype(float), weights=w), 1),
                 "oop_median_positive": round(float(pos.median()), 1),
                 "oop_weighted_mean": round(float(np.average(x, weights=w)), 1),
                 "oop_zero_pct": round(100 * np.average((x == 0).astype(float), weights=w), 1)})

out = pd.DataFrame(rows)
out.to_csv(os.path.join(OUT, "outcomes_oop_table.csv"), index=False, encoding="utf-8-sig")
print(out.to_string(index=False))

# 家庭 OOP 汇总
fam = pd.read_csv(FSRC)
frows = []
for lab, d in [("病例家庭", fam[fam["case_family"] == 1]), ("对照家庭", fam[fam["case_family"] == 0])]:
    w = d["FAMWT24F"].values; x = d["fam_oop"]; pos = x[x > 0]
    frows.append({"group": lab, "n_family": len(d), "weighted_family": int(round(w.sum())),
                  "oop_median": round(float(x.median()), 1),
                  "oop_median_positive": round(float(pos.median()), 1),
                  "oop_weighted_mean": round(float(np.average(x, weights=w)), 1),
                  "zero_oop_pct": round(100 * np.average((x == 0).astype(float), weights=w), 1)})
fout = pd.DataFrame(frows)
fout.to_csv(os.path.join(OUT, "family_oop_summary.csv"), index=False, encoding="utf-8-sig")
print("\n=== 家庭 OOP ===")
print(fout.to_string(index=False))
