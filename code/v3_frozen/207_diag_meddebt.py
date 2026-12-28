# -*- coding: utf-8 -*-
"""诊断 MEDDEBT42 原始编码与家庭聚合差异（204 出现 7157 mismatch）。只读。"""
import pandas as pd, numpy as np, os
RAW=r"<MEPS_RAW_DIR>\h256.dta"
AU =r"<WORK_ROOT>\<AUDIT_DIR>"
MISS={-1,-2,-7,-8,-10,-15}
h=pd.read_stata(RAW,convert_categoricals=False,
    columns=["DUID","FAMID24","DUPERSID","MEDDEBT42","PROBPY42","CRFMPY42","PYUNBL42"])
for k in ["DUID","FAMID24","DUPERSID"]: h[k]=h[k].astype(str)
print("MEDDEBT42 dtype:",h.MEDDEBT42.dtype)
print("raw MEDDEBT42 value_counts(dropna=False):")
print(h.MEDDEBT42.value_counts(dropna=False).sort_index())
for c in ["PROBPY42","CRFMPY42","PYUNBL42"]:
    print(c, h[c].value_counts(dropna=False).sort_index().to_dict())

fb=pd.read_csv(os.path.join(AU,"family_base_v3.csv"),dtype={"DUID":str,"FAMID24":str})
print("\nfamily_base MEDDEBT42_fam:",fb.MEDDEBT42_fam.value_counts(dropna=False).sort_index().to_dict())

def debt(s):
    v=[x for x in s if pd.notna(x) and x not in MISS]
    if not v: return np.nan
    return 1 if any(x>=1 for x in v) else 2
agg=h.groupby(["DUID","FAMID24"],sort=False).MEDDEBT42.apply(debt).rename("rebuilt")
m=fb[["DUID","FAMID24","MEDDEBT42_fam"]].merge(agg.reset_index(),on=["DUID","FAMID24"],how="left")
print("\ncrosstab fb(rows) vs rebuilt(cols):")
print(pd.crosstab(m.MEDDEBT42_fam,m.rebuilt,dropna=False))
mm=m[m.MEDDEBT42_fam!=m.rebuilt]
print("mismatch n:",len(mm))
for _,r in mm.head(8).iterrows():
    mem=h[(h.DUID==r.DUID)&(h.FAMID24==r.FAMID24)]
    print(f"  {r.DUID}/{r.FAMID24} fb={r.MEDDEBT42_fam!r} rebuild={r.rebuilt!r} raw={list(mem.MEDDEBT42)}")

# 用“成员中是否存在 1”与“是否存在 >=1”两种口径对比 fb
def debt_eq1(s):
    v=[x for x in s if pd.notna(x) and x not in MISS]
    if not v: return np.nan
    return 1 if any(x==1 for x in v) else 2
agg1=h.groupby(["DUID","FAMID24"],sort=False).MEDDEBT42.apply(debt_eq1).rename("rebuilt_eq1")
m2=fb[["DUID","FAMID24","MEDDEBT42_fam"]].merge(agg1.reset_index(),on=["DUID","FAMID24"],how="left")
print("\n[eq1口径] mismatch:",int((m2.MEDDEBT42_fam!=m2.rebuilt_eq1).sum()))
print(pd.crosstab(m2.MEDDEBT42_fam,m2.rebuilt_eq1,dropna=False))
