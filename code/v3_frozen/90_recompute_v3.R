# 90_recompute_v3.R
# 投稿前口径修订冻结重算（2026-12-26）
#  A. 个人层：仅 4 个可及性条目 + 复合（家庭财务指标移至家庭层）；复合结局修正全缺失误归阴性(n=12837)
#  B. 家庭层主分析：排除含癌症成人家庭(6547)；PYUNBL 总体口径(-1=0)；保险参照=AnyUninsured；
#     family_size=官方 FAMSZE24；female_pct 全成员；OOP 全成员
#  C. 全部中位数/Q1/Q3/负担比改用 survey 加权分位数
#  D. 保险组 g-computation 标准化概率 + PSU bootstrap（修正复合后）
suppressPackageStartupMessages(library(survey))
options(survey.lonely.psu = "adjust")
AN  <- "<WORK_ROOT>/analysis"
AU  <- "<AUDIT_DIR>"
MISS <- c(-1,-2,-7,-8,-10,-15)
wq <- function(x,w,probs=c(.25,.5,.75)){
  ok <- !is.na(x) & !is.na(w); x<-as.numeric(x[ok]); w<-as.numeric(w[ok])
  if(length(x)==0) return(rep(NA_real_,length(probs)))
  des <- svydesign(ids=~1, weights=~w, data=data.frame(x=x))
  as.numeric(unlist(coef(svyquantile(~x, des, quantiles=probs, na.rm=TRUE, ci=FALSE))))
}
wpct <- function(y,w){ ok<-!is.na(y); weighted.mean(as.numeric(y[ok]==1), w[ok])*100 }

########################## A. 个人层 ##########################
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
cat("Personal cohort n =",nrow(b),"\n")

acc <- c("DLAYCA42","AFRDCA42","DLAYPM42","AFRDPM42")
clean <- sapply(acc, function(v){ x<-b[[v]]; x[x%in%MISS]<-NA; x })
mx <- rowSums(clean==1, na.rm=TRUE)
valid <- rowSums(!is.na(clean))>0
b$COMP <- ifelse(valid, as.integer(mx>0), NA)

ind_out <- list(
  c("DLAYCA42","Delayed medical care","eq1"),
  c("AFRDCA42","Could not afford medical care","eq1"),
  c("DLAYPM42","Delayed prescription medicines","eq1"),
  c("AFRDPM42","Could not afford prescription medicines","eq1"),
  c("COMP","Any access barrier (composite)","comp"))
ind_cov <- c("age","SEX","RACETHX","ins3","POVCAT24","chronic_count"); P_IND<-14
rows<-list(); sdoh<-list()
for(o in ind_out){
  var<-o[1]; lab<-o[2]
  if(var=="COMP"){ b$y<-b$COMP } else { x<-b[[var]]; x[x%in%MISS]<-NA; b$y<-as.integer(x==1) }
  dd <- b[complete.cases(b[,c("y","case",ind_cov,"VARSTR","VARPSU","PERWT24F")]),]
  des <- svydesign(ids=~VARPSU, strata=~VARSTR, weights=~PERWT24F, data=dd, nest=TRUE, check.strata=FALSE)
  cp<-sum(dd$case==1&dd$y==1); ctp<-sum(dd$case==0&dd$y==1); tot<-cp+ctp
  fc<-svyglm(y~case, design=des, family=binomial()); fa<-svyglm(as.formula(paste("y~case+",paste(ind_cov,collapse="+"))),design=des,family=binomial())
  kc<-grep("^case",names(coef(fc)),value=TRUE)[1]; ka<-grep("^case",names(coef(fa)),value=TRUE)[1]
  cc<-coef(fc); ci<-confint(fc); ca<-coef(fa); cia<-confint(fa); pv<-summary(fa)$coefficients[,4]
  rows[[length(rows)+1]]<-data.frame(outcome=lab,n=nrow(dd),
    case_pos=cp,ctrl_pos=ctp,total_pos=tot,
    case_wpct=round(wpct(dd$y[dd$case==1],dd$PERWT24F[dd$case==1]),2),
    ctrl_wpct=round(wpct(dd$y[dd$case==0],dd$PERWT24F[dd$case==0]),2),
    crude_or=round(exp(cc[kc]),2),crude_lo=round(exp(ci[kc,1]),2),crude_hi=round(exp(ci[kc,2]),2),
    adj_or=round(exp(ca[ka]),2),adj_lo=round(exp(cia[ka,1]),2),adj_hi=round(exp(cia[ka,2]),2),
    p_case=signif(pv[ka],3),epv=round(tot/P_IND,1))
  for(nm in names(ca)){ if(nm=="(Intercept)")next
    sdoh[[length(sdoh)+1]]<-data.frame(outcome=lab,term=nm,or=round(exp(ca[nm]),2),
      lo=round(exp(cia[nm,1]),2),hi=round(exp(cia[nm,2]),2),p=signif(pv[nm],3)) }
}
ind<-do.call(rbind,rows); sdoh<-do.call(rbind,sdoh)
write.csv(ind,file.path(AU,"v3_individual_or.csv"),row.names=FALSE,fileEncoding="UTF-8")
write.csv(sdoh,file.path(AU,"v3_individual_sdoh.csv"),row.names=FALSE,fileEncoding="UTF-8")
print(ind,row.names=FALSE)

########################## B. 家庭层 ##########################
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
run_fam <- function(dat, tag){
  rr<-list(); ss<-list()
  for(o in fam_out){ var<-o[1]; lab<-o[2]
    x<-dat[[var]]; x[x%in%MISS]<-NA; dat$y<-as.integer(x==1)
    dd<-dat[complete.cases(dat[,c("y","case",fam_cov,"VARSTR","VARPSU","FAMWT24F")]),]
    des<-svydesign(ids=~VARPSU,strata=~VARSTR,weights=~FAMWT24F,data=dd,nest=TRUE,check.strata=FALSE)
    cp<-sum(dd$case==1&dd$y==1);ctp<-sum(dd$case==0&dd$y==1);tot<-cp+ctp
    fc<-svyglm(y~case,design=des,family=binomial())
    fa<-svyglm(as.formula(paste("y~case+",paste(fam_cov,collapse="+"))),design=des,family=binomial())
    kc<-grep("^case",names(coef(fc)),value=TRUE)[1];ka<-grep("^case",names(coef(fa)),value=TRUE)[1]
    cc<-coef(fc);ci<-confint(fc);ca<-coef(fa);cia<-confint(fa);pv<-summary(fa)$coefficients[,4]
    rr[[length(rr)+1]]<-data.frame(sample=tag,outcome=lab,n=nrow(dd),case_pos=cp,ctrl_pos=ctp,total_pos=tot,
      case_wpct=round(wpct(dd$y[dd$case==1],dd$FAMWT24F[dd$case==1]),2),
      ctrl_wpct=round(wpct(dd$y[dd$case==0],dd$FAMWT24F[dd$case==0]),2),
      crude_or=round(exp(cc[kc]),2),crude_lo=round(exp(ci[kc,1]),2),crude_hi=round(exp(ci[kc,2]),2),
      adj_or=round(exp(ca[ka]),2),adj_lo=round(exp(cia[ka,1]),2),adj_hi=round(exp(cia[ka,2]),2),
      p_case=signif(pv[ka],3),epv=round(tot/P_FAM,1))
    if(tag=="primary_noCancer" & var=="PROBPY42_fam") for(nm in names(ca)){ if(nm=="(Intercept)")next
      ss[[length(ss)+1]]<-data.frame(term=nm,or=round(exp(ca[nm]),2),lo=round(exp(cia[nm,1]),2),
        hi=round(exp(cia[nm,2]),2),p=signif(pv[nm],3)) }
  }
  list(res=do.call(rbind,rr),sdoh=do.call(rbind,ss))
}
prim <- f[f$fam_has_cancer==0,]
sens <- f
r1<-run_fam(prim,"primary_noCancer")
r2<-run_fam(sens,"sensitivity_allFamilies")
fam_res<-rbind(r1$res,r2$res)
write.csv(fam_res,file.path(AU,"v3_family_or.csv"),row.names=FALSE,fileEncoding="UTF-8")
write.csv(r1$sdoh,file.path(AU,"v3_family_sdoh.csv"),row.names=FALSE,fileEncoding="UTF-8")
print(fam_res,row.names=FALSE); cat("\n-- family SDOH (PROBPY primary) --\n"); print(r1$sdoh,row.names=FALSE)

########################## C. 加权 OOP 分位数 ##########################
oop_rows<-list()
# 个人（分析队列）
for(cf in c(1,0)){
  d<-b[b$case==cf,]
  x<-d$TOTSLF24; x[x%in%MISS]<-NA; w<-d$PERWT24F
  q<-wq(x,w); m<-weighted.mean(x[!is.na(x)],w[!is.na(x)])
  z<-weighted.mean(as.numeric(x==0),w[!is.na(x)])*100
  rx<-d$RXSLF24; rx[rx%in%MISS]<-NA; rxp<-rx[rx>0]
  rxq<-if(length(rxp)>0) wq(rxp,w[rx>0])[2] else NA
  inc<-d$FAMINC24; inc[inc%in%MISS|inc<=0]<-NA
  br<-x/inc; br<-br[is.finite(br)]; brq<-wq(br,w[is.finite(br)])[2]
  oop_rows[[length(oop_rows)+1]]<-data.frame(layer=ifelse(cf==1,"Personal cases","Personal controls"),
    n=nrow(d),q1=round(q[1],1),median=round(q[2],1),q3=round(q[3],1),weighted_mean=round(m,1),
    zero_pct=round(z,1),rx_median_pos=round(rxq,1),burden_median=round(brq,3))
}
# 家庭（主样本无癌症）
for(cf in c(1,0)){
  d<-prim[prim$case==cf,]
  x<-d$oop_all; w<-d$FAMWT24F
  q<-wq(x,w); m<-weighted.mean(x,w); z<-weighted.mean(as.numeric(x==0),w)*100
  rx<-d$rx_all; rxp<-rx[rx>0]; rxq<-if(length(rxp)>0) wq(rxp,w[rx>0])[2] else NA
  inc<-d$fam_inc; inc[inc%in%MISS|inc<=0]<-NA
  br<-x/inc; br<-br[is.finite(br)]; brq<-wq(br,w[is.finite(br)])[2]
  oop_rows[[length(oop_rows)+1]]<-data.frame(layer=ifelse(cf==1,"Family cases (all members)","Family controls (all members)"),
    n=nrow(d),q1=round(q[1],1),median=round(q[2],1),q3=round(q[3],1),weighted_mean=round(m,1),
    zero_pct=round(z,1),rx_median_pos=round(rxq,1),burden_median=round(brq,3))
}
oop<-do.call(rbind,oop_rows)
write.csv(oop,file.path(AU,"v3_oop_weighted.csv"),row.names=FALSE,fileEncoding="UTF-8")
print(oop,row.names=FALSE)

########################## D. 保险标准化概率（修正复合） ##########################
cov<-ind_cov
dd<-b[complete.cases(b[,c("COMP","case",cov,"VARSTR","VARPSU","PERWT24F")]),]
dd$ins3<-droplevels(dd$ins3)
des<-svydesign(ids=~VARPSU,strata=~VARSTR,weights=~PERWT24F,data=dd,nest=TRUE,check.strata=FALSE)
fit<-svyglm(as.formula(paste("COMP~case+",paste(cov,collapse="+"))),design=des,family=binomial())
stdp<-function(dset,grp){ d2<-dset; d2$ins3<-factor(grp,levels=levels(dset$ins3));
  weighted.mean(predict(fit,newdata=d2,type="response"),dset$PERWT24F) }
pP<-stdp(dd,"Private");pU<-stdp(dd,"Uninsured");pPu<-stdp(dd,"Public")
set.seed(20261223); B<-300; psu<-unique(dd$VARPSU); bd<-numeric(B)
for(i in seq_len(B)){ pick<-sample(psu,length(psu),replace=TRUE)
  idx<-unlist(lapply(pick,function(k)which(dd$VARPSU==k))); ds<-dd[idx,]
  if(length(unique(ds$ins3))<3){bd[i]<-NA;next}
  fb<-tryCatch(svyglm(as.formula(paste("COMP~case+",paste(cov,collapse="+"))),
    design=svydesign(ids=~VARPSU,strata=~VARSTR,weights=~PERWT24F,data=ds,nest=TRUE,check.strata=FALSE),
    family=binomial()),error=function(e)NULL)
  if(is.null(fb)){bd[i]<-NA;next}
  bd[i]<-(weighted.mean(predict(fb,newdata=transform(ds,ins3=factor("Uninsured",levels=levels(ds$ins3))),type="response"),ds$PERWT24F)
        -weighted.mean(predict(fb,newdata=transform(ds,ins3=factor("Private",levels=levels(ds$ins3))),type="response"),ds$PERWT24F))*100
}
bd<-bd[!is.na(bd)]
mar<-data.frame(n=nrow(dd),std_private=round(pP*100,2),std_public=round(pPu*100,2),std_uninsured=round(pU*100,2),
  diff_unins_priv_pp=round((pU-pP)*100,2),boot_lo=round(quantile(bd,.025),2),boot_hi=round(quantile(bd,.975),2),B=length(bd))
write.csv(mar,file.path(AU,"v3_marginal.csv"),row.names=FALSE,fileEncoding="UTF-8")
print(mar,row.names=FALSE)

########################## E. 缺失率（个人分析队列） ##########################
miss<-list()
for(v in c(acc,"COMP")){ x<-b[[v]]; miss[[length(miss)+1]]<-data.frame(var=v,n_total=length(x),
  n_valid=sum(!is.na(x)),n_missing=sum(is.na(x)),pct_missing=round(100*mean(is.na(x)),2)) }
for(v in c("age","SEX","RACETHX","ins3","POVCAT24","chronic_count","TOTSLF24","FAMINC24")){ x<-b[[v]]
  miss[[length(miss)+1]]<-data.frame(var=v,n_total=length(x),n_valid=sum(!is.na(x)),
    n_missing=sum(is.na(x)),pct_missing=round(100*mean(is.na(x)),2)) }
miss<-do.call(rbind,miss)
write.csv(miss,file.path(AU,"v3_missingness.csv"),row.names=FALSE,fileEncoding="UTF-8")
print(miss,row.names=FALSE)
cat("\nALL DONE\n")
