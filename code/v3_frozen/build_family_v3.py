# -*- coding: utf-8 -*-
"""
重建冻结家庭底表 family_base_v3.csv（MEPS 2024）
修正：
 1) 全成员（含儿童）：family_size=FAMSZE24；female_pct 用全部成员 SEX；保险构成含儿童；OOP/Rx 汇总全成员。
 2) 家庭层结局先把保留码转 NA 再聚合，修复 {2,-7/-8} 被误判阳性。
 3) PYUNBL42 总体口径：-1(不适用=无账单困难) 视为阴性 0；仅当全为缺失保留码才 NA。
 4) 增加 fam_has_cancer（含>=1 名癌症成人），供家庭主分析排除与敏感性。
病例家庭：含>=1 名 main2(stone/bph 且 cancer=0) 成人；对照：无 main2 成员。
"""
import pandas as pd, numpy as np, os
RAW = r"<MEPS_RAW_DIR>\h256.dta"
AN  = r"<WORK_ROOT>\analysis"
OUT = r"<WORK_ROOT>\<AUDIT_DIR>"
MISS={-1,-2,-7,-8,-10,-15}

# 成人病例/癌症标志来自已冻结个人底表（stone/bph/cancer 派生）
b0=pd.read_csv(os.path.join(AN,"analytic_base_v2.csv"),
               usecols=["DUID","FAMID24","DUPERSID","PERWT24F","stone","bph","cancer"])
b0=b0[b0.PERWT24F>0]
for k in ["DUID","FAMID24","DUPERSID"]:
    b0[k]=b0[k].astype(str)
b0["main2"]=((b0.stone==1)|(b0.bph==1))&(b0.cancer==0)
person_flag=b0[["DUID","FAMID24","DUPERSID","main2","cancer"]].copy()

cols=["DUID","FAMID24","DUPERSID","FAMWT24F","PERWT24F","AGE24X","SEX","INSURC24","REFRL24X",
      "FAMINC24","FAMSZE24","TOTSLF24","RXSLF24","PROBPY42","CRFMPY42","MEDDEBT42","PYUNBL42"]
h=pd.read_stata(RAW,convert_categoricals=False,columns=cols)
for k in ["DUID","FAMID24","DUPERSID"]:
    h[k]=h[k].astype(str)
h["age"]=pd.to_numeric(h.AGE24X,errors="coerce")
h["is_adult"]=h.age>=18
for c in ["TOTSLF24","RXSLF24","FAMINC24","PROBPY42","CRFMPY42","MEDDEBT42","PYUNBL42",
          "INSURC24","SEX","REFRL24X","FAMSZE24"]:
    h[c]=pd.to_numeric(h[c],errors="coerce")
h=h.merge(person_flag,on=["DUID","FAMID24","DUPERSID"],how="left")
# 仅成人有病例/癌症派生；儿童 main2/cancer 为 NaN -> 0（儿童不可能是成人病例）
h["main2"]=h.main2.fillna(0).astype(int)
h["cancer"]=h.cancer.fillna(0).astype(int)

def ins_class(x):
    if pd.isna(x): return np.nan
    if x in (1,5): return "priv"
    if x in (2,4,6): return "publ"
    if x in (3,7,8): return "unins"
    return np.nan
h["ins_cls"]=h.INSURC24.map(ins_class)

def fam_hardship(s, debt=False):
    v=[x for x in s if x not in MISS and not pd.isna(x)]
    if len(v)==0: return np.nan
    if debt: return int(any(x>=1 for x in v))
    if any(x==1 for x in v): return 1
    return 2  # 有有效回答且无1 => 否(2)

def pyunbl_overall(s):
    # 1=无力支付；2=能支付；-1=不适用(无账单困难) 视为0；其余保留码缺失
    v=[x for x in s if not pd.isna(x)]
    if any(x==1 for x in v): return 1
    if any(x in (2,-1) for x in v): return 0
    return np.nan

rows=[]
for (duid,famid),g in h.groupby(["DUID","FAMID24"],sort=False):
    adults=g[g.is_adult]
    # 家庭分析资格：至少一名成人 PERWT>0 且 FAMWT>0（与原 13 脚本一致）
    if not ((adults.PERWT24F>0).any() and (g.FAMWT24F>0).any()):
        continue
    ref=adults[adults.REFRL24X==1]
    ref=ref.iloc[0] if len(ref) else adults.iloc[0]
    ins=g.ins_cls.dropna().tolist()
    # 英文 code 供 R factor；中文标签：AnyUninsured=含无保险成员(参照), AllPublic=全员公共,
    # AllPrivate=全员私人, Mixed=私人公共混合
    if "unins" in ins: ins_cat="AnyUninsured"
    elif len(ins)==0: ins_cat=np.nan
    elif all(x=="priv" for x in ins): ins_cat="AllPrivate"
    elif all(x=="publ" for x in ins): ins_cat="AllPublic"
    else: ins_cat="Mixed"
    case=int((g.main2==1).any())
    n_case=int((g.main2==1).sum())
    fam_cancer=int((g.cancer==1).any())
    rows.append({
        "DUID":duid,"FAMID24":famid,
        "FAMWT24F":float(g.FAMWT24F.iloc[0]),"VARSTR":g.VARSTR.iloc[0] if "VARSTR" in g else np.nan,
        "VARPSU":g.VARPSU.iloc[0] if "VARPSU" in g else np.nan,
        "case_family":case,"n_case_adult":n_case,"fam_has_cancer":fam_cancer,
        "fam_size":float(g.FAMSZE24.iloc[0]),"n_all":len(g),"n_adult":int(g.is_adult.sum()),
        "n_child":int((~g.is_adult).sum()),
        "female_pct":round(float((g.SEX==2).mean()),3),
        "ref_age":ref.age,"ref_sex":ref.SEX,"ref_race":ref.RACETHX if "RACETHX" in ref else np.nan,
        "ref_edu":ref.EDUCYR if "EDUCYR" in ref else np.nan,
        "fam_inc":ref.FAMINC24 if pd.notna(ref.FAMINC24) and ref.FAMINC24 not in MISS else g.FAMINC24.dropna().iloc[0] if g.FAMINC24.dropna().size else np.nan,
        "ins_cat":ins_cat,
        "oop_all":float(g.TOTSLF24.sum(skipna=True)),
        "oop_adult":float(adults.TOTSLF24.sum(skipna=True)),
        "rx_all":float(g.RXSLF24.sum(skipna=True)),
        "PROBPY42_fam":fam_hardship(g.PROBPY42),
        "CRFMPY42_fam":fam_hardship(g.CRFMPY42),
        "MEDDEBT42_fam":fam_hardship(g.MEDDEBT42,debt=True),
        "PYUNBL42_overall":pyunbl_overall(g.PYUNBL42),
    })
fam=pd.DataFrame(rows)
# VARSTR/VARPSU 不在 h 列（在 h256 有，需补读）——下面用 merge 从原 family_analytic 取
old=pd.read_csv(os.path.join(AN,"family_analytic.csv"),usecols=["DUID","FAMID24","VARSTR","VARPSU","povcat"])
for k in ["DUID","FAMID24"]:
    old[k]=old[k].astype(str)
fam=fam.drop(columns=["VARSTR","VARPSU"]).merge(old,on=["DUID","FAMID24"],how="left")
fam.to_csv(os.path.join(OUT,"family_base_v3.csv"),index=False,encoding="utf-8-sig")

def wprop(cond,w):
    m=cond.notna()
    return 100*np.average(cond[m].astype(float),weights=w[m])
print("家庭总数:",len(fam)," case:",int(fam.case_family.sum())," ctrl:",int((fam.case_family==0).sum()))
print("含癌症家庭:",int(fam.fam_has_cancer.sum()),
      "| 病例中:",int(fam[fam.case_family==1].fam_has_cancer.sum()),
      " 对照中:",int(fam[fam.case_family==0].fam_has_cancer.sum()))
ex=fam[fam.fam_has_cancer==0]
print("排除癌症后:",len(ex)," case:",int(ex.case_family.sum())," ctrl:",int((ex.case_family==0).sum()))
for cf in [1,0]:
    d=ex[ex.case_family==cf]; w=d.FAMWT24F
    print(f"\n[主分析 无癌症] case={cf} n={len(d)} 加权={w.sum():.0f}")
    for v in ["PROBPY42_fam","CRFMPY42_fam","MEDDEBT42_fam","PYUNBL42_overall"]:
        print(f"   {v:18s} 阳性{int((d[v]==1).sum()):4d}  加权%={wprop(d[v]==1,w):.2f}  有效n={int(d[v].notna().sum())}")
    print(f"   oop_all 未加权中位={d.oop_all.median():.0f} 加权均值={np.average(d.oop_all,weights=w):.1f}")
print("\n保险构成(主分析):")
print(pd.crosstab(ex.case_family,ex.ins_cat,normalize="index").round(3))
print("DONE")
