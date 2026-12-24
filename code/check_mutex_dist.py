# -*- coding: utf-8 -*-
# 临时复算：就医/用药障碍互斥联合分布（锁定样本口径，77 脚本筛选）。仅核对，不进投稿包。
import pandas as pd, numpy as np, os
AN = r"C:\Users\Administrator\Doubao\chats\2026-12-20\new-chat-1\analysis"
b = pd.read_csv(os.path.join(AN, "analytic_base_v2.csv"), dtype=str)
num = ["PERWT24F", "stone", "bph", "cancer", "DLAYCA42", "AFRDCA42", "DLAYPM42", "AFRDPM42"]
for v in num:
    b[v] = pd.to_numeric(b[v], errors="coerce")
b = b[b["PERWT24F"] > 0].copy()
main2 = ((b["stone"] == 1) | (b["bph"] == 1)) & (b["cancer"] == 0)
case = main2 & (b["cancer"] == 0)
b = b[case | ((main2 == 0) & (b["cancer"] == 0))].copy()
case = case.loc[b.index]

miss = [-1, -2, -7, -8, -10, -15]
def pos(x):
    return x.where(~x.isin(miss), np.nan).eq(1)

care = pos(b["DLAYCA42"]) | pos(b["AFRDCA42"])
med = pos(b["DLAYPM42"]) | pos(b["AFRDPM42"])
valid = ~(care.isna() | med.isna())
b = b[valid].copy(); care = care[valid]; med = med[valid]
case = case[valid]; w = b["PERWT24F"]
print("locked n=", len(b), "weighted=", round(w.sum()),
      "cases=", int(case.sum()), "ctrl=", int((~case).sum()))

cat = np.where(care & med, "Both",
        np.where(care, "Care only",
        np.where(med, "Medication only", "Neither")))
rows = []
for lab, m in [("All", np.ones(len(b), bool)), ("Cases", case), ("Controls", ~case)]:
    wm = w[m]; tm = wm.sum(); cm = cat[m]
    o = pd.DataFrame({"cat": cm, "w": wm}).groupby("cat")["w"].agg(["sum", "count"])
    o["pct"] = o["sum"] / tm * 100
    print("---", lab, "n=", int(m.sum()), "wt=", round(tm))
    print(o.round(2).to_string())
    for k in ["Both", "Care only", "Medication only", "Neither"]:
        rows.append({"layer": lab, "category": k,
                     "n": int(o.loc[k, "count"]), "weighted_n": round(o.loc[k, "sum"]),
                     "weighted_pct": round(o.loc[k, "pct"], 2)})
pd.DataFrame(rows).to_csv(os.path.join(AN, "en_mutex_dist.csv"), index=False)
