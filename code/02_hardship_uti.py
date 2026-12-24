# -*- coding: utf-8 -*-
"""
02 hardship 样本诊断 + UTI 分层判据 + 家庭困难变量去重派生
口径：锁定版 SAP V4 / 补充页 / 第六轮修订页 / 第七轮收口页
"""
import pandas as pd
import numpy as np
import os, json

RAW = r"D:\date\MEPS"
OUT = r"C:\Users\Administrator\Doubao\chats\2026-12-20\new-chat-1\analysis"
os.makedirs(OUT, exist_ok=True)

MISSING = {-1, -2, -7, -8, -10, -15}

h = pd.read_stata(os.path.join(RAW, "h256.dta"), convert_categoricals=False)
c = pd.read_stata(os.path.join(RAW, "H255.dta"), convert_categoricals=False)

# ---------- 成人正权重样本 ----------
h["age"] = pd.to_numeric(h["AGE24X"], errors="coerce")
adult = h[(h["age"] >= 18) & (h["PERWT24F"] > 0)].copy()

# 疾病标记
DISEASES = {"stone": "GEN005", "bph": "GEN012", "uti": "GEN004",
            "ui": "GEN008", "ed": "GEN014", "pop": "GEN020"}
for key, lab in DISEASES.items():
    ids = set(c.loc[c["CCSR1X"] == lab, "DUPERSID"])
    adult[key] = adult["DUPERSID"].isin(ids).astype(int)
adult["cancer"] = (adult["CANCERDX"] == 1).astype(int)
MAIN = ["stone", "bph", "uti"]
adult["main_any"] = adult[MAIN].max(axis=1)

# 主分析人群：三病任一 且 无肿瘤
main = adult[(adult["main_any"] == 1) & (adult["cancer"] == 0)].copy()
print("成人正权重:", len(adult), " 主分析人群(无肿瘤):", len(main))

# ---------- 结局变量诊断 ----------
HARD = ["PROBPY42", "CRFMPY42", "PYUNBL42", "MEDDEBT42"]
ACCESS = ["DLAYCA42", "AFRDCA42", "DLAYPM42", "AFRDPM42"]

def diag(df, label):
    rows = []
    for v in HARD + ACCESS:
        s = pd.to_numeric(df[v], errors="coerce")
        n = len(s)
        miss = s.isin(MISSING).sum()
        valid = n - miss
        if v == "MEDDEBT42":
            pos = s.isin([1, 2, 3, 4, 5, 6, 7]).sum()
        else:
            pos = (s == 1).sum()
        rows.append({"sample": label, "variable": v, "n": n, "valid": int(valid),
                     "missing": int(miss), "missing_rate": round(miss / n, 3),
                     "positive": int(pos), "positive_rate_valid": round(pos / valid, 3) if valid else np.nan})
    return rows

rows = diag(adult, "all_adult") + diag(main, "main_nocancer")
for d in MAIN:
    sub = main[main[d] == 1]
    rows += diag(sub, d)

diag_df = pd.DataFrame(rows)
diag_df.to_csv(os.path.join(OUT, "hardship_access_diagnosis.csv"), index=False)
print("\n=== 主分析人群结局诊断 ===")
print(diag_df[diag_df["sample"] == "main_nocancer"].to_string(index=False))

# ---------- 家庭困难变量去重派生 ----------
fam = adult[adult["FAMWT24F"] > 0].copy()
fam_keys = ["DUID", "FAMID24"]

def family_flag(s):
    vals = [x for x in s if x not in MISSING]
    if len(vals) == 0:
        return np.nan
    if all(v == vals[0] for v in vals):
        return vals[0]
    # 真正 1 与 2 并存：any-adult = 1
    return 1

fam_derived = fam.groupby(fam_keys).agg(
    PROBPY42_fam=("PROBPY42", family_flag),
    CRFMPY42_fam=("CRFMPY42", family_flag),
    PYUNBL42_fam=("PYUNBL42", family_flag),
    MEDDEBT42_fam=("MEDDEBT42", family_flag),
).reset_index()

for v in HARD:
    fv = v + "_fam"
    valid = fam_derived[fv].notna().sum()
    pos = (fam_derived[fv] == 1).sum() if v != "MEDDEBT42" else fam_derived[fv].isin([1,2,3,4,5,6,7]).sum()
    print(f"家庭层 {v}: 家庭数={len(fam_derived)} 有效={valid} 阳性={pos}")

fam_derived.to_csv(os.path.join(OUT, "family_hardship_derived.csv"), index=False)

# ---------- UTI 分层判据 ----------
u = c[c["CCSR1X"] == "GEN004"]
n_rec = len(u)
n_pers = u["DUPERSID"].nunique()
icd = u["ICD10CDX"].value_counts().to_dict()
n30 = int(icd.get("N30", 0))
n39 = int(icd.get("N39", 0))
upper = u[u["ICD10CDX"].isin(["N10", "N11", "N12", "N136"])]
n_upper = len(upper)
other = n_rec - n30 - n39 - n_upper
uti_rule = {
    "CCSR1X": "GEN004", "records": n_rec, "persons": int(n_pers),
    "N30": n30, "N39": n39, "upper_tract": n_upper, "other": other,
    "pct_N30": round(n30 / n_rec, 3), "pct_N39": round(n39 / n_rec, 3),
    "pct_upper": round(n_upper / n_rec, 3),
    "N39_0_separable_in_PUF": False,
    "judgement": "DEMOTE_TO_SUPPLEMENTARY",
    "reason": "上尿路占比 0%（≤25%）；但 N30 仅 10.4%（<50%），N39 三位编码无法拆分 N39.0/N39.3/N39.4，构成无法可靠解释，按预设判据降补充描述。"
}
with open(os.path.join(OUT, "uti_rule.json"), "w", encoding="utf-8") as f:
    json.dump(uti_rule, f, ensure_ascii=False, indent=2)
print("\n=== UTI 判据 ===")
print(json.dumps(uti_rule, ensure_ascii=False, indent=2))

# ---------- 收入 / OOP 分布 ----------
inc = pd.to_numeric(adult["FAMINC24"], errors="coerce")
ptinc = pd.to_numeric(adult["TTLP24X"], errors="coerce")
oop = pd.to_numeric(adult["TOTSLF24"], errors="coerce")
income_check = {
    "FAMINC24_le0": int((inc <= 0).sum()),
    "TTLP24X_le0": int((ptinc <= 0).sum()),
    "OOP_zero": int((oop == 0).sum()),
    "OOP_positive": int((oop > 0).sum()),
    "OOP_median_positive": float(oop[oop > 0].median()) if (oop > 0).any() else None,
}
with open(os.path.join(OUT, "income_oop_check.json"), "w", encoding="utf-8") as f:
    json.dump(income_check, f, ensure_ascii=False, indent=2)
print("\n=== 收入/OOP ===")
print(json.dumps(income_check, ensure_ascii=False, indent=2))

# ---------- 协变量可用性（底表协变量非缺失）----------
covars = ["age", "SEX", "RACETHX", "MARRY24X", "EDUCYR", "EMPST42", "INSURC24", "POVCAT24"]
print("\n=== 主分析人群协变量缺失检查 ===")
for v in covars:
    if v in main.columns:
        s = pd.to_numeric(main[v], errors="coerce")
        miss = s.isin(MISSING).sum() + s.isna().sum()
        print(f"{v}: n={len(main)} 缺失={miss} 缺失率={round(miss/len(main),3)}")
