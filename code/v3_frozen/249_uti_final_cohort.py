# -*- coding: utf-8 -*-
"""249: recompute GEN004 UTI on the FINAL analytic cohort (12,851) so Methods (P19)
and Limitations (P51: 358 controls + 26 cases) share one denominator. Read-only."""
import sys, io, os
import pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")
RAW=r"<MEPS_RAW_DIR>"
h=pd.read_stata(os.path.join(RAW,"h256.dta"), convert_categoricals=False,
                columns=["DUPERSID","AGE24X","PERWT24F","CANCERDX"])
for c0 in ["AGE24X","PERWT24F","CANCERDX"]:
    h[c0]=pd.to_numeric(h[c0],errors="coerce")
c=pd.read_stata(os.path.join(RAW,"H255.dta"), convert_categoricals=False,
                columns=["DUPERSID","CCSR1X","ICD10CDX"])
adult=h[(h.AGE24X>=18)&(h.PERWT24F>0)].copy()
print("adult PW>0 n=",len(adult),"(expect 14975)")
stone=set(c.loc[c.CCSR1X=="GEN005","DUPERSID"]); bph=set(c.loc[c.CCSR1X=="GEN012","DUPERSID"])
adult["stone"]=adult.DUPERSID.isin(stone); adult["bph"]=adult.DUPERSID.isin(bph)
adult["cancer"]=(adult.CANCERDX==1).astype(int)
is_case=((adult.stone)|(adult.bph))&(adult.cancer==0)
is_ctrl=~((adult.stone)|(adult.bph))&(adult.cancer==0)
case=adult[is_case]; ctrl=adult[is_ctrl]; cohort=adult[is_case|is_ctrl]
print("FINAL cohort n=",len(cohort),"case=",len(case),"ctrl=",len(ctrl),"(expect 12851/322/12529)")

uti=c[c.CCSR1X=="GEN004"].copy()
def report(name, ids):
    u=uti[uti.DUPERSID.isin(ids)]
    vc=u.ICD10CDX.astype(str).str[:3].value_counts()
    n30=int(vc.get("N30",0)); n39=int(vc.get("N39",0))
    upper=int(u.ICD10CDX.astype(str).isin(["N10","N11","N12","N136"]).sum())
    other=len(u)-n30-n39-upper
    print(f"\n[{name}] records={len(u)} persons={u.DUPERSID.nunique()}")
    print(f"  N30={n30} ({100*n30/len(u):.1f}%)  N39={n39} ({100*n39/len(u):.1f}%)  upper={upper} other={other}")
    print("  prefix:",dict(vc))
    return len(u), u.DUPERSID.nunique()

report("PRE-CANCER adult PW>0 (14975)", set(adult.DUPERSID))
nr,np_=report("FINAL analytic cohort (12851)", set(cohort.DUPERSID))
uc=uti[uti.DUPERSID.isin(set(ctrl.DUPERSID))]; ucse=uti[uti.DUPERSID.isin(set(case.DUPERSID))]
print("\nFINAL persons: controls=",uc.DUPERSID.nunique()," cases=",ucse.DUPERSID.nunique(),
      " sum=",uc.DUPERSID.nunique()+ucse.DUPERSID.nunique(),"(P51 expects 358/26/384)")
print("FINAL records: controls=",len(uc)," cases=",len(ucse))
