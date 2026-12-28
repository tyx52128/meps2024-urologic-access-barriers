# -*- coding: utf-8 -*-
"""个人分析队列(12851) 缺失码拆分核查；保留码 -1不适用 -7拒绝 -8不知道 -10/-15 其他。"""
import pandas as pd, numpy as np, os
AN=r"<WORK_ROOT>\analysis"
b=pd.read_csv(os.path.join(AN,"analytic_base_v2.csv"))
b=b[b.PERWT24F>0].copy()
main2=((b.stone==1)|(b.bph==1))&(b.cancer==0)
b["case"]=main2
b=b[(b.case==True)|((main2==False)&(b.cancer==0))]
print("个人分析队列 n =",len(b))
MISS={-1,-2,-7,-8,-10,-15}
vars_=[("DLAYCA42","Delayed medical care"),("AFRDCA42","Could not afford medical care"),
       ("DLAYPM42","Delayed prescription medicines"),("AFRDPM42","Could not afford medicines"),
       ("PROBPY42","Difficulty paying bills (family)"),("CRFMPY42","Bills installments (family)"),
       ("MEDDEBT42","Medical debt (family)"),("ACCELI42","Access supplement eligibility"),
       ("age","Age"),("SEX","Sex"),("RACETHX","Race"),("INSURC24","Insurance"),
       ("POVCAT24","Poverty category"),("chronic_count","Chronic count"),
       ("TOTSLF24","Personal OOP"),("RXSLF24","Rx self-pay"),("FAMINC24","Family income")]
rows=[]
for v,lab in vars_:
    if v not in b.columns:
        rows.append((lab,v,"NA列",None,None,None,None,None)); continue
    x=pd.to_numeric(b[v],errors="coerce")
    n1=int((x==-1).sum()); n7=int((x==-7).sum()); n8=int((x==-8).sum())
    n10=int((x.isin([-10,-15,-2])).sum())
    nna=int(x.isna().sum())
    reserved=int(x.isin(MISS).sum())
    valid=len(x)-reserved-nna
    rows.append((lab,v,len(x),n1,n7,n8,n10+nna,valid,round(100*(reserved+nna)/len(x),2)))
df=pd.DataFrame(rows,columns=["label","var","n","code-1","code-7","code-8","other/NA","valid","missing%"])
print(df.to_string(index=False))
df.to_csv(r"<WORK_ROOT>\<AUDIT_DIR>\v3_missingness_detail.csv",index=False,encoding="utf-8-sig")
# 复合：四条目全保留码
acc=["DLAYCA42","AFRDCA42","DLAYPM42","AFRDPM42"]
allmiss=b[acc].apply(lambda r: all(pd.to_numeric(r[v],errors="coerce") in MISS for v in acc),axis=1)
print("\n四条目全为保留码的人数:",int(allmiss.sum()))
print("其中 ACCELI42=-1:",int((allmiss & (pd.to_numeric(b.ACCELI42,errors='coerce')==-1)).sum()))
print("DONE")
