# -*- coding: utf-8 -*-
"""
切口 A · MEPS 2024 第 1 周探索性跑数（描述性 + 样本量诊断，不跑推断性主模型）
输入: D:\\date\\MEPS\\raw 下 h256.dta / H255.dta / h254if1.dta
输出: analysis 目录下 CSV 结果表；屏幕打印核对口径
口径依据: 锁定版 SAP（V4 + 补充页 + 第六轮修订页 + 第七轮收口页）
"""
import os
import pandas as pd
import numpy as np

RAW = r"D:\date\MEPS\raw"
OUT = r"C:\Users\Administrator\Doubao\chats\2026-12-20\new-chat-1\analysis"
os.makedirs(OUT, exist_ok=True)

# ---------- 1. 加载 ----------
h256 = pd.read_stata(os.path.join(RAW, "h256.dta"), convert_categoricals=False)
h255 = pd.read_stata(os.path.join(RAW, "H255.dta"), convert_categoricals=False)
lnk = pd.read_stata(os.path.join(RAW, "h254if1.dta"), convert_categoricals=False)

print("=== 1. 维度与键核对 ===")
print("HC-256:", h256.shape, "| DUPERSID 唯一:", h256["DUPERSID"].nunique())
print("HC-255:", h255.shape, "| CONDIDX 唯一:", h255["CONDIDX"].nunique())
print("HC-254I:", lnk.shape, "| CONDIDX 唯一:", lnk["CONDIDX"].nunique(),
      "| EVNTIDX 唯一:", lnk["EVNTIDX"].nunique())

# 权重与方差变量在位检查
need256 = ["DUPERSID", "PERWT24F", "FAMWT24F", "VARSTR", "VARPSU"]
miss = [v for v in need256 if v not in h256.columns]
print("HC-256 缺失变量:", miss if miss else "无")
print("PERWT24F>0:", int((h256["PERWT24F"] > 0).sum()),
      "| FAMWT24F>0 记录:", int((h256["FAMWT24F"] > 0).sum()),
      "| 正家庭权重户数(DUID+FAMID24):",
      h256[h256["FAMWT24F"] > 0][["DUID", "FAMID24"]].drop_duplicates().shape[0])

# ---------- 2. 链接事件数 per CONDIDX ----------
ev = lnk.groupby("CONDIDX").size().rename("n_events")
d = h255.merge(ev, on="CONDIDX", how="left")
d["n_events"] = d["n_events"].fillna(0).astype(int)

# 255 记录均为 current condition（链接到 2024 事件）；核验链接覆盖
linked = set(lnk["CONDIDX"])
d["linked"] = d["CONDIDX"].isin(linked)
print("\n=== 2. 条件-事件链接覆盖 ===")
print("255 记录链接到事件:", int(d["linked"].sum()), "/", len(d))

# ---------- 3. 疾病标签映射（2024 HC-255 实测 CCSR1X） ----------
LABELS = {
    "GEN004": "UTI (N30/N39)",
    "GEN005": "Kidney/ureter stone (N20)",
    "GEN012": "BPH (N40)",
    "GEN008": "Urinary incontinence (R32)",
    "GEN014": "ED, organic/neurogenic (N52)",
    "GEN020": "Pelvic organ prolapse (N81)",
    "GEN007": "Other bladder disorder (N32)",
    "GEN016": "Other/prostate disorder (N42)",
}
MAIN = ["GEN004", "GEN005", "GEN012"]

rows = []
for lab, name in LABELS.items():
    s = d[d["CCSR1X"] == lab]
    persons = s["DUPERSID"].nunique()
    w = s.drop_duplicates("DUPERSID")["PERWT24F"].sum()
    rows.append({
        "CCSR1X": lab, "label": name,
        "records": len(s), "persons": persons,
        "weighted_persons": round(w, 0),
        "mean_events_per_condition": round(s["n_events"].mean(), 2),
    })
res = pd.DataFrame(rows)
print("\n=== 3. 分疾病记录数 / 去重人数 / 加权人数 / 人均链接事件 ===")
print(res.to_string(index=False))
res.to_csv(os.path.join(OUT, "01_disease_counts.csv"), index=False, encoding="utf-8-sig")

# ---------- 4. 三病总体与多病共存 ----------
main_d = d[d["CCSR1X"].isin(MAIN)]
any3_persons = main_d["DUPERSID"].nunique()
nlab_per_person = main_d.groupby("DUPERSID")["CCSR1X"].nunique()
multi_persons = int((nlab_per_person >= 2).sum())
print("\n=== 4. 三病总体（任一 UTI/Stone/BPH）===")
print("任一三病去重成人:", any3_persons)
print(">=2 三病标签（多病共存单列）:", multi_persons)

# ---------- 5. UTI 构成判据 ----------
uti = d[d["CCSR1X"] == "GEN004"].copy()
uti["icd3"] = uti["ICD10CDX"].astype(str).str[:3]
upper = uti["icd3"].isin(["N10", "N11", "N12", "N13"])
n30 = uti["icd3"] == "N30"
n39 = uti["icd3"] == "N39"
print("\n=== 5. UTI(GEN004) 构成（未加权记录；PUF 仅 3 位 ICD）===")
print("UTI 记录:", len(uti), "| 去重人数:", uti["DUPERSID"].nunique())
print("N30 膀胱炎:", int(n30.sum()), f"({n30.mean()*100:.1f}%)")
print("N39 其他泌尿系:", int(n39.sum()), f"({n39.mean()*100:.1f}%)")
print("上尿路 N10-N12/N13.6:", int(upper.sum()), f"({upper.mean()*100:.1f}%)")
print("其他编码:", int((~n30 & ~n39 & ~upper).sum()))

# ---------- 6. hardship 四变量有效样本与缺失率（HC-256） ----------
HARD = ["PROBPY42", "CRFMPY42", "PYUNBL42", "MEDDEBT42"]
print("\n=== 6. 财务困难变量样本与缺失（HC-256，全样本）===")
hrows = []
for v in HARD:
    if v not in h256.columns:
        hrows.append({"var": v, "present": False}); continue
    x = h256[v]
    reserved = x.isin([-1, -2, -7, -8, -10, -15])
    valid = ~reserved
    hrows.append({
        "var": v, "present": True,
        "n_total": int(len(x)),
        "n_valid": int(valid.sum()),
        "pct_valid": round(valid.mean() * 100, 1),
        "n_reserved": int(reserved.sum()),
        "value_counts": dict(x.value_counts().sort_index()),
    })
    print(v, "有效:", int(valid.sum()), f"({valid.mean()*100:.1f}%)",
          "| 保留编码:", dict(x[reserved].value_counts().sort_index()))
pd.DataFrame([{k: v for k, v in r.items() if k != "value_counts"} for r in hrows]
             ).to_csv(os.path.join(OUT, "02_hardship_sample.csv"), index=False, encoding="utf-8-sig")

# 家庭内一致性：同 DUID+FAMID24 内 PROBPY42 取值是否唯一
fam = h256.dropna(subset=["PROBPY42"])
nuniq = fam.groupby(["DUID", "FAMID24"])["PROBPY42"].nunique()
print("\n家庭内 PROBPY42 取值不一致的家庭数:", int((nuniq > 1).sum()), "/", len(nuniq))

# ---------- 7. 可及性条目在位与排除口径 ----------
ACC = ["HAVEUS42", "DLAYCA42", "AFRDCA42", "DLAYPM42", "AFRDPM42"]
print("\n=== 7. 可及性条目在位检查 ===")
for v in ACC:
    print(v, "在位" if v in h256.columns else "缺失",
          "| ACCELI42=-1 排除" if "ACCELI42" in h256.columns else "")
if "ACCELI42" in h256.columns:
    print("ACCELI42=-1 人数:", int((h256["ACCELI42"] == -1).sum()))

# ---------- 8. 收入变量分布 ----------
print("\n=== 8. 收入变量核对 ===")
for v in ["POVCAT24", "POVLEV24", "FAMINC24", "TTLP24X"]:
    if v in h256.columns:
        print(v, "min:", h256[v].min(), "max:", h256[v].max(),
              "<=0 人数:", int((h256[v] <= 0).sum()))
print("\n完成。结果表已写入:", OUT)
