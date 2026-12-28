# -*- coding: utf-8 -*-
"""209: cell-by-cell compare fresh R rerun CSVs (rerun_20261226/) against frozen
v3_*.csv in audit2 root. Deterministic files only; marginal handled separately after 92.
Read-only. Writes rerun_compare_20261226.txt.
"""
import sys, io, os, glob
import numpy as np, pandas as pd
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8")

ROOT = r"<WORK_ROOT>\<AUDIT_DIR>"
NEW  = os.path.join(ROOT, "rerun_20261226")
OUT  = os.path.join(ROOT, "rerun_compare_20261226.txt")
SKIP = {"v3_marginal.csv"}  # bootstrap B differs (90=300, 92=500); compare after 92

lines=[]
def w(s=""): lines.append(str(s)); print(s)

def norm_str(x):
    if pd.isna(x): return ""
    return str(x).strip()

def compare(fn):
    a_path=os.path.join(ROOT,fn); b_path=os.path.join(NEW,fn)
    w("\n"+"="*90)
    if not os.path.exists(b_path):
        w(f"[MISSING IN RERUN] {fn}"); return False
    a=pd.read_csv(a_path, dtype=object, encoding="utf-8-sig")
    b=pd.read_csv(b_path, dtype=object, encoding="utf-8-sig")
    w(f"FILE {fn}: frozen {a.shape} vs rerun {b.shape}")
    if list(a.columns)!=list(b.columns):
        w("  *** COLUMN MISMATCH ***")
        w("   frozen: "+repr(list(a.columns)))
        w("   rerun : "+repr(list(b.columns)))
        return False
    if a.shape!=b.shape:
        w("  *** SHAPE MISMATCH (rows differ) ***")
        return False
    ndiff=0; maxabs=0.0; examples=[]
    for c in a.columns:
        sa, sb = a[c], b[c]
        # numeric?
        na=pd.to_numeric(sa, errors="coerce"); nb=pd.to_numeric(sb, errors="coerce")
        both_num = sa.notna().sum()>0 and na.notna().sum()==sa.notna().sum() and nb.notna().sum()==sb.notna().sum()
        if both_num:
            av=na.to_numpy(float); bv=nb.to_numpy(float)
            eq = np.isclose(av,bv,rtol=1e-7,atol=1e-7,equal_nan=True)
            for i in np.where(~eq)[0]:
                ndiff+=1
                try: d=abs(av[i]-bv[i]); maxabs=max(maxabs,d)
                except Exception: d=float("nan")
                if len(examples)<15: examples.append(f"    row{i} [{c}]: frozen={sa.iloc[i]!r} rerun={sb.iloc[i]!r}")
        else:
            va=sa.map(norm_str); vb=sb.map(norm_str)
            eq=(va==vb)
            for i in np.where(~eq.to_numpy())[0]:
                ndiff+=1
                if len(examples)<15: examples.append(f"    row{i} [{c}] str: frozen={va.iloc[i]!r} rerun={vb.iloc[i]!r}")
    if ndiff==0:
        w("  PASS: all cells match (numeric tol 1e-7; strings exact).")
        return True
    w(f"  *** {ndiff} DIFFERING CELLS; max abs numeric diff={maxabs:.3g} ***")
    for e in examples: w(e)
    return False

w("RERUN vs FROZEN CELL-BY-CELL COMPARISON")
w("rerun dir: "+NEW)
allok=True
for b in sorted(glob.glob(os.path.join(NEW,"v3_*.csv"))):
    fn=os.path.basename(b)
    if fn in SKIP:
        w(f"\n[SKIP for now] {fn} (bootstrap; compare after 92 B=500)")
        continue
    if not os.path.exists(os.path.join(ROOT,fn)):
        w(f"\n[NO FROZEN COUNTERPART] {fn}")
        continue
    allok &= compare(fn)

w("\n"+"="*90)
w("OVERALL: "+("ALL COMPARED FILES MATCH" if allok else "*** DIFFERENCES FOUND ***"))
with open(OUT,"w",encoding="utf-8") as f: f.write("\n".join(lines))
w("[saved] "+OUT)
