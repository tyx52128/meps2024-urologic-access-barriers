# -*- coding: utf-8 -*-
"""
01 分析样本构建与三病 treated 人数 / 链接率登记
切口 A · MEPS 2024 横断面
口径来源：锁定版 SAP V4 + 补充页 + 第六轮修订页 + 第七轮收口页
"""
import pandas as pd
import numpy as np
import os, json

RAW = r"D:\date\MEPS"
OUT = r"C:\Users\Administrator\Doubao\chats\2026-12-20\new-chat-1\analysis"
os.makedirs(OUT, exist_ok=True)

# ---------- 1. 读入（convert_categoricals=False：保留原始数值编码，避免值标签被读成字符串）----------
h256 = pd.read_stata(os.path.join(RAW, "h256.dta"), convert_categoricals=False)
h255 = pd.read_stata(os.path.join(RAW, "H255.dta"), convert_categoricals=False)
h254i = pd.read_stata(os.path.join(RAW, "h254if1.dta"), convert_categoricals=False)

print("HC-256:", h256.shape, " HC-255:", h255.shape, " HC-254I:", h254i.shape)

# ---------- 2. 成人个人分析样本 ----------
h256["age"] = pd.to_numeric(h256["AGE24X"], errors="coerce")
adult = h256[(h256["age"] >= 18) & (h256["PERWT24F"] > 0)].copy()
print("成人且正个人权重:", len(adult))

# 肿瘤标识（CANCERDX: 1 YES）
adult["cancer"] = (adult["CANCERDX"] == 1).astype(int)

# ---------- 3. 疾病分组（CCSR1X）----------
DISEASES = {
    "stone":  ("GEN005", "Kidney/ureteral stone (N20)"),
    "bph":    ("GEN012", "BPH (N40)"),
    "uti":    ("GEN004", "UTI (N39/N30)"),
    "ui":     ("GEN008", "Urinary incontinence (R32)"),
    "ed":     ("GEN014", "Erectile dysfunction (N52)"),
    "pop":    ("GEN020", "Pelvic organ prolapse (N81)"),
}
MAIN = ["stone", "bph", "uti"]

# 255 链接核验：CONDIDX 是否在 254I
linked_cond = set(h254i["CONDIDX"])
h255["linked"] = h255["CONDIDX"].isin(linked_cond)

# 人 × 疾病 标记
person_disease = pd.DataFrame({"DUPERSID": adult["DUPERSID"].unique()})
for key, (lab, desc) in DISEASES.items():
    ids = set(h255.loc[h255["CCSR1X"] == lab, "DUPERSID"])
    person_disease[key] = person_disease["DUPERSID"].isin(ids).astype(int)

adult = adult.merge(person_disease, on="DUPERSID", how="left")
for key in DISEASES:
    adult[key] = adult[key].fillna(0).astype(int)

# 主病任一阳性
adult["main_any"] = adult[MAIN].max(axis=1)

# ---------- 4. 分疾病登记 ----------
rows = []
for key, (lab, desc) in DISEASES.items():
    recs = h255[h255["CCSR1X"] == lab]
    n_rec = len(recs)
    n_linked_rec = int(recs["linked"].sum())
    persons = set(recs["DUPERSID"])
    # 限定到成人正权重样本
    persons_adult = persons & set(adult["DUPERSID"])
    sub = adult[adult[key] == 1]
    n_p = len(sub)
    n_p_weighted = int(round(sub["PERWT24F"].sum()))
    n_cancer = int(sub["cancer"].sum())
    # 分事件类型链接人数（按 254I 中该 CONDIDX 对应 EVENTYPE）
    ev = h254i[h254i["CONDIDX"].isin(set(recs["CONDIDX"]))]
    ev_persons = {int(et): int(ev[ev["EVENTYPE"] == et]["DUPERSID"].nunique()) for et in sorted(ev["EVENTYPE"].unique())}
    rows.append({
        "disease": key, "CCSR1X": lab, "desc": desc,
        "records": n_rec, "linked_records": n_linked_rec,
        "persons_unweighted": n_p, "persons_weighted": n_p_weighted,
        "cancer_persons": n_cancer,
        "ev_persons": json.dumps(ev_persons, ensure_ascii=False),
    })

reg = pd.DataFrame(rows)
print("\n=== 分疾病登记（成人正权重样本内）===")
print(reg[["disease", "CCSR1X", "records", "linked_records", "persons_unweighted",
           "persons_weighted", "cancer_persons"]].to_string(index=False))

# ---------- 5. 多病共存 ----------
main_sub = adult[adult["main_any"] == 1]
n_multi = int((main_sub[MAIN].sum(axis=1) >= 2).sum())
print("\n主分析任一三病成人(未加权):", len(main_sub), " 加权:", int(round(main_sub["PERWT24F"].sum())))
print("≥2 主病人数(未加权):", n_multi)
for a in MAIN:
    for b in MAIN:
        if a < b:
            ov = int(((main_sub[a] == 1) & (main_sub[b] == 1)).sum())
            print(f"  重叠 {a} & {b}: {ov}")

# ---------- 6. 对照样本 ----------
control = adult[(adult["main_any"] == 0) & (adult["cancer"] == 0)]
print("\n对照(无三病且无肿瘤, 未加权):", len(control), " 加权:", int(round(control["PERWT24F"].sum())))

# ---------- 7. 结石 treated 子集 / 交互层粗算 ----------
stone = adult[adult["stone"] == 1]
print("\n结石 treated 子集(未加权):", len(stone), " 加权:", int(round(stone["PERWT24F"].sum())))

# 保存底表（仅保留分析需要的列，避免体积过大）
keep = ["DUPERSID", "DUID", "FAMID24", "PERWT24F", "FAMWT24F", "VARSTR", "VARPSU",
        "age", "SEX", "RACETHX", "MARRY24X", "EDUCYR", "EMPST42", "INSURC24",
        "POVCAT24", "POVLEV24", "FAMINC24", "TTLP24X", "cancer",
        "stone", "bph", "uti", "ui", "ed", "pop", "main_any"]
keep = [c for c in keep if c in adult.columns]
adult[keep].to_csv(os.path.join(OUT, "analytic_base.csv"), index=False)
reg.to_csv(os.path.join(OUT, "disease_register.csv"), index=False)
print("\n已保存 analytic_base.csv / disease_register.csv")
