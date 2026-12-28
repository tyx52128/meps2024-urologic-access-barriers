# r14_overlap.R
# Common-support / age-restriction sensitivity (exploratory, READ-ONLY on frozen inputs)
# Reuses the EXACT frozen derivation from r13/rerun/rerun_90.R; no frozen file is modified.
# Outputs to r14_overlap_20261227/.
suppressPackageStartupMessages(library(survey))
options(survey.lonely.psu = "adjust")

AN  <- "<WORK_ROOT>/analysis"
AU  <- "<AUDIT_DIR>/rerun"
OUT <- "<WORK_ROOT>/r14_overlap_20261227"
MISS <- c(-1,-2,-7,-8,-10,-15)
nd <- function(x) ifelse(is.na(x), NA_real_, as.numeric(x))

# ---------- weighted helpers ----------
wmean <- function(x,w){ ok <- is.finite(x)&is.finite(w); sum(x[ok]*w[ok])/sum(w[ok]) }
wvar  <- function(x,w){ ok <- is.finite(x)&is.finite(w); m <- wmean(x[ok],w[ok]);
  sum(w[ok]*(x[ok]-m)^2)/sum(w[ok]) }
wq <- function(x,w,p){ ok <- is.finite(x)&is.finite(w); x<-x[ok]; w<-w[ok]; o<-order(x);
  x<-x[o]; w<-w[o]; cw<-cumsum(w)/sum(w); x[which(cw>=p)[1]] }
wprop <- function(ind,w) sum(ind*w)/sum(w)
# weighted proportion within case group g, condition evaluated on that subset only
wprop_in <- function(dat,g,expr,wcol="PERWT24F"){
  d <- dat[dat$case==g,]
  ind <- as.integer(eval(substitute(expr), envir=d))
  sum(ind*d[[wcol]])/sum(d[[wcol]])
}
# standardized mean difference; continuous or binary indicator
smd_one <- function(x,w,g){
  ok <- is.finite(x)&is.finite(w)&!is.na(g)
  x<-x[ok]; w<-w[ok]; g<-g[ok]
  m1<-wmean(x[g==1],w[g==1]); m0<-wmean(x[g==0],w[g==0])
  v1<-wvar(x[g==1],w[g==1]); v0<-wvar(x[g==0],w[g==0])
  s <- sqrt((v1+v0)/2)
  if(is.na(s)||s==0) return(NA_real_)
  (m1-m0)/s
}
# long balance table for a data frame; covs = list(name, kind, levels)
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

########################## PERSONAL ##########################
b <- read.csv(file.path(AN,"analytic_base_v2.csv"), stringsAsFactors=FALSE, colClasses="character")
num <- c("stone","bph","cancer","PERWT24F","age","SEX","RACETHX","INSURC24","POVCAT24",
         "chronic_count","DLAYCA42","AFRDCA42","DLAYPM42","AFRDPM42","TOTSLF24","RXSLF24","FAMINC24")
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
acc <- c("DLAYCA42","AFRDCA42","DLAYPM42","AFRDPM42")
clean <- sapply(acc, function(v){ x<-b[[v]]; x[x%in%MISS]<-NA; x })
mx <- rowSums(clean==1, na.rm=TRUE); valid <- rowSums(!is.na(clean))>0
b$COMP <- ifelse(valid, as.integer(mx>0), NA)
ind_cov <- c("age","SEX","RACETHX","ins3","POVCAT24","chronic_count"); P_IND<-14
ind_out <- list(
  c("DLAYCA42","Delayed medical care","eq1"),
  c("AFRDCA42","Could not afford medical care","eq1"),
  c("DLAYPM42","Delayed prescription medicines","eq1"),
  c("AFRDPM42","Could not afford prescription medicines","eq1"),
  c("COMP","Any access barrier (composite)","comp"))
ind_spec <- list(list(v="age",kind="cont"), list(v="chronic_count",kind="cont"),
  list(v="SEX",kind="cat",levels=c(1,2)),
  list(v="RACETHX",kind="cat",levels=c(1,2,3,4,5)),
  list(v="ins3",kind="cat",levels=c("Private","Public","Uninsured")),
  list(v="POVCAT24",kind="cat",levels=c(1,2,3,4,5)))

# COMP complete-case sample = common diagnostic frame
ddc <- b[complete.cases(b[,c("COMP","case",ind_cov,"VARSTR","VARPSU","PERWT24F")]),]
cat("PERSONAL COMP frame n =",nrow(ddc)," cases =",sum(ddc$case==1),"\n")

# age thresholds from CASE weighted distribution (fixed before looking at outcomes)
age_q <- c(P01=wq(ddc$age[ddc$case==1],ddc$PERWT24F[ddc$case==1],.01),
           P05=wq(ddc$age[ddc$case==1],ddc$PERWT24F[ddc$case==1],.05),
           P50=wq(ddc$age[ddc$case==1],ddc$PERWT24F[ddc$case==1],.50),
           P95=wq(ddc$age[ddc$case==1],ddc$PERWT24F[ddc$case==1],.95),
           P99=wq(ddc$age[ddc$case==1],ddc$PERWT24F[ddc$case==1],.99))
cat("Case age weighted quantiles:\n"); print(round(age_q,1))
q01 <- age_q["P01"]; q99 <- age_q["P99"]
# control quantiles for reciprocal overlap
age_qc <- c(P01=wq(ddc$age[ddc$case==0],ddc$PERWT24F[ddc$case==0],.01),
            P50=wq(ddc$age[ddc$case==0],ddc$PERWT24F[ddc$case==0],.50),
            P99=wq(ddc$age[ddc$case==0],ddc$PERWT24F[ddc$case==0],.99))

# ---- age overlap table ----
w_in <- function(d,lo,hi){ w<-d$PERWT24F; mean(ifelse(d$age>=lo & d$age<=hi,1,0), na.rm=TRUE) }
# weighted proportion inside interval (weighted mean of indicator)
wprop <- function(ind,w) sum(ind*w)/sum(w)
age_overlap <- data.frame(
  metric=c("case_age_P01","case_age_P05","case_age_P50","case_age_P95","case_age_P99",
           "ctrl_age_P01","ctrl_age_P50","ctrl_age_P99",
           "ctrl_wtprop_within_case_P01_P99",
           "case_wtprop_within_ctrl_P01_P99",
           "ctrl_wtprop_age_ge45","case_wtprop_age_ge45"),
  value=c(age_q, age_qc,
    wprop_in(ddc,0, age>=q01 & age<=q99),
    wprop_in(ddc,1, age>=age_qc["P01"] & age<=age_qc["P99"]),
    wprop_in(ddc,0, age>=45),
    wprop_in(ddc,1, age>=45)))
age_overlap$value <- round(age_overlap$value,4)
write.csv(age_overlap,file.path(OUT,"r14_age_overlap.csv"),row.names=FALSE,fileEncoding="UTF-8")
print(age_overlap,row.names=FALSE)

# ---- balance: full / p1p99 / ge45 ----
bal_full <- balance(ddc,"PERWT24F","case",ind_spec,"full")
bal_p1p99 <- balance(ddc[ddc$age>=q01 & ddc$age<=q99,],"PERWT24F","case",ind_spec,"age_p1p99")
bal_ge45 <- balance(ddc[ddc$age>=45,],"PERWT24F","case",ind_spec,"age_ge45")
bal <- rbind(bal_full,bal_p1p99,bal_ge45)
bal$mean_case<-round(bal$mean_case,4); bal$mean_ctrl<-round(bal$mean_ctrl,4); bal$smd<-round(bal$smd,4)
write.csv(bal,file.path(OUT,"r14_balance_individual.csv"),row.names=FALSE,fileEncoding="UTF-8")
cat("\nMax |SMD| by layer (all levels):\n")
print(aggregate(abs(smd)~layer, bal, max))

# ---- propensity-score overlap (diagnostic only) ----
ps_des <- svydesign(ids=~VARPSU, strata=~VARSTR, weights=~PERWT24F, data=ddc, nest=TRUE, check.strata=FALSE)
ps_fit <- svyglm(as.formula(paste("case~",paste(ind_cov,collapse="+"))), design=ps_des, family=binomial())
ddc$ps <- as.numeric(predict(ps_fit, type="response"))
psq <- function(g){ c(P01=wq(ddc$ps[ddc$case==g],ddc$PERWT24F[ddc$case==g],.01),
                     P05=wq(ddc$ps[ddc$case==g],ddc$PERWT24F[ddc$case==g],.05),
                     P50=wq(ddc$ps[ddc$case==g],ddc$PERWT24F[ddc$case==g],.50),
                     P95=wq(ddc$ps[ddc$case==g],ddc$PERWT24F[ddc$case==g],.95),
                     P99=wq(ddc$ps[ddc$case==g],ddc$PERWT24F[ddc$case==g],.99)) }
ps_case<-psq(1); ps_ctrl<-psq(0)
cs_lo <- max(min(ddc$ps[ddc$case==1]), min(ddc$ps[ddc$case==0]))
cs_hi <- min(max(ddc$ps[ddc$case==1]), max(ddc$ps[ddc$case==0]))
ps_overlap <- data.frame(metric=c(paste0("case_P",c("01","05","50","95","99")),
                                  paste0("ctrl_P",c("01","05","50","95","99")),
                                  "common_support_lo","common_support_hi",
                                  "case_wtprop_ps_lt0.01","ctrl_wtprop_ps_lt0.01",
                                  "case_wtprop_ps_gt0.99","ctrl_wtprop_ps_gt0.99",
                                  "case_wtprop_in_common_support","ctrl_wtprop_in_common_support"),
  value=round(c(ps_case,ps_ctrl,cs_lo,cs_hi,
    wprop_in(ddc,1, ps<.01), wprop_in(ddc,0, ps<.01),
    wprop_in(ddc,1, ps>.99), wprop_in(ddc,0, ps>.99),
    wprop_in(ddc,1, ps>=cs_lo & ps<=cs_hi), wprop_in(ddc,0, ps>=cs_lo & ps<=cs_hi)),4))
write.csv(ps_overlap,file.path(OUT,"r14_ps_overlap.csv"),row.names=FALSE,fileEncoding="UTF-8")
cat("\nPS overlap:\n"); print(ps_overlap,row.names=FALSE)

# ---- restriction logistic (same model; subpop via subset(design)) ----
fit_one <- function(dd, tag, lo=NULL, hi=NULL){
  des_full <- svydesign(ids=~VARPSU, strata=~VARSTR, weights=~PERWT24F, data=dd, nest=TRUE, check.strata=FALSE)
  if(is.null(lo)){ des <- des_full; dsub <- dd } else {
    keep <- dd$age>=lo & dd$age<=hi
    dsub <- dd[keep,]
    des <- subset(des_full, keep)
  }
  fa <- svyglm(as.formula(paste("y~case+",paste(ind_cov,collapse="+"))), design=des, family=binomial())
  ka <- grep("^case",names(coef(fa)),value=TRUE)[1]
  ca<-coef(fa); cia<-confint(fa); pv<-summary(fa)$coefficients[,4]
  cp<-sum(dsub$case==1&dsub$y==1); ctp<-sum(dsub$case==0&dsub$y==1); tot<-cp+ctp
  P_est <- sum(!is.na(ca))-1
  data.frame(restriction=tag,n=nrow(dsub),case_pos=cp,ctrl_pos=ctp,total_pos=tot,
    epv_fixed14=round(tot/P_IND,1), epv_actual=round(tot/P_est,1), P_est=P_est,
    aor=round(exp(ca[ka]),3),lo=round(exp(cia[ka,1]),3),hi=round(exp(cia[ka,2]),3),
    p=signif(pv[ka],3), logor=round(ca[ka],4), stringsAsFactors=FALSE)
}
res_rows<-list()
for(o in ind_out){ var<-o[1]; lab<-o[2]
  if(var=="COMP"){ b$y<-b$COMP } else { x<-b[[var]]; x[x%in%MISS]<-NA; b$y<-as.integer(x==1) }
  dd <- b[complete.cases(b[,c("y","case",ind_cov,"VARSTR","VARPSU","PERWT24F")]),]
  r0<-fit_one(dd,"full"); r0$outcome<-lab
  r1<-fit_one(dd,paste0("age_p1p99_",q01,"-",q99),q01,q99); r1$outcome<-lab
  r2<-fit_one(dd,"age_ge45",45,Inf); r2$outcome<-lab
  res_rows[[length(res_rows)+1]]<-r0; res_rows[[length(res_rows)+1]]<-r1; res_rows[[length(res_rows)+1]]<-r2
}
res_ind <- do.call(rbind,res_rows)
res_ind <- res_ind[,c("outcome","restriction","n","case_pos","ctrl_pos","total_pos","epv_fixed14","epv_actual","P_est","aor","lo","hi","p","logor")]
write.csv(res_ind,file.path(OUT,"r14_restriction_individual.csv"),row.names=FALSE,fileEncoding="UTF-8")
cat("\nPERSONAL restriction results:\n"); print(res_ind,row.names=FALSE)

# ---- alignment check vs frozen v3 ----
froz <- read.csv(file.path(AU,"v3_individual_or.csv"), stringsAsFactors=FALSE)
chk <- merge(res_ind[res_ind$restriction=="full",], froz, by.x="outcome", by.y="outcome")
chk$n_ok <- chk$n.x==chk$n.y
chk$aor_ok <- abs(chk$aor-chk$adj_or)<=0.006
chk$lo_ok <- abs(chk$lo-chk$adj_lo)<=0.006
chk$hi_ok <- abs(chk$hi-chk$adj_hi)<=0.006
chk$p_ok <- abs(chk$p-chk$p_case)/pmax(abs(chk$p_case),1e-9) < 0.02
cat("\nALIGNMENT personal (full vs frozen):\n")
print(chk[,c("outcome","n.x","n.y","n_ok","aor","adj_or","aor_ok","lo","adj_lo","lo_ok","hi","adj_hi","hi_ok","p","p_case","p_ok")],row.names=FALSE)
if(!all(chk$n_ok,chk$aor_ok,chk$lo_ok,chk$hi_ok,chk$p_ok)) stop("PERSONAL ALIGNMENT FAILED")

########################## FAMILY ##########################
f <- read.csv(file.path(AU,"family_base_v3.csv"), stringsAsFactors=FALSE)
for(v in c("FAMWT24F","ref_age","female_pct","fam_size","povcat","case_family",
           "PROBPY42_fam","CRFMPY42_fam","MEDDEBT42_fam","PYUNBL42_overall","fam_inc",
           "oop_all","oop_adult","rx_all","fam_has_cancer")) f[[v]]<-as.numeric(f[[v]])
f$case<-as.integer(f$case_family==1)
f$povcat<-factor(f$povcat,levels=c(1,2,3,4,5))
f$ins<-factor(f$ins_cat,levels=c("AnyUninsured","AllPublic","AllPrivate","Mixed"))
fam_cov<-c("ref_age","female_pct","povcat","ins","fam_size"); P_FAM<-11
fam_out<-list(c("PROBPY42_fam","Difficulty paying bills"),
              c("CRFMPY42_fam","Bills paid in installments"),
              c("MEDDEBT42_fam","Medical debt"),
              c("PYUNBL42_overall","Unable to pay family bills (all-family denominator)"))
fam_spec <- list(list(v="ref_age",kind="cont"), list(v="female_pct",kind="cont"),
  list(v="fam_size",kind="cont"),
  list(v="povcat",kind="cat",levels=c(1,2,3,4,5)),
  list(v="ins",kind="cat",levels=c("AnyUninsured","AllPublic","AllPrivate","Mixed")))
prim <- f[f$fam_has_cancer==0,]
ddf <- prim[complete.cases(prim[,c("PROBPY42_fam","case",fam_cov,"VARSTR","VARPSU","FAMWT24F")]),]
cat("\nFAMILY primary frame n =",nrow(ddf)," case families =",sum(ddf$case==1),"\n")
fam_ageq <- c(case_P01=wq(ddf$ref_age[ddf$case==1],ddf$FAMWT24F[ddf$case==1],.01),
              case_P50=wq(ddf$ref_age[ddf$case==1],ddf$FAMWT24F[ddf$case==1],.50),
              case_P99=wq(ddf$ref_age[ddf$case==1],ddf$FAMWT24F[ddf$case==1],.99),
              ctrl_P50=wq(ddf$ref_age[ddf$case==0],ddf$FAMWT24F[ddf$case==0],.50))
cat("Family ref_age weighted quantiles:\n"); print(round(fam_ageq,1))
balf_full <- balance(ddf,"FAMWT24F","case",fam_spec,"family_full")
balf_45 <- balance(ddf[ddf$ref_age>=45,],"FAMWT24F","case",fam_spec,"family_refage_ge45")
balf <- rbind(balf_full,balf_45)
balf$mean_case<-round(balf$mean_case,4); balf$mean_ctrl<-round(balf$mean_ctrl,4); balf$smd<-round(balf$smd,4)
write.csv(balf,file.path(OUT,"r14_balance_family.csv"),row.names=FALSE,fileEncoding="UTF-8")
cat("\nFamily max |SMD| by layer:\n"); print(aggregate(abs(smd)~layer,balf,max))

fit_fam <- function(dd, tag, lo=NULL, hi=NULL){
  des_full <- svydesign(ids=~VARPSU, strata=~VARSTR, weights=~FAMWT24F, data=dd, nest=TRUE, check.strata=FALSE)
  if(is.null(lo)){ des<-des_full; dsub<-dd } else {
    keep<-dd$ref_age>=lo & dd$ref_age<=hi; dsub<-dd[keep,]; des<-subset(des_full,keep) }
  fa<-svyglm(as.formula(paste("y~case+",paste(fam_cov,collapse="+"))),design=des,family=binomial())
  ka<-grep("^case",names(coef(fa)),value=TRUE)[1]
  ca<-coef(fa); cia<-confint(fa); pv<-summary(fa)$coefficients[,4]
  cp<-sum(dsub$case==1&dsub$y==1);ctp<-sum(dsub$case==0&dsub$y==1);tot<-cp+ctp
  P_est<-sum(!is.na(ca))-1
  data.frame(restriction=tag,n=nrow(dsub),case_pos=cp,ctrl_pos=ctp,total_pos=tot,
    epv_fixed11=round(tot/P_FAM,1),epv_actual=round(tot/P_est,1),P_est=P_est,
    aor=round(exp(ca[ka]),3),lo=round(exp(cia[ka,1]),3),hi=round(exp(cia[ka,2]),3),
    p=signif(pv[ka],3),logor=round(ca[ka],4),stringsAsFactors=FALSE)
}
frows<-list()
for(o in fam_out){ var<-o[1]; lab<-o[2]
  x<-prim[[var]]; x[x%in%MISS]<-NA; prim$y<-as.integer(x==1)
  dd <- prim[complete.cases(prim[,c("y","case",fam_cov,"VARSTR","VARPSU","FAMWT24F")]),]
  r0<-fit_fam(dd,"full"); r0$outcome<-lab
  r1<-fit_fam(dd,"refage_ge45",45,Inf); r1$outcome<-lab
  frows[[length(frows)+1]]<-r0; frows[[length(frows)+1]]<-r1
}
res_fam<-do.call(rbind,frows)
res_fam<-res_fam[,c("outcome","restriction","n","case_pos","ctrl_pos","total_pos","epv_fixed11","epv_actual","P_est","aor","lo","hi","p","logor")]
write.csv(res_fam,file.path(OUT,"r14_restriction_family.csv"),row.names=FALSE,fileEncoding="UTF-8")
cat("\nFAMILY restriction results:\n"); print(res_fam,row.names=FALSE)

frozf <- read.csv(file.path(AU,"v3_family_or.csv"), stringsAsFactors=FALSE)
frozf <- frozf[frozf$sample=="primary_noCancer",]
chf <- merge(res_fam[res_fam$restriction=="full",], frozf, by.x="outcome", by.y="outcome")
chf$n_ok<-chf$n.x==chf$n.y
chf$aor_ok<-abs(chf$aor-chf$adj_or)<=0.006
chf$lo_ok<-abs(chf$lo-chf$adj_lo)<=0.006
chf$hi_ok<-abs(chf$hi-chf$adj_hi)<=0.006
chf$p_ok<-abs(chf$p-chf$p_case)/pmax(abs(chf$p_case),1e-9)<0.02
cat("\nALIGNMENT family (full vs frozen primary):\n")
print(chf[,c("outcome","n.x","n.y","n_ok","aor","adj_or","aor_ok","lo","adj_lo","lo_ok","hi","adj_hi","hi_ok","p","p_case","p_ok")],row.names=FALSE)
if(!all(chf$n_ok,chf$aor_ok,chf$lo_ok,chf$hi_ok,chf$p_ok)) stop("FAMILY ALIGNMENT FAILED")

cat("\nALL R14 DONE\n")
