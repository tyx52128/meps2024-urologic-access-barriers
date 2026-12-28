# -*- coding: utf-8 -*-
"""111: Figure 1 v3 — 个人队列 + 家庭队列双分支流程图（冻结计数）。"""
import os
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
plt.rcParams["font.family"]="Arial"
plt.rcParams["pdf.fonttype"]=42

OUT=r"<WORK_ROOT>\Figures_v3"
os.makedirs(OUT,exist_ok=True)

fig,ax=plt.subplots(figsize=(6.69,7.7))
ax.set_xlim(0,100); ax.set_ylim(14,100); ax.axis("off")

C_CASE="#EAF1FA"; E_CASE="#4C78A8"
C_CTRL="#F2F2F2"; E_CTRL="#9AA0A6"
C_EXCL="#F7ECEC"; E_EXCL="#C07A76"
C_FINAL="#DCE9F7"; E_FINAL="#2F6F9F"
C_PLAIN="#FFFFFF"; E_PLAIN="#555555"

def box(x,y,w,h,text,fc=C_PLAIN,ec=E_PLAIN,fs=7.4,bold=False,lw=0.9,lc="#222222"):
    p=FancyBboxPatch((x,y),w,h,boxstyle="round,pad=0.25,rounding_size=0.6",
                     fc=fc,ec=ec,lw=lw,zorder=2)
    ax.add_patch(p)
    ax.text(x+w/2,y+h/2,text,ha="center",va="center",fontsize=fs,
             fontweight="bold" if bold else "normal",color=lc,zorder=3,linespacing=1.35)

def arrow(x1,y1,x2,y2,color="#444444",lw=1.0):
    a=FancyArrowPatch((x1,y1),(x2,y2),arrowstyle="-|>",mutation_scale=9,
                      color=color,lw=lw,zorder=1,shrinkA=0,shrinkB=0)
    ax.add_patch(a)
def line(x1,y1,x2,y2,color="#444444",lw=1.0):
    ax.plot([x1,x2],[y1,y2],color=color,lw=lw,zorder=1)

# 栏标题
ax.text(25,98.2,"Individual-level analysis (PERWT24F)",ha="center",va="center",
        fontsize=8.6,fontweight="bold",color="#2F6F9F")
ax.text(75,98.2,"Household-level analysis (FAMWT24F)",ha="center",va="center",
        fontsize=8.6,fontweight="bold",color="#2F6F9F")
ax.plot([50,50],[18,96.5],color="#D0D0D0",lw=0.8,ls=":")

# ---------------- 左栏：个人 ----------------
box(4,88.5,42,6.6,"HC-256 Full-Year Consolidated (2024)\n19,140 persons; 18,683 with PERWT24F > 0",fs=7.3)
arrow(25,88.5,25,86.0)
box(4,80.0,42,5.6,"Adults aged ≥18 years: 14,975",fs=7.5)
# 分叉
line(25,80.0,25,77.6); line(14.25,77.6,35.75,77.6)
arrow(14.25,77.6,14.25,75.6); arrow(35.75,77.6,35.75,75.6)
box(4,67.6,20.5,8.0,"Case candidates\nkidney stone GEN005 /\nBPH GEN012\n453 adults (deduplicated)",fc=C_CASE,ec=E_CASE,fs=6.9)
box(25.5,67.6,20.5,8.0,"Non-case adults\n14,522",fc=C_CTRL,ec=E_CTRL,fs=7.2)
arrow(14.25,67.6,14.25,65.6); arrow(35.75,67.6,35.75,65.6)
box(4,57.6,20.5,8.0,"Excluded cancer\n(CANCERDX = 1)\n131 cases",fc=C_EXCL,ec=E_EXCL,fs=7.0)
box(25.5,57.6,20.5,8.0,"Excluded cancer\n1,993 non-cases",fc=C_EXCL,ec=E_EXCL,fs=7.0)
# 汇合
line(14.25,57.6,14.25,55.4); line(35.75,57.6,35.75,55.4); line(14.25,55.4,35.75,55.4)
arrow(25,55.4,25,53.4)
box(4,42.4,42,11.0,
    "Final individual analytic cohort: 12,851\n322 cases (weighted 4,800,257)\n12,529 controls (weighted 229,102,899)",
    fc=C_FINAL,ec=E_FINAL,fs=7.5,bold=True,lw=1.3)

# ---------------- 右栏：家庭 ----------------
box(54,88.5,42,6.6,"Families identified from HC-256\n8,358 families (FAMWT24F > 0)",fs=7.3)
line(75,88.5,75,86.0); line(65.25,86.0,84.75,86.0)
arrow(65.25,86.0,65.25,84.0); arrow(84.75,86.0,84.75,84.0)
box(54,74.0,20.5,10.0,"Case families\n301\n(weighted 4,686,832)",fc=C_CASE,ec=E_CASE,fs=7.0)
box(75.5,74.0,20.5,10.0,"Control families\n8,057\n(weighted 138,248,235)",fc=C_CTRL,ec=E_CTRL,fs=7.0)
line(65.25,74.0,65.25,71.8); line(84.75,74.0,84.75,71.8); line(65.25,71.8,84.75,71.8)
arrow(75,71.8,75,69.8)
box(54,61.0,42,8.8,"Excluded families with ≥1 adult with\nrecorded cancer (CANCERDX = 1): 1,811\n(55 case families; 1,756 control families)",
    fc=C_EXCL,ec=E_EXCL,fs=7.0)
arrow(75,61.0,75,59.0)
box(54,47.2,42,12.0,
    "Primary cancer-free family sample: 6,547\n246 case families (weighted 3,792,170)\n6,301 control families\n(weighted 112,551,818)",
    fc=C_FINAL,ec=E_FINAL,fs=7.1,bold=True,lw=1.3)
arrow(75,47.2,75,45.6)
box(54,36.0,42,9.6,"Full family sample (n = 8,358) retained as\nsensitivity analysis, including families\nwith an adult with cancer (Table S4)",
    fc=C_PLAIN,ec=E_PLAIN,fs=7.0)

# 底部注释
import textwrap
note=("The individual and household samples are parallel analyses; household aggregation includes all members, "
 "including children, and uses FAMWT24F. The primary family analysis excludes families containing an adult with "
 "cancer. Counts are unweighted; weighted population estimates are shown in parentheses. Other urologic diagnoses "
 "(GEN004, GEN008, GEN014, GEN020) were not excluded from controls and were retained as descriptive labels.")
ax.text(4,29.0,textwrap.fill(note,width=102),
 ha="left",va="top",fontsize=6.7,color="#444444",linespacing=1.45)

for ext in ("png","pdf","tif"):
    fp=os.path.join(OUT,f"fig1_flowchart_v3.{ext}")
    if ext=="tif":
        fig.savefig(fp,dpi=300,bbox_inches="tight",facecolor="white",pil_kwargs={"compression":"tiff_lzw"})
    else:
        fig.savefig(fp,dpi=300,bbox_inches="tight",facecolor="white")
    print("SAVED",fp)
