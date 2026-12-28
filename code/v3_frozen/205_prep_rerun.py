# -*- coding: utf-8 -*-
"""把 90/91/92 复制为隔离重跑版：AU 输出/家庭底表目录改到 rerun_20261226/，不覆盖冻结 CSV。"""
import os, shutil, re
AU=r"<WORK_ROOT>\<AUDIT_DIR>"
RD=os.path.join(AU,"rerun_20261226")
os.makedirs(RD,exist_ok=True)
shutil.copy2(os.path.join(AU,"family_base_v3.csv"), os.path.join(RD,"family_base_v3.csv"))
new_au='AU <- "<WORK_ROOT>/<AUDIT_DIR>/rerun_20261226"'
pat=re.compile(r'AU\s*<-\s*"[^"]*?/audit2"')
for f in ["90_recompute_v3.R","91_oop_fix.R","92_bootstrap500.R"]:
    p=os.path.join(AU,f)
    txt=open(p,encoding="utf-8").read()
    txt2,n=pat.subn(new_au,txt,count=1)
    assert n==1, "AU line not found in "+f
    txt=txt2
    out=os.path.join(RD,"rerun_"+f)
    with open(out,"w",encoding="utf-8",newline="\n") as fh: fh.write(txt)
    print("written",out)
print("PREP DONE")
