# -*- coding: utf-8 -*-
"""102: 重算 Table S1(12851 队列缺失) 与 Table S3(病例亚组加权%)，供独立表格更新。"""
import pandas as pd, numpy as np, os
AN=r"<WORK_ROOT>\analysis"
AU=r"<WORK_ROOT>\<AUDIT_DIR>"
MISS={-1,-2,-7,-8,-10,-15}
b=pd.read_csv(os.path.join(AN,"analytic_base_v2.csv"))
print("v2 shape:",b.shape)
# 探测列名
import re
for pat in ["EDUC","MARRY","REGION","EMPST","PYUNBL","PROBPY","CRFMPY","MEDDEBT","ACCELI","POVCAT","INSURC","RACETH","SEX","AGE","chronic","TOTSLF","RXSLF","FAMINC","VARSTR","VARPSU"]:
    hits=[c for c in b.columns if pat.lower() in c.lower()]
    print(f"  {pat:9s}: {hits[:6]}")

b=b[b.PERWT24F>0].copy()
main2=((b.stone==1)|(b.bph==1))&(b.cancer==0)
b["case"]=main2
b=b[(b.case==True)|((main2==False)&(b.cancer==0))].copy()
print("\n队列 n=",len(b)," 病例",int(b.case.sum()))

def clean(s):
    x=pd.to_numeric(s,errors="coerce")
    return x.where(~x.isin(MISS))
def miss_row(label,col):
    if col not in b.columns: return (label,len(b),None,None,None,"COL_MISSING")
    x=clean(b[col]); m=int(x.isna().sum()); v=len(b)-m
    return (label,len(b),v,m,round(100*m/len(b),2),"")

print("\n=== S1 缺失（个人队列 12851）===")
s1=[]
for lab,col in [("Difficulty paying bills (family)","PROBPY42"),
                ("Bills paid in installments (family)","CRFMPY42"),
                ("Medical debt (family)","MEDDEBT42"),
                ("Unable to pay family bills (family)","PYUNBL42"),
                ("Delayed medical care","DLAYCA42"),
                ("Could not afford medical care","AFRDCA42"),
                ("Delayed prescription medicines","DLAYPM42"),
                ("Could not afford medicines","AFRDPM42"),
                ("Access supplement eligibility","ACCELI42"),
                ("Age","age"),("Sex","SEX"),("Race/ethnicity","RACETHX"),
                ("Insurance","INSURC24"),("Poverty category","POVCAT24"),
                ("Chronic-condition count","chronic_count"),
                ("Education years","EDUCYR"),("Marital status","MARRY24X"),
                ("Census region","REGION24X"),("Employment status","EMPST42"),
                ("Personal OOP","TOTSLF24"),("Rx self-pay","RXSLF24"),("Family income","FAMINC24")]:
    r=miss_row(lab,col); s1.append(r); print(r)
# 复合
acc=["DLAYCA42","AFRDCA42","DLAYPM42","AFRDPM42"]
cc=pd.DataFrame({v:clean(b[v]) for v in acc})
allmiss=cc.isna().all(axis=1)
print("Composite all-missing:",int(allmiss.sum())," valid:",int((~allmiss).sum()))

# 家庭主样本 S1（6547）
print("\n=== S1 家庭主样本(无癌症 6547) ===")
f=pd.read_csv(os.path.join(AU,"family_base_v3.csv"))
fp=f[f.fam_has_cancer==0]
print("family primary n=",len(fp))
for lab,col in [("Difficulty paying bills","PROBPY42_fam"),("Installments","CRFMPY42_fam"),
                ("Medical debt","MEDDEBT42_fam"),("Unable to pay bills (all-family)","PYUNBL42_overall")]:
    x=pd.to_numeric(fp[col],errors="coerce"); m=int(x.isna().sum())
    print(f"  {lab:38s} valid={len(fp)-m} missing={m} pct={round(100*m/len(fp),2)}")

# ============ S3 病例亚组 ============
print("\n=== S3 病例亚组加权%（个人文件；家庭三变量为病例成人报告）===")
b["stone_only"]=(b.stone==1)&(b.bph==0)
b["bph_only"]=(b.bph==1)&(b.stone==0)
b["both"]=(b.stone==1)&(b.bph==1)
b["main2"]=b.case
outcomes=[("Difficulty paying bills","PROBPY42",False),
          ("Bills paid in installments","CRFMPY42",False),
          ("Medical debt","MEDDEBT42",True),
          ("Delayed medical care","DLAYCA42",False),
          ("Could not afford medical care","AFRDCA42",False),
          ("Delayed prescription medicines","DLAYPM42",False),
          ("Could not afford medicines","AFRDPM42",False)]
def wprop(d,col,debt):
    x=clean(d[col])
    if debt: y=(x>=1).astype(float)
    else: y=(x==1).astype(float)
    ok=x.notna()
    if ok.sum()==0: return None,0,0
    return 100*np.average(y[ok],weights=d.PERWT24F[ok]), int(y[ok].sum()), int(ok.sum())
rows=[]
for grp,gcol in [("Stone only","stone_only"),("BPH only","bph_only"),("Both","both"),("Main2 all cases","main2")]:
    d=b[b[gcol]==True]
    print(f"\n-- {grp} n={len(d)}")
    for lab,col,debt in outcomes:
        p,pos,nv=wprop(d,col,debt)
        rows.append(dict(group=grp,outcome=lab,n=len(d),valid=nv,positive=pos,wpct=round(p,1) if p is not None else None))
        print(f"   {lab:38s} pos={pos:3d} valid={nv:3d} w%={p:.1f}")
pd.DataFrame(rows).to_csv(os.path.join(AU,"v3_s3_subgroup.csv"),index=False,encoding="utf-8-sig")
print("\nSAVED v3_s3_subgroup.csv")
