# -*- coding: utf-8 -*-
"""Table S2 互斥分类重算（复合有效样本 n=12837，加权）。
Care = DLAYCA42/AFRDCA42 任一阳性；Med = DLAYPM42/AFRDPM42 任一阳性。
域内任一阳性=1；域内有效但无阳性=0；域内全缺失=NA。两域均 NA 排除（四条目全缺失14人）。"""
import pandas as pd, numpy as np, os
AN=r"<WORK_ROOT>\analysis"
AU=r"<WORK_ROOT>\<AUDIT_DIR>"
MISS={-1,-2,-7,-8,-10,-15}
b=pd.read_csv(os.path.join(AN,"analytic_base_v2.csv"))
b=b[b.PERWT24F>0].copy()
main2=((b.stone==1)|(b.bph==1))&(b.cancer==0); b["case"]=main2
b=b[(b.case==True)|((main2==False)&(b.cancer==0))].copy()
def dom(cols):
    vals=[]
    for _,r in b.iterrows():
        xs=[pd.to_numeric(r[c],errors="coerce") for c in cols]
        xs=[x for x in xs if pd.notna(x) and x not in MISS]
        if not xs: vals.append(np.nan)
        else: vals.append(int(any(x==1 for x in xs)))
    return np.array(vals)
b["care"]=dom(["DLAYCA42","AFRDCA42"]); b["med"]=dom(["DLAYPM42","AFRDPM42"])
d=b[b.care.notna()|b.med.notna()].copy()
def cat(r):
    c,m=r.care,r.med
    if c==1 and m==1: return "Both"
    if c==1 and m!=1: return "Care only"
    if c!=1 and m==1: return "Medication only"
    return "Neither"
d["cat"]=d.apply(cat,axis=1)
print("有效 n =",len(d)," 病例",int(d.case.sum())," 对照",int((~d.case).sum()))
order=["Both","Care only","Medication only","Neither"]
rows=[]
for layer,sub,wcol in [("All",d,"PERWT24F"),("Cases",d[d.case],"PERWT24F"),("Controls",d[~d.case],"PERWT24F")]:
    w=sub[wcol].values
    tot=w.sum()
    for c in order:
        m=(sub.cat==c).values
        rows.append({"layer":layer,"category":c,"n":int(m.sum()),
                     "weighted_pct":round(100*w[m].sum()/tot,2)})
out=pd.DataFrame(rows)
out.to_csv(os.path.join(AU,"v3_mutex.csv"),index=False,encoding="utf-8-sig")
print(out.to_string(index=False))
