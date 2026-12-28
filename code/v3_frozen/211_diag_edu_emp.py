# -*- coding: utf-8 -*-
"""211: diagnose Education mismatch and Employment denominator convention. Read-only."""
import sys, io, os
import numpy as np, pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
RAW = r"<MEPS_RAW_DIR>"
H256=os.path.join(RAW,"h256.dta"); H255=os.path.join(RAW,"H255.dta")
MISS={-1,-2,-7,-8,-9,-10,-15}

rd=pd.io.stata.StataReader(H256)
vl=rd.variable_labels(); allcols=list(vl.keys())
edu_cols=[c for c in allcols if "EDU" in c.upper()]
print("EDU-related columns:")
for c in edu_cols: print("  ",c,"=",vl.get(c))
need=["DUPERSID","AGE24X","PERWT24F","EDUCYR","EMPST42","MARRY24X","CANCERDX"]+edu_cols
need=[c for c in dict.fromkeys(need) if c in allcols]
h=pd.read_stata(H256, convert_categoricals=False, columns=need)
for c in h.columns:
    if c!="DUPERSID": h[c]=pd.to_numeric(h[c],errors="coerce")
c=pd.read_stata(H255, convert_categoricals=False, columns=["DUPERSID","CCSR1X"])

adult=h[(h.AGE24X>=18)&(h.PERWT24F>0)].copy()
stone=set(c.loc[c.CCSR1X=="GEN005","DUPERSID"]); bph=set(c.loc[c.CCSR1X=="GEN012","DUPERSID"])
adult["stone"]=adult.DUPERSID.isin(stone).astype(int); adult["bph"]=adult.DUPERSID.isin(bph).astype(int)
adult["cancer"]=(adult.CANCERDX==1).astype(int)
case=adult[((adult.stone==1)|(adult.bph==1))&(adult.cancer==0)]
ctrl=adult[~((adult.stone==1)|(adult.bph==1))&(adult.cancer==0)]

def wmean(x,w):
    m=x.notna()
    return np.average(x[m],weights=w[m])
def wsd(x,w):
    m=x.notna(); x=x[m]; w=w[m]; mu=np.average(x,weights=w)
    return np.sqrt(np.average((x-mu)**2,weights=w))

print("\n===== EDUCYR distribution (adult) =====")
print(adult.EDUCYR.value_counts(dropna=False).sort_index().to_string())
for name,df in [("CASE",case),("CTRL",ctrl)]:
    print(f"\n-- {name} n={len(df)} --")
    for label,mask in [("raw (NaN only)", df.EDUCYR.notna()),
                       ("exclude MISS codes", df.EDUCYR.notna() & ~df.EDUCYR.isin(MISS))]:
        x=df.EDUCYR[mask]; w=df.PERWT24F[mask]
        print(f"  {label:<20} n={len(x):5d} wmean={wmean(x,w):.4f} wSD={wsd(x,w):.4f} unweighted mean={x.mean():.4f} sd={x.std(ddof=1):.4f}")
# any alternative education col
for ec in edu_cols:
    if ec=="EDUCYR": continue
    print(f"\n-- alt col {ec} ({vl.get(ec)}) --")
    print(adult[ec].value_counts(dropna=False).sort_index().head(20).to_string())
    for name,df in [("CASE",case),("CTRL",ctrl)]:
        x=df[ec]; w=df.PERWT24F
        m=x.notna()&~x.isin(MISS)
        if m.sum()>0:
            print(f"   {name}: n={m.sum()} wmean={wmean(x[m],w[m]):.3f} wSD={wsd(x[m],w[m]):.3f}")

print("\n===== EMPST42 denominator convention =====")
def emp_table(df, denom):
    # denom: 'valid' = nonmissing EMPST; 'all' = all rows (missing stays in denominator)
    rows=[]
    for v in [1,2,3,4]:
        if denom=="valid":
            d=df[df.EMPST42.notna() & ~df.EMPST42.isin(MISS)]
        else:
            d=df
        w=d.PERWT24F
        p=100*w[d.EMPST42==v].sum()/w.sum()
        rows.append(p)
    return rows
for denom in ["valid","all"]:
    pc=emp_table(case,denom); p0=emp_table(ctrl,denom)
    print(f"\n denominator={denom}")
    print("  CASE %:", [round(x,2) for x in pc])
    print("  CTRL %:", [round(x,2) for x in p0])
    for i,v in enumerate([1,2,3,4]):
        p1,p0v=pc[i]/100,p0[i]/100
        smd=(p1-p0v)/np.sqrt((p1*(1-p1)+p0v*(1-p0v))/2)
        print(f"   EMPST{v} SMD={smd:.4f}")
# missing weight in control
cm=ctrl[ctrl.EMPST42.isin(MISS)|ctrl.EMPST42.isna()]
print("\nCTRL EMPST missing n=",len(cm)," weighted=",round(cm.PERWT24F.sum()))
print("CTRL total weighted=",round(ctrl.PERWT24F.sum())," valid weighted=",round(ctrl[~(ctrl.EMPST42.isin(MISS)|ctrl.EMPST42.isna())].PERWT24F.sum()))

print("\n===== historical table1_descriptive.csv =====")
p=r"<WORK_ROOT>\analysis\table1_descriptive.csv"
if os.path.exists(p):
    print(pd.read_csv(p).to_string())
