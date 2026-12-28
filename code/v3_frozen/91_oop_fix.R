# 91_oop_fix.R — 修正 Rx 条件中位的权重索引（which 避免 NA 逻辑索引长度不一致），重出 OOP 表
suppressPackageStartupMessages(library(survey))
options(survey.lonely.psu="adjust")
AN <- "<WORK_ROOT>/analysis"
AU <- "<AUDIT_DIR>"
MISS <- c(-1,-2,-7,-8,-10,-15)
wq <- function(x,w,probs=c(.25,.5,.75)){
  ok <- which(!is.na(x) & !is.na(w)); x<-as.numeric(x[ok]); w<-as.numeric(w[ok])
  if(length(x)==0) return(rep(NA_real_,length(probs)))
  des <- svydesign(ids=~1,weights=~w,data=data.frame(x=x))
  as.numeric(unlist(coef(svyquantile(~x,des,quantiles=probs,na.rm=TRUE,ci=FALSE))))
}
# 个人队列
b <- read.csv(file.path(AN,"analytic_base_v2.csv"),stringsAsFactors=FALSE,colClasses="character")
for(v in c("stone","bph","cancer","PERWT24F","TOTSLF24","RXSLF24","FAMINC24")) b[[v]]<-as.numeric(b[[v]])
b<-b[!is.na(b$PERWT24F)&b$PERWT24F>0,]
main2<-((b$stone==1)|(b$bph==1))&(b$cancer==0); b$case<-as.integer(main2)
b<-b[b$case==1 | ((main2==0)&(b$cancer==0)),]
f <- read.csv(file.path(AU,"family_base_v3.csv"),stringsAsFactors=FALSE)
for(v in c("FAMWT24F","fam_has_cancer","case_family","oop_all","rx_all","fam_inc")) f[[v]]<-as.numeric(f[[v]])
prim<-f[f$fam_has_cancer==0,]; prim$case<-as.integer(prim$case_family==1)

oop_rows<-list()
for(cf in c(1,0)){
  d<-b[b$case==cf,]; x<-d$TOTSLF24; x[x%in%MISS]<-NA; w<-d$PERWT24F
  q<-wq(x,w); m<-weighted.mean(x[!is.na(x)],w[!is.na(x)])
  z<-weighted.mean(as.numeric(x==0),w[!is.na(x)])*100
  rx<-d$RXSLF24; rx[rx%in%MISS]<-NA; ok<-which(rx>0); rxq<-if(length(ok)>0) wq(rx[ok],w[ok])[2] else NA
  inc<-d$FAMINC24; inc[inc%in%MISS|inc<=0]<-NA; br<-x/inc; okb<-which(is.finite(br)); brq<-wq(br[okb],w[okb])[2]
  oop_rows[[length(oop_rows)+1]]<-data.frame(layer=ifelse(cf==1,"Personal cases","Personal controls"),n=nrow(d),
    q1=round(q[1],1),median=round(q[2],1),q3=round(q[3],1),weighted_mean=round(m,1),zero_pct=round(z,1),
    rx_median_pos=round(rxq,1),burden_median=round(brq,4))
}
for(cf in c(1,0)){
  d<-prim[prim$case==cf,]; x<-d$oop_all; w<-d$FAMWT24F
  q<-wq(x,w); m<-weighted.mean(x,w); z<-weighted.mean(as.numeric(x==0),w)*100
  rx<-d$rx_all; ok<-which(rx>0); rxq<-if(length(ok)>0) wq(rx[ok],w[ok])[2] else NA
  inc<-d$fam_inc; inc[inc%in%MISS|inc<=0]<-NA; br<-x/inc; okb<-which(is.finite(br)); brq<-wq(br[okb],w[okb])[2]
  oop_rows[[length(oop_rows)+1]]<-data.frame(layer=ifelse(cf==1,"Family cases (all members)","Family controls (all members)"),n=nrow(d),
    q1=round(q[1],1),median=round(q[2],1),q3=round(q[3],1),weighted_mean=round(m,1),zero_pct=round(z,1),
    rx_median_pos=round(rxq,1),burden_median=round(brq,4))
}
oop<-do.call(rbind,oop_rows)
write.csv(oop,file.path(AU,"v3_oop_weighted.csv"),row.names=FALSE,fileEncoding="UTF-8")
print(oop,row.names=FALSE)
