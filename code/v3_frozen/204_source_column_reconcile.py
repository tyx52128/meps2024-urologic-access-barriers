# -*- coding: utf-8 -*-
"""
204_source_column_reconcile.py
从原始 h256/H255 独立重建个人底表关键列与家庭底表关键列，与
  analysis/analytic_base_v2.csv（14975 成人）、audit2/family_base_v3.csv（8358 户）
逐行/逐户比对，证明模型与表格输入 100% 可回溯至原始数据。
- 缺失保留码 {-1,-2,-7,-8,-10,-15} 与 NaN 视为等价
- 数值容差：权重/金额 1e-2（浮点累加），比例 1e-3，整数/编码精确
- chronic_count 按 03_strata_table1.py 的 13 个 PE 慢病标志重建（缺失按 0，与旧脚本一致）
- 家庭 povcat 为派生口径，做“参考人 POVCAT24 / 户内最贫困 POVCAT24”定义探测
输出 reconcile_columns_20261226.csv 与控制台摘要。
"""
import pandas as pd, numpy as np, os, sys

RAW = r"<MEPS_RAW_DIR>"
AN  = r"<WORK_ROOT>\analysis"
AU  = r"<WORK_ROOT>\<AUDIT_DIR>"
MISS = {-1,-2,-7,-8,-10,-15}
fails=[]; rows_out=[]

def norm(s):
    x=pd.to_numeric(s,errors="coerce")
    return x.where(~x.isin(MISS))

def cmp_num(layer, col, orig, base, tol=1e-6):
    an=norm(orig); bn=norm(base)
    both_na=an.isna()&bn.isna(); one_na=an.isna()^bn.isna()
    both_v=an.notna()&bn.notna()
    diff=(an-bn).abs()
    val_bad=both_v&(diff>tol)
    mm=int((one_na|val_bad).sum())
    ex=[]
    if mm:
        idx=an.index[one_na|val_bad][:5]
        for i in idx:
            ex.append(f"{i}:orig={an.loc[i]!r},base={bn.loc[i]!r}")
    rows_out.append(dict(layer=layer,column=col,n_both_valid=int(both_v.sum()),
        n_one_side_missing=int(one_na.sum()),n_value_mismatch=int(val_bad.sum()),
        n_total_mismatch=mm,tol=tol,examples=" | ".join(ex)))
    flag="PASS" if mm==0 else "FAIL"
    if mm: fails.append((layer,col,mm))
    print(f"[{flag}] {layer:7s} {col:16s} mismatch={mm} (oneNA={int(one_na.sum())}, val={int(val_bad.sum())})")
    return mm

def cmp_str(layer, col, orig, base):
    ao=orig.astype(str).str.strip(); ab=base.astype(str).str.strip()
    ao=ao.where(orig.notna(),np.nan); ab=ab.where(base.notna(),np.nan)
    both_na=ao.isna()&ab.isna(); one_na=ao.isna()^ab.isna()
    val_bad=(ao!=ab)&ao.notna()&ab.notna()
    mm=int((one_na|val_bad).sum())
    rows_out.append(dict(layer=layer,column=col,n_both_valid=int((ao.notna()&ab.notna()).sum()),
        n_one_side_missing=int(one_na.sum()),n_value_mismatch=int(val_bad.sum()),
        n_total_mismatch=mm,tol="string",examples=""))
    flag="PASS" if mm==0 else "FAIL"
    if mm: fails.append((layer,col,mm))
    print(f"[{flag}] {layer:7s} {col:16s} mismatch={mm}")

# ============ 0. 原始列探测 ============
hcols_needed = ["DUID","FAMID24","DUPERSID","FAMWT24F","PERWT24F","VARSTR","VARPSU",
 "AGE24X","SEX","RACETHX","INSURC24","POVCAT24","FAMINC24","FAMSZE24","REFRL24X",
 "TOTSLF24","RXSLF24","PROBPY42","CRFMPY42","MEDDEBT42","PYUNBL42","DLAYCA42",
 "AFRDCA42","DLAYPM42","AFRDPM42","CANCERDX","EDUCYR","MARRY24X","EMPST42"]
DX=["HIBPDX","CHDDX","ANGIDX","MIDX","OHRTDX","STRKDX","EMPHDX","CHOLDX","DIABDX_M18",
    "ARTHDX","ASTHDX","CHBRON31","JTPAIN31_M18"]
# 用 pandas 读列名（只读 metadata 较快）
try:
    hdr=pd.read_stata(os.path.join(RAW,"h256.dta"),iterator=True).variable_labels()
    allcols=list(hdr.keys())
except Exception:
    allcols=list(pd.read_stata(os.path.join(RAW,"h256.dta"),columns=[],iterator=True)._reader.variable_labels().keys())
regcol = "REGION24" if "REGION24" in allcols else ("REGION24X" if "REGION24X" in allcols else None)
if regcol: hcols_needed.append(regcol)
dx_present=[d for d in DX if d in allcols]
print("REGION column:",regcol,"| DX present:",len(dx_present),"/",len(DX), dx_present)
use_cols=[c for c in hcols_needed+dx_present if c in allcols]
h=pd.read_stata(os.path.join(RAW,"h256.dta"),convert_categoricals=False,columns=use_cols)
for k in ["DUID","FAMID24","DUPERSID"]: h[k]=h[k].astype(str)
h["age"]=pd.to_numeric(h.AGE24X,errors="coerce")

h255=pd.read_stata(os.path.join(RAW,"H255.dta"),convert_categoricals=False,columns=["DUPERSID","CCSR1X"])
stone=set(h255.loc[h255.CCSR1X=="GEN005","DUPERSID"].astype(str))
bph  =set(h255.loc[h255.CCSR1X=="GEN012","DUPERSID"].astype(str))
h["stone"]=h.DUPERSID.isin(stone).astype(int)
h["bph"]  =h.DUPERSID.isin(bph).astype(int)
h["cancer"]=(pd.to_numeric(h.CANCERDX,errors="coerce")==1).astype(int)
for d in dx_present:
    h[d+"_b"]=(pd.to_numeric(h[d],errors="coerce")==1).astype(int)
h["chronic_count"]=h[[d+"_b" for d in dx_present]].sum(axis=1)

def pick(df,name,suf):
    """merge 后同名列带 _o/_v(或 _o/_b) 后缀；优先后缀列，其次原名。"""
    if name+suf in df.columns: return df[name+suf]
    if name in df.columns: return df[name]
    return None

# ============ 1. 个人层 ============
ad=h[(h.age>=18)&(pd.to_numeric(h.PERWT24F,errors="coerce")>0)].copy()
print("\n=== 个人成人正权重底表 ===",len(ad))
v2=pd.read_csv(os.path.join(AN,"analytic_base_v2.csv"),dtype={"DUPERSID":str,"DUID":str,"FAMID24":str})
print("analytic_base_v2 rows:",len(v2)," cols:",v2.shape[1])

# ID 集合
s_orig=set(ad.DUPERSID); s_v2=set(v2.DUPERSID)
print("ID only in orig:",len(s_orig-s_v2)," only in v2:",len(s_v2-s_orig))
rows_out.append(dict(layer="person",column="DUPERSID_set",n_both_valid=len(s_orig&s_v2),
    n_one_side_missing=len(s_orig-s_v2)+len(s_v2-s_orig),n_value_mismatch=0,
    n_total_mismatch=len(s_orig^s_v2),tol="set",examples=""))
if s_orig!=s_v2: fails.append(("person","DUPERSID_set",len(s_orig^s_v2)))

m=ad.merge(v2,on="DUPERSID",how="inner",suffixes=("_o","_v"))
print("merged rows:",len(m))
# (原始列, v2列, 容差)
person_map=[
 ("PERWT24F","PERWT24F",1e-2),("age","age",1e-6),("SEX","SEX",0),("RACETHX","RACETHX",0),
 ("INSURC24","INSURC24",0),("POVCAT24","POVCAT24",0),("chronic_count","chronic_count",0),
 ("stone","stone",0),("bph","bph",0),("cancer","cancer",0),
 ("DLAYCA42","DLAYCA42",0),("AFRDCA42","AFRDCA42",0),("DLAYPM42","DLAYPM42",0),("AFRDPM42","AFRDPM42",0),
 ("TOTSLF24","TOTSLF24",1e-2),("RXSLF24","RXSLF24",1e-2),("FAMINC24","FAMINC24",1e-2),
 ("VARSTR","VARSTR",0),("VARPSU","VARPSU",0),("EDUCYR","EDUCYR",0),("MARRY24X","MARRY24X",0),
 ("EMPST42","EMPST42",0),
]
for oc,vc,tol in person_map:
    ao=pick(m,oc,"_o"); bv=pick(m,vc,"_v")
    if ao is None or bv is None:
        print(f"[SKIP] person {oc}/{vc} 缺失"); continue
    cmp_num("person",vc,ao,bv,tol)
if regcol:
    ao=pick(m,regcol,"_o")
    bv=pick(m,"REGION24","_v")
    if bv is None: bv=pick(m,"REGION24X","_v")
    if ao is not None and bv is not None:
        cmp_num("person","REGION",ao,bv,0)
    else:
        print("[SKIP] person REGION")

# ============ 2. 家庭层（复刻 build_family_v3） ============
print("\n=== 家庭层重建 ===")
def ins_class(x):
    if pd.isna(x): return np.nan
    if x in (1,5): return "priv"
    if x in (2,4,6): return "publ"
    if x in (3,7,8): return "unins"
    return np.nan
h["ins_cls"]=h.INSURC24.map(ins_class)
def fam_hardship(s,debt=False):
    v=[x for x in s if pd.notna(x) and x not in MISS]
    if not v: return np.nan
    if debt:
        # MEDDEBT42: 0=无债务, 1-7=金额档(有债务)；家庭 any>=1 =>1，全员0=>0
        return 1 if any(x>=1 for x in v) else 0
    return 1 if any(x==1 for x in v) else 2
def pyunbl(s):
    v=[x for x in s if pd.notna(x)]
    if any(x==1 for x in v): return 1
    if any(x in (2,-1) for x in v): return 0
    return np.nan

frows=[]
for (duid,famid),g in h.groupby(["DUID","FAMID24"],sort=False):
    adults=g[g.age>=18]
    if not ((adults.PERWT24F>0).any() and (g.FAMWT24F>0).any()): continue
    ref=adults[adults.REFRL24X==1]
    ref=ref.iloc[0] if len(ref) else adults.iloc[0]
    elig=adults.PERWT24F>0  # 与 build_family_v3 / 100 审计一致：仅正权重成人定义病例/癌症
    ins=g.ins_cls.dropna().tolist()
    if "unins" in ins: ins_cat="AnyUninsured"
    elif len(ins)==0: ins_cat=np.nan
    elif all(x=="priv" for x in ins): ins_cat="AllPrivate"
    elif all(x=="publ" for x in ins): ins_cat="AllPublic"
    else: ins_cat="Mixed"
    fam_inc=ref.FAMINC24 if pd.notna(ref.FAMINC24) and ref.FAMINC24 not in MISS else (
        g.FAMINC24.dropna().iloc[0] if g.FAMINC24.dropna().size else np.nan)
    frows.append(dict(DUID=duid,FAMID24=famid,FAMWT24F=g.FAMWT24F.iloc[0],
        VARSTR=g.VARSTR.iloc[0],VARPSU=g.VARPSU.iloc[0],
        case_family=int((elig & (((adults.stone==1)|(adults.bph==1))) & (adults.cancer==0)).any()),
        fam_has_cancer=int((elig & (adults.cancer==1)).any()),
        fam_size=float(g.FAMSZE24.iloc[0]),
        female_pct=round(float((g.SEX==2).mean()),3),
        ref_age=ref.age, fam_inc=fam_inc, ins_cat=ins_cat,
        oop_all=float(g.TOTSLF24.sum(skipna=True)), rx_all=float(g.RXSLF24.sum(skipna=True)),
        PROBPY42_fam=fam_hardship(g.PROBPY42), CRFMPY42_fam=fam_hardship(g.CRFMPY42),
        MEDDEBT42_fam=fam_hardship(g.MEDDEBT42,True), PYUNBL42_overall=pyunbl(g.PYUNBL42),
        pov_ref=ref.POVCAT24,
        pov_min=pd.to_numeric(adults.POVCAT24,errors="coerce").min()))
f=pd.DataFrame(frows)
print("rebuilt families:",len(f))
fb=pd.read_csv(os.path.join(AU,"family_base_v3.csv"),dtype={"DUID":str,"FAMID24":str})
print("family_base_v3 rows:",len(fb))
sf=set(zip(f.DUID,f.FAMID24)); sfb=set(zip(fb.DUID,fb.FAMID24))
print("family keys only orig:",len(sf-sfb)," only base:",len(sfb-sf))
rows_out.append(dict(layer="family",column="DUID_FAMID_set",n_both_valid=len(sf&sfb),
    n_one_side_missing=len(sf^sfb),n_value_mismatch=0,n_total_mismatch=len(sf^sfb),tol="set",examples=""))
if sf!=sfb: fails.append(("family","key_set",len(sf^sfb)))

fm=f.merge(fb,on=["DUID","FAMID24"],how="inner",suffixes=("_o","_b"))
print("merged families:",len(fm))
fam_num=[("FAMWT24F","FAMWT24F",1e-2),("VARSTR","VARSTR",0),("VARPSU","VARPSU",0),
 ("case_family","case_family",0),("fam_has_cancer","fam_has_cancer",0),("fam_size","fam_size",0),
 ("female_pct","female_pct",1e-3),("ref_age","ref_age",0),("fam_inc","fam_inc",1e-2),
 ("oop_all","oop_all",1e-2),("rx_all","rx_all",1e-2),
 ("PROBPY42_fam","PROBPY42_fam",0),("CRFMPY42_fam","CRFMPY42_fam",0),
 ("MEDDEBT42_fam","MEDDEBT42_fam",0),("PYUNBL42_overall","PYUNBL42_overall",0)]
for oc,vc,tol in fam_num:
    ao=pick(fm,oc,"_o"); bv=pick(fm,vc,"_b")
    if ao is None or bv is None:
        print(f"[SKIP] family {oc}/{vc}"); continue
    cmp_num("family",vc,ao,bv,tol)
ao=pick(fm,"ins_cat","_o"); bv=pick(fm,"ins_cat","_b")
if ao is not None and bv is not None:
    cmp_str("family","ins_cat",ao,bv)

# povcat 定义探测（不判 FAIL，报告匹配率）
if "povcat" in fm.columns:
    for cand,label in [("pov_ref","reference-person POVCAT24"),("pov_min","min adult POVCAT24 (most poor)")]:
        a=norm(fm[cand]); b=norm(fm.povcat)
        rate=(a==b).mean()
        print(f"[PROBE] family povcat vs {label}: exact match {rate*100:.2f}%  (n={b.notna().sum()})")
        rows_out.append(dict(layer="family",column="povcat_definition_probe:"+label,
            n_both_valid=int((a.notna()&b.notna()).sum()),n_one_side_missing=0,
            n_value_mismatch=int((a!=b).sum()),n_total_mismatch=int((a!=b).sum()),
            tol="probe",examples=f"match_rate={rate:.4f}"))

# ============ 3. 输出 ============
out=pd.DataFrame(rows_out)
out.to_csv(os.path.join(AU,"reconcile_columns_20261226.csv"),index=False,encoding="utf-8-sig")
print("\n================ SUMMARY ================")
print("column checks:",len(out),"| FAIL items:",len(fails))
for x in fails: print("  FAIL",x)
print("DONE")
