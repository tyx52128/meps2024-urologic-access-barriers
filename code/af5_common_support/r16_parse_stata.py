# -*- coding: utf-8 -*-
"""Parse r14_stata_out.log into r16_stata_models.csv (case-status coefficient per model)."""
import re, csv, os

HERE = os.path.dirname(os.path.abspath(__file__))
log = os.path.join(HERE, "logs", "r14_stata_out.log")
OUT_CSV = os.path.normpath(os.path.join(HERE, "..", "..", "data", "derived", "af5", "r16_stata_models.csv"))
lines = open(log, encoding="utf-8", errors="replace").read().splitlines()

tag_re = re.compile(r"^=====\s*(.+?)\s*=====$")
sub_re = re.compile(r"Subpop\.\s*no\.\s*obs\s*=\s*([\d,]+)")
case_re = re.compile(
    r"^\s*case\s*\|\s*([0-9.]+)\s+([0-9.]+)\s+(-?[0-9.]+)\s+([0-9.]+)\s+([0-9.]+)\s+([0-9.]+)")

rows = []
cur = None
for ln in lines:
    m = tag_re.match(ln.strip())
    if m and "display" not in ln:
        cur = {"tag": m.group(1).strip(), "n_sub": "", "or": "", "se": "",
               "t": "", "p": "", "lo": "", "hi": ""}
        rows.append(cur)
        continue
    if cur is None:
        continue
    ms = sub_re.search(ln)
    if ms and not cur["n_sub"]:
        cur["n_sub"] = ms.group(1).replace(",", "")
    mc = case_re.match(ln)
    if mc and not cur["or"]:
        cur["or"], cur["se"], cur["t"], cur["p"], cur["lo"], cur["hi"] = mc.groups()

# Drop display-only status lines (e.g. "R14 STATA DONE") that have no fitted coefficient.
rows = [r for r in rows if r["or"]]
with open(OUT_CSV, "w", newline="", encoding="utf-8-sig") as f:
    w = csv.DictWriter(f, fieldnames=["tag", "n_sub", "or", "se", "t", "p", "lo", "hi"])
    w.writeheader()
    for r in rows:
        w.writerow(r)

print(f"parsed {len(rows)} models")
for r in rows:
    print(f"{r['tag'][:58]:60s} n={r['n_sub']:>6s} OR={r['or']:>9s} CI={r['lo']}-{r['hi']} p={r['p']}")
