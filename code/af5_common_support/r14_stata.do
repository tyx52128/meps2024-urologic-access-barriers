* R14 Stata independent cross-check of common-support / age-restriction models (ASCII only)
* Thresholds 23 and 85 are FIXED from the R survey-weighted case-age P1/P99 (r14_age_overlap.csv),
* so R and Stata estimate the SAME subpopulations. subpop() is an svy: prefix option.
clear all
set more off
capture log close _all
log using "<WORK_ROOT>/r14_overlap_20261227/r14_stata_out.log", replace text

*================ PERSONAL ================
import delimited "<WORK_ROOT>/analysis/analytic_base_v2.csv", clear varnames(1)
keep if cancer==0
gen byte case = (stone==1 | bph==1)

foreach v in dlayca42 afrdca42 dlaypm42 afrdpm42 {
    replace `v' = . if inlist(`v',-1,-2,-7,-8,-10,-15)
    gen byte y_`v' = (`v'==1) if `v'<.
}
egen byte nmiss_acc = rowmiss(y_dlayca42 y_afrdca42 y_dlaypm42 y_afrdpm42)
gen byte comp = 0
replace comp = 1 if y_dlayca42==1 | y_afrdca42==1 | y_dlaypm42==1 | y_afrdpm42==1
replace comp = . if nmiss_acc==4

gen byte ins3 = .
replace ins3 = 1 if inlist(insurc24,1,5)
replace ins3 = 2 if inlist(insurc24,2,4,6)
replace ins3 = 3 if inlist(insurc24,3,7,8)

svyset varpsu [pweight=perwt24f], strata(varstr)

gen byte sub_p1p99 = inrange(age,23,85)
gen byte sub_ge45   = age>=45

display "===== P FULL COMP (R .899 [.568-1.424] p=.648) ====="
svy: logistic comp case age i.sex i.racethx i.ins3 i.povcat24 chronic_count

display "===== P FULL DLAYCA (R .833 [.474-1.464] p=.522) ====="
svy: logistic y_dlayca42 case age i.sex i.racethx i.ins3 i.povcat24 chronic_count
display "===== P FULL AFRDCA (R .343 [.113-1.044] p=.0594) ====="
svy: logistic y_afrdca42 case age i.sex i.racethx i.ins3 i.povcat24 chronic_count
display "===== P FULL DLAYPM (R 1.279 [.707-2.312] p=.413) ====="
svy: logistic y_dlaypm42 case age i.sex i.racethx i.ins3 i.povcat24 chronic_count
display "===== P FULL AFRDPM (R 1.031 [.518-2.051] p=.930) ====="
svy: logistic y_afrdpm42 case age i.sex i.racethx i.ins3 i.povcat24 chronic_count

display "===== P P1P99(23-85) COMP (R .911 [.574-1.445] p=.690) ====="
svy, subpop(sub_p1p99): logistic comp case age i.sex i.racethx i.ins3 i.povcat24 chronic_count

display "===== P GE45 COMP (R 1.006 [.604-1.674] p=.982) ====="
svy, subpop(sub_ge45): logistic comp case age i.sex i.racethx i.ins3 i.povcat24 chronic_count

display "===== P GE45 AFRDCA (R .330 [.095-1.148] p=.0809) ====="
svy, subpop(sub_ge45): logistic y_afrdca42 case age i.sex i.racethx i.ins3 i.povcat24 chronic_count

display "===== P P1P99 AFRDCA (R .348 [.113-1.065] p=.0641) ====="
svy, subpop(sub_p1p99): logistic y_afrdca42 case age i.sex i.racethx i.ins3 i.povcat24 chronic_count

display "===== P P1P99 DLAYCA (R .843 [.479-1.484] p=.551) ====="
svy, subpop(sub_p1p99): logistic y_dlayca42 case age i.sex i.racethx i.ins3 i.povcat24 chronic_count
display "===== P GE45 DLAYCA (R .974 [.515-1.840] p=.934) ====="
svy, subpop(sub_ge45): logistic y_dlayca42 case age i.sex i.racethx i.ins3 i.povcat24 chronic_count
display "===== P P1P99 DLAYPM (R 1.283 [.710-2.320] p=.407) ====="
svy, subpop(sub_p1p99): logistic y_dlaypm42 case age i.sex i.racethx i.ins3 i.povcat24 chronic_count
display "===== P GE45 DLAYPM (R 1.138 [.594-2.177] p=.695) ====="
svy, subpop(sub_ge45): logistic y_dlaypm42 case age i.sex i.racethx i.ins3 i.povcat24 chronic_count
display "===== P P1P99 AFRDPM (R 1.031 [.519-2.048] p=.931) ====="
svy, subpop(sub_p1p99): logistic y_afrdpm42 case age i.sex i.racethx i.ins3 i.povcat24 chronic_count
display "===== P GE45 AFRDPM (R 1.155 [.568-2.348] p=.689) ====="
svy, subpop(sub_ge45): logistic y_afrdpm42 case age i.sex i.racethx i.ins3 i.povcat24 chronic_count

*================ FAMILY (exploratory; ref_age is reference-person age) ================
import delimited "<WORK_ROOT>/r13_audit_20261227/rerun/family_base_v3.csv", clear varnames(1)
keep if fam_has_cancer==0
gen byte case = (case_family==1)

capture rename PROBPY42_fam probpy
capture rename CRFMPY42_fam crfmpy
capture rename MEDDEBT42_fam meddebt
capture rename PYUNBL42_overall pyunbl
describe probpy crfmpy meddebt pyunbl

foreach v in probpy crfmpy meddebt pyunbl {
    gen byte y_`v' = (`v'==1) if `v'<.
}

gen byte insn = .
replace insn = 1 if ins_cat=="AnyUninsured"
replace insn = 2 if ins_cat=="AllPublic"
replace insn = 3 if ins_cat=="AllPrivate"
replace insn = 4 if ins_cat=="Mixed"

svyset varpsu [pweight=famwt24f], strata(varstr)
gen byte sub_ref45 = ref_age>=45

display "===== F FULL PROBPY (R .802 [.395-1.630] p=.540) ====="
svy: logistic y_probpy case ref_age female_pct i.povcat i.insn fam_size
display "===== F FULL CRFMPY (R 1.118 [.634-1.971] p=.698) ====="
svy: logistic y_crfmpy case ref_age female_pct i.povcat i.insn fam_size
display "===== F FULL MEDDEBT (R 1.042 [.607-1.787] p=.882) ====="
svy: logistic y_meddebt case ref_age female_pct i.povcat i.insn fam_size
display "===== F FULL PYUNBL (R .545 [.193-1.539] p=.250) ====="
svy: logistic y_pyunbl case ref_age female_pct i.povcat i.insn fam_size

display "===== F REF45 PROBPY (R .693 [.321-1.496] p=.348) ====="
svy, subpop(sub_ref45): logistic y_probpy case ref_age female_pct i.povcat i.insn fam_size
display "===== F REF45 CRFMPY (R .905 [.500-1.638] p=.740) ====="
svy, subpop(sub_ref45): logistic y_crfmpy case ref_age female_pct i.povcat i.insn fam_size
display "===== F REF45 MEDDEBT (R .880 [.502-1.544] p=.653) ====="
svy, subpop(sub_ref45): logistic y_meddebt case ref_age female_pct i.povcat i.insn fam_size
display "===== F REF45 PYUNBL (R .444 [.147-1.344] p=.149) ====="
svy, subpop(sub_ref45): logistic y_pyunbl case ref_age female_pct i.povcat i.insn fam_size

display "===== R14 STATA DONE ====="
log close
