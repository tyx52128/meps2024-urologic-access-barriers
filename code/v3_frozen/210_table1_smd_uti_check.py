# -*- coding: utf-8 -*-
"""210: Source-level recomputation of Table 1 (weighted n/mean/SD/% and SMD) and
UTI / other-urologic-label counts, reading the ORIGINAL h256.dta + H255.dta.
Compares cell-by-cell against the standalone Tables v3 docx (table object #0).
Read-only. Writes table1_smd_uti_check_20261226.txt.
"""
import sys, io, re, os
import numpy as np, pandas as pd
from docx import Document
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

RAW = r"<MEPS_RAW_DIR>"
H256 = os.path.join(RAW, "h256.dta"); H255 = os.path.join(RAW, "H255.dta")
TB = r"<WORK_ROOT>\切口A English Tables (MEPS 2024, v3).docx"
OUT = r"<WORK_ROOT>\<AUDIT_DIR>\table1_smd_uti_check_20261226.txt"
lines=[]
def w(s=""): lines.append(str(s)); print(s)

MISS={-1,-2,-7,-8,-9,-10,-15}
DX=["HIBPDX","CHDDX","ANGIDX","MIDX","OHRTDX","STRKDX","EMPHDX","CHOLDX",
    "DIABDX_M18","ARTHDX","ASTHDX","CHBRON31","JTPAIN31_M18"]
USE=["DUPERSID","AGE24X","PERWT24F","SEX","RACETHX","INSURC24","POVCAT24","REGION24",
     "MARRY24X","EMPST42","EDUCYR","CANCERDX"]+DX

w("Loading h256 (needed columns only)...")
_rd=pd.io.stata.StataReader(H256)
vl=_rd.variable_labels(); _allcols=list(vl.keys()); labs=_rd.value_labels()
use=[c for c in USE if c in _allcols]
w("  columns present: "+str(len(use))+"/"+str(len(USE)))
h=pd.read_stata(H256, convert_categoricals=False, columns=use)
for c in h.columns:
    if c!="DUPERSID": h[c]=pd.to_numeric(h[c], errors="coerce")

w("Loading H255 (DUPERSID, CCSR1X, ICD10CDX)...")
c=pd.read_stata(H255, convert_categoricals=False, columns=["DUPERSID","CCSR1X","ICD10CDX"])

w("\n-- variable labels --")
for k in ["EMPST42","MARRY24X","INSURC24","REGION24","RACETHX","POVCAT24"]:
    w(f"  {k}: {vl.get(k)}")
for name,d in labs.items():
    if any("labor" in str(v).lower() or "employ" in str(v).lower() for v in d.values()):
        w(f"  label set {name}: {d}")

h["age"]=h["AGE24X"]
adult=h[(h["age"]>=18)&(h["PERWT24F"]>0)].copy()
w(f"\nadult positive-weight n = {len(adult)} (expect 14975)")

def ids_for(ccsr):
    return set(c.loc[c["CCSR1X"]==ccsr,"DUPERSID"])
for key,code in [("stone","GEN005"),("bph","GEN012"),("uti","GEN004"),
                 ("ui","GEN008"),("ed","GEN014"),("pop","GEN020")]:
    adult[key]=adult["DUPERSID"].isin(ids_for(code)).astype(int)
adult["cancer"]=(adult["CANCERDX"]==1).astype(int)
adult["chronic_count"]=adult[[d for d in DX if d in adult.columns]].apply(
    lambda r: sum(1 for x in r if x==1), axis=1)

is_case=((adult["stone"]==1)|(adult["bph"]==1))&(adult["cancer"]==0)
is_ctrl=~((adult["stone"]==1)|(adult["bph"]==1))&(adult["cancer"]==0)
case=adult[is_case].copy(); ctrl=adult[is_ctrl].copy()
w(f"cases n={len(case)} w={case.PERWT24F.sum():.0f} (expect 322 / 4800257)")
w(f"controls n={len(ctrl)} w={ctrl.PERWT24F.sum():.0f} (expect 12529 / 229102899)")

# insurance derivation (same as R 90)
def ins3(x):
    if x in (1,5): return "Private"
    if x in (2,4,6): return "Public"
    if x in (3,7,8): return "Uninsured"
    return np.nan
adult["ins3"]=adult["INSURC24"].map(ins3)
case["ins3"]=case["INSURC24"].map(ins3); ctrl["ins3"]=ctrl["INSURC24"].map(ins3)

# ---------- weighted stats ----------
def wmean(x,w):
    m=~(pd.isna(x)|pd.isna(w))
    return float(np.average(x[m],weights=w[m]))
def wvar(x,w):
    m=~(pd.isna(x)|pd.isna(w))
    x=x[m]; w=w[m]; mu=np.average(x,weights=w)
    return float(np.average((x-mu)**2,weights=w))
def wprop(df,col,val):
    d=df[df[col].notna() & ~df[col].isin(MISS)]
    w=d.PERWT24F
    return 100*float(w[d[col]==val].sum())/float(w.sum()), int((d[col]==val).sum()), int(len(d))
def cont_stats(df,col):
    x=pd.to_numeric(df[col],errors="coerce"); w=df.PERWT24F
    m=x.notna() & ~x.isin(MISS)
    return wmean(x[m],w[m]), np.sqrt(wvar(x[m],w[m])), int(m.sum())
def smd_cont(m1,s1,m0,s0):
    return (m1-m0)/np.sqrt((s1**2+s0**2)/2)
def smd_prop(p1,p0):
    return (p1-p0)/np.sqrt((p1*(1-p1)+p0*(1-p0))/2)

# build computed rows in Table1 order
rows=[]
def add_cont(label,col):
    m1,s1,n1=cont_stats(case,col); m0,s0,n0=cont_stats(ctrl,col)
    rows.append(dict(kind="cont",label=label,
        cn=n1,cm=m1,cs=s1, cw=None, cw_n=None,
        dn=n0,dm=m0,ds=s0, dw=None, dw_n=None, smd=smd_cont(m1,s1,m0,s0)))
def add_cat(label,col,val):
    p1,n1,den1=wprop(case,col,val); p0,n0,den0=wprop(ctrl,col,val)
    rows.append(dict(kind="cat",label=label,
        cn=n1,cm=None,cs=None,cw=p1,cw_n=den1,
        dn=n0,dm=None,ds=None,dw=p0,dw_n=den0, smd=smd_prop(p1/100,p0/100)))

add_cont("Age","age")
add_cont("Education years","EDUCYR")
add_cont("Chronic count","chronic_count")
for v in [1,2,3,4,5]: add_cat(f"RACETHX {v}","RACETHX",v)
for v in ["Private","Public","Uninsured"]: add_cat(f"ins3 {v}","ins3",v)
for v in [1,2,3,4,5]: add_cat(f"POVCAT {v}","POVCAT24",v)
for v in [1,2,3,4]: add_cat(f"REGION {v}","REGION24",v)
for v in [1,2,3,4,5]: add_cat(f"MARRY {v}","MARRY24X",v)
for v in [1,2,3,4]: add_cat(f"EMPST {v}","EMPST42",v)

w("\n--- EMPST42 raw value counts (adult) ---")
w(str(adult["EMPST42"].value_counts(dropna=False).sort_index()))
w("--- MARRY24X raw ---"); w(str(adult["MARRY24X"].value_counts(dropna=False).sort_index()))
w("--- INSURC24 raw ---"); w(str(adult["INSURC24"].value_counts(dropna=False).sort_index()))

# ---------- compare against docx table #0 ----------
doc=Document(TB)
t=doc.tables[0]
w(f"\n--- Comparing to {os.path.basename(TB)} table#0 ({len(t.rows)} rows) ---")
fails=0; checks=0
def nums(txt): return [float(x) for x in re.findall(r"-?\d+\.?\d*", txt)]
for i,r in enumerate(rows):
    tr=t.rows[i+1]
    ctext=tr.cells[2].text.strip(); dtext=tr.cells[3].text.strip(); stext=tr.cells[4].text.strip()
    cnums=nums(ctext); dnums=nums(dtext); snum=float(nums(stext)[0])
    checks+=1
    if r["kind"]=="cont":
        # docx: mean (SD)
        okc=abs(cnums[0]-round(r["cm"],1))<0.051 and abs(cnums[1]-round(r["cs"],1))<0.051
        okd=abs(dnums[0]-round(r["dm"],1))<0.051 and abs(dnums[1]-round(r["ds"],1))<0.051
        oks=abs(snum-round(r["smd"],3))<0.0021
        if not(okc and okd and oks):
            fails+=1
            w(f"FAIL R{i+1} {r['label']}: docx C={ctext!r} D={dtext!r} SMD={snum} | calc C={r['cm']:.2f}({r['cs']:.2f}) D={r['dm']:.2f}({r['ds']:.2f}) SMD={r['smd']:.4f}")
    else:
        # docx: n (pct%)
        okc=(int(cnums[0])==r["cn"]) and abs(cnums[1]-round(r["cw"],1))<0.051
        okd=(int(dnums[0])==r["dn"]) and abs(dnums[1]-round(r["dw"],1))<0.051
        oks=abs(snum-round(r["smd"],3))<0.0021
        if not(okc and okd and oks):
            fails+=1
            w(f"FAIL R{i+1} {r['label']}: docx C={ctext!r} D={dtext!r} SMD={snum} | calc C n={r['cn']} {r['cw']:.2f}% (den {r['cw_n']}) D n={r['dn']} {r['dw']:.2f}% (den {r['dw_n']}) SMD={r['smd']:.4f}")
    if i<3 or r["label"].startswith(("ins3","EMPST")):
        w(f"ok R{i+1} {r['label']:<16} SMD={r['smd']:.3f}  C='{ctext}' D='{dtext}'")
w(f"\nTABLE1 CELL CHECKS: {checks} rows, FAILS={fails}")

# ---------- UTI ----------
w("\n================ UTI / other urologic labels ================")
u=c[c["CCSR1X"]=="GEN004"]
n_rec=len(u); n_pers=u.DUPERSID.nunique()
vc=u["ICD10CDX"].astype(str).str[:3].value_counts()
n30=int(vc.get("N30",0)); n39=int(vc.get("N39",0))
upper=u["ICD10CDX"].isin(["N10","N11","N12","N136"]).sum()
w(f"ALL H255 GEN004: records={n_rec} persons={n_pers} N30={n30} ({100*n30/n_rec:.1f}%) N39={n39} ({100*n39/n_rec:.1f}%) upper={upper} other={n_rec-n30-n39-upper}")
w("  ICD10 prefix distribution: "+str(dict(vc)))
# adult-positive-weight records
uad=u[u.DUPERSID.isin(adult.DUPERSID)]
vc2=uad["ICD10CDX"].astype(str).str[:3].value_counts()
w(f"ADULT PW>0 GEN004 records={len(uad)} persons={uad.DUPERSID.nunique()} N30={int(vc2.get('N30',0))} ({100*vc2.get('N30',0)/len(uad):.1f}%) N39={int(vc2.get('N39',0))} ({100*vc2.get('N39',0)/len(uad):.1f}%)")
for key,lab in [("uti","GEN004"),("ui","GEN008"),("ed","GEN014"),("pop","GEN020")]:
    w(f"controls with {lab} ({key}): {int(ctrl[key].sum())}  | cases: {int(case[key].sum())}")

with open(OUT,"w",encoding="utf-8") as f: f.write("\n".join(lines))
w("\n[saved] "+OUT)
