# -*- coding: utf-8 -*-
"""
100_source_audit.py — 端到端独立源头审计（2026-12-26）
直接读原始 h256/H255/h254if1，重建个人队列与家庭聚合，与 v3 冻结 CSV、文稿数字比对。
不使用 analytic_base_v2 的 stone/bph/cancer（仅用其 chronic_count 做基线交叉）。
"""
import pandas as pd, numpy as np, os, hashlib, sys

RAW = r"<MEPS_RAW_DIR>"
AN  = r"<WORK_ROOT>\analysis"
AU  = r"<WORK_ROOT>\<AUDIT_DIR>"
MISS = {-1,-2,-7,-8,-10,-15}
fails=[]; notes=[]
def chk(name, got, exp, tol=None, exact=False):
    ok=False
    if exact: ok = (got==exp)
    elif tol is not None:
        try: ok = abs(float(got)-float(exp))<=tol
        except: ok=False
    else: ok = (got==exp)
    print(f"[{'PASS' if ok else 'FAIL'}] {name}: got={got} exp={exp}")
    if not ok: fails.append((name,got,exp))
def note(s): print("  NOTE:",s); notes.append(s)
def wmean(v,w):
    m=pd.notna(v)
    return 100*np.average(v[m].astype(float),weights=w[m])
def wsum(w): return float(np.sum(w))

# ---------- 0. 文件指纹 ----------
h256p=os.path.join(RAW,"h256.dta")
md5=hashlib.md5(open(h256p,'rb').read()).hexdigest().upper()
chk("h256 MD5", md5, "ABD002F6625CD28D7BF3FD010DAB0E93", exact=True)

# ---------- 1. 读原始 ----------
cols=["DUID","FAMID24","DUPERSID","FAMWT24F","PERWT24F","VARSTR","VARPSU","AGE24X","SEX",
 "RACETHX","INSURC24","POVCAT24","FAMINC24","FAMSZE24","REFRL24X","TOTSLF24","RXSLF24",
 "PROBPY42","CRFMPY42","MEDDEBT42","PYUNBL42","DLAYCA42","AFRDCA42","DLAYPM42","AFRDPM42",
 "ACCELI42","CANCERDX"]
h=pd.read_stata(h256p,convert_categoricals=False,columns=cols)
for c in cols[3:]:
    if c!="DUID" and c!="FAMID24" and c!="DUPERSID":
        h[c]=pd.to_numeric(h[c],errors="coerce")
for k in ["DUID","FAMID24","DUPERSID"]: h[k]=h[k].astype(str)
h["age"]=h.AGE24X
print("h256 rows:",len(h),"| FAMWT>0:",int((h.FAMWT24F>0).sum()),"| PERWT>0:",int((h.PERWT24F>0).sum()))

h255=pd.read_stata(os.path.join(RAW,"H255.dta"),convert_categoricals=False,columns=["DUPERSID","CCSR1X","CONDIDX"])
h254=pd.read_stata(os.path.join(RAW,"h254if1.dta"),convert_categoricals=False,columns=["CONDIDX"])
print("H255 rows:",len(h255),"| H254I rows:",len(h254))

# ---------- 2. 病例（独立从 H255 CCSR1X） ----------
stone_ids=set(h255.loc[h255.CCSR1X=="GEN005","DUPERSID"].astype(str))
bph_ids  =set(h255.loc[h255.CCSR1X=="GEN012","DUPERSID"].astype(str))
uti_ids  =set(h255.loc[h255.CCSR1X=="GEN004","DUPERSID"].astype(str))
h["stone"]=h.DUPERSID.isin(stone_ids).astype(int)
h["bph"]  =h.DUPERSID.isin(bph_ids).astype(int)
h["uti"]  =h.DUPERSID.isin(uti_ids).astype(int)
h["cancer"]=(h.CANCERDX==1).astype(int)

# 链接率（病例相关 CONDIDX 在 H254I）
case_cond=h255[h255.CCSR1X.isin(["GEN005","GEN012"])]
link_set=set(h254.CONDIDX)
link_rate=case_cond.CONDIDX.isin(link_set).mean()
chk("结石/BPH 事件链接率", round(link_rate,4), 1.0, tol=0.0001)

# ---------- 3. 个人队列 ----------
ad=h[(h.age>=18)&(h.PERWT24F>0)].copy()
main2=((ad.stone==1)|(ad.bph==1))&(ad.cancer==0)
ad["case"]=main2.astype(int)
cohort=ad[(ad.case==1)|((main2==False)&(ad.cancer==0))].copy()
print("\n=== 个人队列 ===")
chk("个人 n", len(cohort),12851,exact=True)
chk("病例 n", int(cohort.case.sum()),322,exact=True)
chk("对照 n", int((cohort.case==0).sum()),12529,exact=True)
chk("病例加权", round(wsum(cohort.loc[cohort.case==1,'PERWT24F'])),4800257,tol=1)
chk("对照加权", round(wsum(cohort.loc[cohort.case==0,'PERWT24F'])),229102899,tol=1)
# UTI 留在对照
uti_ctrl=int(((cohort.case==0)&(cohort.uti==1)).sum())
note(f"对照中 UTI(GEN004) 阳性人数={uti_ctrl}（未从对照排除；文稿仅声明 UTI 为描述性）")
# 其他泌尿疾病在对照
for lab,ids in [("UI GEN008",set(h255.loc[h255.CCSR1X=="GEN008","DUPERSID"].astype(str))),
                ("ED GEN014",set(h255.loc[h255.CCSR1X=="GEN014","DUPERSID"].astype(str))),
                ("POP GEN020",set(h255.loc[h255.CCSR1X=="GEN020","DUPERSID"].astype(str)))]:
    n=int(((cohort.case==0)&(cohort.DUPERSID.isin(ids))).sum())
    note(f"对照中 {lab} 人数={n}")

# ---------- 4. 个人结局 ----------
acc=["DLAYCA42","AFRDCA42","DLAYPM42","AFRDPM42"]
def clean(s):
    x=pd.to_numeric(s,errors="coerce")
    return x.where(~x.isin(MISS))
for v in acc: cohort[v+"_c"]=clean(cohort[v])
n_miss={v:int(cohort[v+"_c"].isna().sum()) for v in acc}
print("\n=== 个人结局缺失(保留码/NA) ===",n_miss)
chk("DLAYCA 总缺失",n_miss["DLAYCA42"],44,exact=True)
chk("AFRDCA 总缺失",n_miss["AFRDCA42"],32,exact=True)
chk("DLAYPM 总缺失",n_miss["DLAYPM42"],24,exact=True)
chk("AFRDPM 总缺失",n_miss["AFRDPM42"],28,exact=True)
chk("DLAYCA 缺失%",round(100*44/12851,2),0.34,tol=0.005)
chk("AFRDCA 缺失%",round(100*32/12851,2),0.25,tol=0.005)
chk("DLAYPM 缺失%",round(100*24/12851,2),0.19,tol=0.005)
chk("AFRDPM 缺失%",round(100*28/12851,2),0.22,tol=0.005)
allmiss=cohort[[v+"_c" for v in acc]].isna().all(axis=1)
chk("四条全缺失",int(allmiss.sum()),14,exact=True)
acceli_m1=int((allmiss & (cohort.ACCELI42==-1)).sum())
note(f"全缺失中 ACCELI42=-1(不符合AC资格)={acceli_m1}")
mx=(cohort[[v+"_c" for v in acc]]==1).sum(axis=1)
valid=cohort[[v+"_c" for v in acc]].notna().any(axis=1)
cohort["COMP"]=np.where(valid,(mx>0).astype(int),np.nan)
comp=cohort[cohort.COMP.notna()]
chk("复合有效 n",len(comp),12837,exact=True)
# 互斥分类的域缺失边界：某一域两题全缺失时，另一域阳性/阴性会被如何归类
care_miss=cohort[["DLAYCA42_c","AFRDCA42_c"]].isna().all(axis=1)
med_miss =cohort[["DLAYPM42_c","AFRDPM42_c"]].isna().all(axis=1)
care_pos=(cohort[["DLAYCA42_c","AFRDCA42_c"]]==1).any(axis=1)
med_pos =(cohort[["DLAYPM42_c","AFRDPM42_c"]]==1).any(axis=1)
note(f"care域全缺失={int(care_miss.sum())}，其中med域阳性={int((care_miss&med_pos).sum())}、med域阴性={int((care_miss&~med_pos&~med_miss).sum())}")
note(f"med域全缺失={int(med_miss.sum())}，其中care域阳性={int((med_miss&care_pos).sum())}、care域阴性={int((med_miss&~care_pos&~care_miss).sum())}")
both_miss=int((care_miss&med_miss).sum())
note(f"两域均全缺失(应被复合排除)={both_miss}")
for cf,lab in [(1,"病例"),(0,"对照")]:
    d=comp[comp.case==cf]
    print(f"  复合 {lab}: 阳性 {int(d.COMP.sum())}  加权% {wmean(d.COMP,d.PERWT24F):.2f}")
chk("复合病例阳性",int(comp.loc[comp.case==1,'COMP'].sum()),30,exact=True)
chk("复合对照阳性",int(comp.loc[comp.case==0,'COMP'].sum()),1406,exact=True)
chk("复合病例%",round(wmean(comp.loc[comp.case==1,'COMP'],comp.loc[comp.case==1,'PERWT24F']),2),9.33,tol=0.01)
chk("复合对照%",round(wmean(comp.loc[comp.case==0,'COMP'],comp.loc[comp.case==0,'PERWT24F']),2),10.85,tol=0.01)
# 四组件阳性数与加权%
exp_ind={"DLAYCA42":(20,1008,5.94,8.02),"AFRDCA42":(4,552,1.40,4.33),
         "DLAYPM42":(17,534,5.37,3.86),"AFRDPM42":(13,461,3.75,3.18)}
for v,(cp,ct,wp,wc) in exp_ind.items():
    d=cohort[cohort[v+"_c"].notna()]
    c1=d[d.case==1]; c0=d[d.case==0]
    chk(f"{v} 病例阳性",int((c1[v+'_c']==1).sum()),cp,exact=True)
    chk(f"{v} 对照阳性",int((c0[v+'_c']==1).sum()),ct,exact=True)
    chk(f"{v} 病例%",round(wmean((c1[v+'_c']==1).astype(float),c1.PERWT24F),2),wp,tol=0.01)
    chk(f"{v} 对照%",round(wmean((c0[v+'_c']==1).astype(float),c0.PERWT24F),2),wc,tol=0.01)

# ---------- 5. 家庭（全成员，独立聚合） ----------
print("\n=== 家庭聚合 ===")
h["is_adult"]=h.age>=18
def fam_hardship(s,debt=False):
    v=[x for x in s if pd.notna(x) and x not in MISS]
    if not v: return np.nan
    if debt: return 1 if any(x>=1 for x in v) else 2
    return 1 if any(x==1 for x in v) else 2
def pyunbl(s):
    v=[x for x in s if pd.notna(x)]
    if any(x==1 for x in v): return 1
    if any(x in (2,-1) for x in v): return 0
    return np.nan
rows=[]
for (duid,famid),g in h.groupby(["DUID","FAMID24"],sort=False):
    adu=g[g.is_adult]
    if not ((adu.PERWT24F>0).any() and (g.FAMWT24F>0).any()): continue
    elig=adu.PERWT24F>0  # 与个人队列一致：仅成人且有正个人权重者定义病例/癌症
    case_fam=int((elig & (((adu.stone==1)|(adu.bph==1))) & (adu.cancer==0)).any())
    cancer_fam=int((elig & (adu.cancer==1)).any())
    rows.append(dict(DUID=duid,FAMID24=famid,FAMWT=g.FAMWT24F.iloc[0],
        VARSTR=g.VARSTR.iloc[0],VARPSU=g.VARPSU.iloc[0],
        case_fam=case_fam,
        cancer=cancer_fam,
        fam_size=float(g.FAMSZE24.iloc[0]),n_all=len(g),n_adult=len(adu),n_child=int((~g.is_adult).sum()),
        female=float((g.SEX==2).mean()),
        oop_all=float(g.TOTSLF24.sum(skipna=True)),oop_adult=float(adu.TOTSLF24.sum(skipna=True)),
        rx_all=float(g.RXSLF24.sum(skipna=True)),
        PROBPY=fam_hardship(g.PROBPY42),CRFMPY=fam_hardship(g.CRFMPY42),
        MEDDEBT=fam_hardship(g.MEDDEBT42,True),PYUNBL=pyunbl(g.PYUNBL42),
        PROBPY_raw_first=g.PROBPY42.iloc[0],PYUNBL_raw=list(g.PYUNBL42),
        FAMINC_vals=list(pd.to_numeric(g.FAMINC24,errors="coerce").dropna().unique()),
        REFRL_n=int((g.REFRL24X==1).sum())))
fam=pd.DataFrame(rows)
chk("家庭总数",len(fam),8358,exact=True)
chk("病例家庭",int(fam.case_fam.sum()),301,exact=True)
chk("对照家庭",int((fam.case_fam==0).sum()),8057,exact=True)
chk("病例家庭加权",round(wsum(fam.loc[fam.case_fam==1,'FAMWT'])),4686832,tol=1)
chk("对照家庭加权",round(wsum(fam.loc[fam.case_fam==0,'FAMWT'])),138248235,tol=1)
chk("含癌症成人家庭",int(fam.cancer.sum()),1811,exact=True)
chk("癌症-病例家庭",int(((fam.cancer==1)&(fam.case_fam==1)).sum()),55,exact=True)
chk("癌症-对照家庭",int(((fam.cancer==1)&(fam.case_fam==0)).sum()),1756,exact=True)
prim=fam[fam.cancer==0].copy()
chk("主分析家庭",len(prim),6547,exact=True)
chk("主-病例",int(prim.case_fam.sum()),246,exact=True)
chk("主-对照",int((prim.case_fam==0).sum()),6301,exact=True)
chk("主-病例加权",round(wsum(prim.loc[prim.case_fam==1,'FAMWT'])),3792170,tol=1)
chk("主-对照加权",round(wsum(prim.loc[prim.case_fam==0,'FAMWT'])),112551818,tol=1)
# 家庭结局
exp_fam={"PROBPY":(6523,11,490,5.40,7.61),"CRFMPY":(6496,28,748,12.52,12.75),
         "MEDDEBT":(6471,29,830,13.12,14.20),"PYUNBL":(6524,5,253,2.02,4.19)}
for v,(nn,cp,ct,wp,wc) in exp_fam.items():
    d=prim[prim[v].notna()]
    c1=d[d.case_fam==1]; c0=d[d.case_fam==0]
    chk(f"{v} 有效n",len(d),nn,exact=True)
    chk(f"{v} 病例阳性",int((c1[v]==1).sum()),cp,exact=True)
    chk(f"{v} 对照阳性",int((c0[v]==1).sum()),ct,exact=True)
    chk(f"{v} 病例%",round(wmean((c1[v]==1).astype(float),c1.FAMWT),2),wp,tol=0.01)
    chk(f"{v} 对照%",round(wmean((c0[v]==1).astype(float),c0.FAMWT),2),wc,tol=0.01)
# PYUNBL -1 与 PROBPY=2 严格对应（户级，用原始：取家庭内 PROBPY 有效众数）
bad=0; n_p2=0
for _,r in fam.iterrows():
    pvals=[x for x in [r.PROBPY_raw_first] if pd.notna(x) and x not in MISS]
    # 用聚合后的 PROBPY：若 PROBPY=2（无账单困难），PYUNBL 应全为 -1 或 2/无1
    if r.PROBPY==2:
        n_p2+=1
        if any(x==1 for x in r.PYUNBL_raw): bad+=1
note(f"PROBPY=2(无账单问题)家庭={n_p2}，其中 PYUNBL 出现1(无力支付)的矛盾户={bad}")
# OOP 全成员 vs 成人、儿童贡献
child_oop=0.0; fam_with_child_oop=0
for (duid,famid),g in h.groupby(["DUID","FAMID24"],sort=False):
    ch=g[g.age<18]
    co=ch.TOTSLF24.sum(skipna=True)
    child_oop+=co
    if co>0: fam_with_child_oop+=1
note(f"全样本儿童 TOTSLF24 合计={child_oop:,.0f}；有儿童自付支出的家庭={fam_with_child_oop}")
for cf,lab in [(1,"病例"),(0,"对照")]:
    d=prim[prim.case_fam==cf]
    note(f"家庭OOP {lab}: 加权均值={np.average(d.oop_all,weights=d.FAMWT):.1f} "
         f"零支出%={100*np.average((d.oop_all==0).astype(float),weights=d.FAMWT):.1f} "
         f"成人汇总均值={np.average(d.oop_adult,weights=d.FAMWT):.1f}")
# FAMSZE 与实际人数
mismatch=int((fam.fam_size!=fam.n_all).sum())
note(f"FAMSZE24 与实际成员数不一致家庭={mismatch}（MEPS FAMSZE 为口径化家庭规模，可能含不在访成员，仅记录）")
# FAMINC 户内不一致
inc_incon=sum(1 for x in fam.FAMINC_vals if len(x)>1)
note(f"FAMINC24 户内报告不一致家庭={inc_incon}")
# REFRL 无/多
note(f"REFRL24X=1 人数为0的家庭={int((fam.REFRL_n==0).sum())}；>1的家庭={int((fam.REFRL_n>1).sum())}")
# VARSTR/PSU 缺失
chk("家庭 VARSTR 缺失",int(fam.VARSTR.isna().sum()),0,exact=True)
chk("家庭 VARPSU 缺失",int(fam.VARPSU.isna().sum()),0,exact=True)

# ---------- 6. 基线（chronic 从 v2 对齐） ----------
print("\n=== 基线交叉（chronic_count 来自 analytic_base_v2） ===")
v2=pd.read_csv(os.path.join(AN,"analytic_base_v2.csv"),usecols=["DUPERSID","chronic_count"])
v2.DUPERSID=v2.DUPERSID.astype(str)
cohort=cohort.merge(v2,on="DUPERSID",how="left")
for cf,lab in [(1,"病例"),(0,"对照")]:
    d=cohort[cohort.case==cf]
    agew=np.average(d.age,weights=d.PERWT24F)
    pub=np.average((d.INSURC24.isin([2,4,6])).astype(float),weights=d.PERWT24F)*100
    chv=np.average(d.chronic_count,weights=d.PERWT24F)
    print(f"  {lab}: 加权年龄 {agew:.1f} | 公共保险 {pub:.1f}% | 慢病 {chv:.2f}")
chk("病例年龄",round(np.average(cohort.loc[cohort.case==1,'age'],weights=cohort.loc[cohort.case==1,'PERWT24F']),1),64.1,tol=0.1)
chk("对照年龄",round(np.average(cohort.loc[cohort.case==0,'age'],weights=cohort.loc[cohort.case==0,'PERWT24F']),1),45.6,tol=0.1)
chk("病例公共保险%",round(np.average((cohort.loc[cohort.case==1,'INSURC24'].isin([2,4,6])).astype(float),weights=cohort.loc[cohort.case==1,'PERWT24F'])*100,1),44.6,tol=0.1)
chk("对照公共保险%",round(np.average((cohort.loc[cohort.case==0,'INSURC24'].isin([2,4,6])).astype(float),weights=cohort.loc[cohort.case==0,'PERWT24F'])*100,1),24.3,tol=0.1)

print("\n================ SUMMARY ================")
print("FAILS:",len(fails))
for f in fails: print("  ",f)
print("NOTES:",len(notes))
