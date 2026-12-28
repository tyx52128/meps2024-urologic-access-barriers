# r15_fullsample_diagnostics.R
# Recompute balance / age-overlap / PS-overlap on the FULL covariate-complete
# adult frame (n=12,851), the same population as frozen Table 1, so the "full"
# SMD column reproduces Table 1. Restricted REGRESSION models stay as in r14
# (outcome-specific samples; Stata cross-checked); this script only fixes the
# diagnostic frame and verifies the age cut points remain 23/85.
suppressPackageStartupMessages(library(survey))
options(survey.lonely.psu = "adjust")

AN  <- "<WORK_ROOT>/analysis"
OUT <- "<WORK_ROOT>/r14_overlap_20261227"
MISS <- c(-1,-2,-7,-8,-10,-15)

wmean <- function(x,w){ ok <- is.finite(x)&is.finite(w); sum(x[ok]*w[ok])/sum(w[ok]) }
wvar  <- function(x,w){ ok <- is.finite(x)&is.finite(w); m <- wmean(x[ok],w[ok]);
  sum(w[ok]*(x[ok]-m)^2)/sum(w[ok]) }
wq <- function(x,w,p){ ok <- is.finite(x)&is.finite(w); x<-x[ok]; w<-w[ok]; o<-order(x);
  x<-x[o]; w<-w[o]; cw<-cumsum(w)/sum(w); x[which(cw>=p)[1]] }
wprop_in <- function(dat,g,expr,wcol="PERWT24F"){
  d <- dat[dat$case==g,]
  ind <- as.integer(eval(substitute(expr), envir=d))
  sum(ind*d[[wcol]])/sum(d[[wcol]])
}
smd_one <- function(x,w,g){
  ok <- is.finite(x)&is.finite(w)&!is.na(g)
  x<-x[ok]; w<-w[ok]; g<-g[ok]
  m1<-wmean(x[g==1],w[g==1]); m0<-wmean(x[g==0],w[g==0])
  v1<-wvar(x[g==1],w[g==1]); v0<-wvar(x[g==0],w[g==0])
  s <- sqrt((v1+v0)/2)
  if(is.na(s)||s==0) return(NA_real_)
  (m1-m0)/s
}
balance <- function(dat, wcol, gcol, spec, layer){
  out <- list()
  for(sp in spec){
    v<-sp$v; kind<-sp$kind
    if(kind=="cont"){
      x<-as.numeric(dat[[v]]); g<-dat[[gcol]]; w<-dat[[wcol]]
      out[[length(out)+1]]<-data.frame(layer=layer,covariate=v,level="(continuous)",
        mean_case=wmean(x[g==1],w[g==1]), mean_ctrl=wmean(x[g==0],w[g==0]),
        smd=smd_one(x,w,g), stringsAsFactors=FALSE)
    } else {
      lev <- sp$levels
      for(lv in lev){
        x<-as.integer(dat[[v]]==lv); g<-dat[[gcol]]; w<-dat[[wcol]]
        out[[length(out)+1]]<-data.frame(layer=layer,covariate=v,level=as.character(lv),
          mean_case=wmean(x[g==1],w[g==1]), mean_ctrl=wmean(x[g==0],w[g==0]),
          smd=smd_one(x,w,g), stringsAsFactors=FALSE)
      }
    }
  }
  do.call(rbind,out)
}

b <- read.csv(file.path(AN,"analytic_base_v2.csv"), stringsAsFactors=FALSE, colClasses="character")
num <- c("stone","bph","cancer","PERWT24F","age","SEX","RACETHX","INSURC24","POVCAT24",
         "chronic_count","DLAYCA42","AFRDCA42","DLAYPM42","AFRDPM42")
for(v in num) b[[v]] <- as.numeric(b[[v]])
b <- b[!is.na(b$PERWT24F)&b$PERWT24F>0,]
main2 <- ((b$stone==1)|(b$bph==1))&(b$cancer==0)
b$case <- as.integer(main2 & b$cancer==0)
b <- b[b$case==1 | ((main2==0)&(b$cancer==0)), ]
b$ins3 <- ifelse(b$INSURC24 %in% c(1,5),"Private",
          ifelse(b$INSURC24 %in% c(2,4,6),"Public",
          ifelse(b$INSURC24 %in% c(3,7,8),"Uninsured",NA)))
b$ins3 <- factor(b$ins3, levels=c("Private","Public","Uninsured"))
b$SEX <- factor(b$SEX, levels=c(1,2)); b$RACETHX <- factor(b$RACETHX, levels=c(1,2,3,4,5))
b$POVCAT24 <- factor(b$POVCAT24, levels=c(1,2,3,4,5))

cat("FULL covariate-complete frame n =",nrow(b)," cases =",sum(b$case==1),"\n")
stopifnot(nrow(b)==12851, sum(b$case==1)==322)
# covariate completeness
cc <- complete.cases(b[,c("age","SEX","RACETHX","ins3","POVCAT24","chronic_count")])
cat("covariate-complete:",sum(cc),"\n"); stopifnot(all(cc))

ind_spec <- list(list(v="age",kind="cont"), list(v="chronic_count",kind="cont"),
  list(v="SEX",kind="cat",levels=c(1,2)),
  list(v="RACETHX",kind="cat",levels=c(1,2,3,4,5)),
  list(v="ins3",kind="cat",levels=c("Private","Public","Uninsured")),
  list(v="POVCAT24",kind="cat",levels=c(1,2,3,4,5)))

# ---- age thresholds on FULL frame ----
age_q <- c(P01=wq(b$age[b$case==1],b$PERWT24F[b$case==1],.01),
           P05=wq(b$age[b$case==1],b$PERWT24F[b$case==1],.05),
           P50=wq(b$age[b$case==1],b$PERWT24F[b$case==1],.50),
           P95=wq(b$age[b$case==1],b$PERWT24F[b$case==1],.95),
           P99=wq(b$age[b$case==1],b$PERWT24F[b$case==1],.99))
age_qc <- c(P01=wq(b$age[b$case==0],b$PERWT24F[b$case==0],.01),
            P50=wq(b$age[b$case==0],b$PERWT24F[b$case==0],.50),
            P99=wq(b$age[b$case==0],b$PERWT24F[b$case==0],.99))
cat("Case age quantiles:\n"); print(round(age_q,2)); cat("Ctrl:\n"); print(round(age_qc,2))
q01<-age_q["P01"]; q99<-age_q["P99"]
cat("CUT POINTS:",q01,q99," (r14/Stata used 23 85)\n")

age_overlap <- data.frame(
  metric=c("case_age_P01","case_age_P05","case_age_P50","case_age_P95","case_age_P99",
           "ctrl_age_P01","ctrl_age_P50","ctrl_age_P99",
           "ctrl_wtprop_within_case_P01_P99","case_wtprop_within_ctrl_P01_P99",
           "ctrl_wtprop_age_ge45","case_wtprop_age_ge45"),
  value=round(c(age_q,age_qc,
    wprop_in(b,0, age>=q01 & age<=q99),
    wprop_in(b,1, age>=age_qc["P01"] & age<=age_qc["P99"]),
    wprop_in(b,0, age>=45),
    wprop_in(b,1, age>=45)),4))
write.csv(age_overlap,file.path(OUT,"r15_age_overlap.csv"),row.names=FALSE,fileEncoding="UTF-8")

# ---- balance on FULL / p1p99 / ge45 ----
bal_full  <- balance(b,"PERWT24F","case",ind_spec,"full")
bal_p1p99 <- balance(b[b$age>=q01 & b$age<=q99,],"PERWT24F","case",ind_spec,"age_p1p99")
bal_ge45  <- balance(b[b$age>=45,],"PERWT24F","case",ind_spec,"age_ge45")
bal <- rbind(bal_full,bal_p1p99,bal_ge45)
bal$mean_case<-round(bal$mean_case,4); bal$mean_ctrl<-round(bal$mean_ctrl,4); bal$smd<-round(bal$smd,4)
write.csv(bal,file.path(OUT,"r15_balance_individual.csv"),row.names=FALSE,fileEncoding="UTF-8")

# ---- PS overlap on FULL frame (diagnostic only) ----
ps_des <- svydesign(ids=~VARPSU, strata=~VARSTR, weights=~PERWT24F, data=b, nest=TRUE, check.strata=FALSE)
ps_fit <- svyglm(case~age+SEX+RACETHX+ins3+POVCAT24+chronic_count, design=ps_des, family=binomial())
b$ps <- as.numeric(predict(ps_fit, type="response"))
psq <- function(g){ c(P01=wq(b$ps[b$case==g],b$PERWT24F[b$case==g],.01),
                     P05=wq(b$ps[b$case==g],b$PERWT24F[b$case==g],.05),
                     P50=wq(b$ps[b$case==g],b$PERWT24F[b$case==g],.50),
                     P95=wq(b$ps[b$case==g],b$PERWT24F[b$case==g],.95),
                     P99=wq(b$ps[b$case==g],b$PERWT24F[b$case==g],.99)) }
ps_case<-psq(1); ps_ctrl<-psq(0)
cs_lo <- max(min(b$ps[b$case==1]), min(b$ps[b$case==0]))
cs_hi <- min(max(b$ps[b$case==1]), max(b$ps[b$case==0]))
ps_overlap <- data.frame(metric=c(paste0("case_P",c("01","05","50","95","99")),
                                  paste0("ctrl_P",c("01","05","50","95","99")),
                                  "common_support_lo","common_support_hi",
                                  "case_wtprop_ps_lt0.01","ctrl_wtprop_ps_lt0.01",
                                  "case_wtprop_ps_gt0.99","ctrl_wtprop_ps_gt0.99",
                                  "case_wtprop_in_common_support","ctrl_wtprop_in_common_support"),
  value=round(c(ps_case,ps_ctrl,cs_lo,cs_hi,
    wprop_in(b,1, ps<.01), wprop_in(b,0, ps<.01),
    wprop_in(b,1, ps>.99), wprop_in(b,0, ps>.99),
    wprop_in(b,1, ps>=cs_lo & ps<=cs_hi), wprop_in(b,0, ps>=cs_lo & ps<=cs_hi)),4))
write.csv(ps_overlap,file.path(OUT,"r15_ps_overlap.csv"),row.names=FALSE,fileEncoding="UTF-8")

cat("\n===== FULL SMD vs frozen Table 1 (3dp) =====\n")
t1 <- c(age=1.127, chronic_count=0.804, RACETHX2=0.406, RACETHX1=-0.261, RACETHX3=-0.242,
        RACETHX4=-0.083, RACETHX5=-0.028, ins3Private=-0.287, ins3Public=0.438, ins3Uninsured=-0.288,
        POVCAT24_1=-0.037, POVCAT24_2=-0.024, POVCAT24_3=-0.028, POVCAT24_4=0.115, POVCAT24_5=-0.059)
f <- bal[bal$layer=="full",]
getsmd <- function(cov,lev){ r<-f[f$covariate==cov & f$level==lev,]; if(nrow(r)) r$smd[1] else NA }
chk <- c(
 age=getsmd("age","(continuous)"), chronic_count=getsmd("chronic_count","(continuous)"),
 RACETHX2=getsmd("RACETHX","2"), RACETHX1=getsmd("RACETHX","1"), RACETHX3=getsmd("RACETHX","3"),
 RACETHX4=getsmd("RACETHX","4"), RACETHX5=getsmd("RACETHX","5"),
 ins3Private=getsmd("ins3","Private"), ins3Public=getsmd("ins3","Public"), ins3Uninsured=getsmd("ins3","Uninsured"),
 POVCAT24_1=getsmd("POVCAT24","1"), POVCAT24_2=getsmd("POVCAT24","2"), POVCAT24_3=getsmd("POVCAT24","3"),
 POVCAT24_4=getsmd("POVCAT24","4"), POVCAT24_5=getsmd("POVCAT24","5"))
cmp <- data.frame(frozen_Table1=t1, r15_full=round(chk,3), diff=round(chk-t1,4))
print(cmp)
cat("MAX ABS DIFF vs Table1:",max(abs(cmp$diff)),"\n")
cat("ALL WITHIN 0.0006 (3dp rounding):", all(abs(cmp$diff)<=0.0006),"\n")
cat("\n===== AGE OVERLAP =====\n"); print(age_overlap,row.names=FALSE)
cat("\n===== PS OVERLAP =====\n"); print(ps_overlap,row.names=FALSE)
cat("\n===== MAX |SMD| by layer =====\n"); print(aggregate(abs(smd)~layer, bal, max))
cat("R15 DONE\n")
