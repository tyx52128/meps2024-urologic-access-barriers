# 92_bootstrap500.R — 复合结局保险标准化差，B=500（与稿件方法一致），修正复合缺失(n=12837)
suppressPackageStartupMessages(library(survey))
options(survey.lonely.psu="adjust")
AN <- "<WORK_ROOT>/analysis"
AU <- "<AUDIT_DIR>"
MISS <- c(-1,-2,-7,-8,-10,-15)
b <- read.csv(file.path(AN,"analytic_base_v2.csv"),stringsAsFactors=FALSE,colClasses="character")
for(v in c("stone","bph","cancer","PERWT24F","age","SEX","RACETHX","INSURC24","POVCAT24","chronic_count",
           "DLAYCA42","AFRDCA42","DLAYPM42","AFRDPM42")) b[[v]]<-as.numeric(b[[v]])
b<-b[!is.na(b$PERWT24F)&b$PERWT24F>0,]
main2<-((b$stone==1)|(b$bph==1))&(b$cancer==0); b$case<-as.integer(main2)
b<-b[b$case==1 | ((main2==0)&(b$cancer==0)),]
b$ins3<-ifelse(b$INSURC24%in%c(1,5),"Private",ifelse(b$INSURC24%in%c(2,4,6),"Public",ifelse(b$INSURC24%in%c(3,7,8),"Uninsured",NA)))
b$ins3<-factor(b$ins3,levels=c("Private","Public","Uninsured"))
b$SEX<-factor(b$SEX,levels=c(1,2)); b$RACETHX<-factor(b$RACETHX,levels=c(1,2,3,4,5)); b$POVCAT24<-factor(b$POVCAT24,levels=c(1,2,3,4,5))
acc<-c("DLAYCA42","AFRDCA42","DLAYPM42","AFRDPM42")
clean<-sapply(acc,function(v){x<-b[[v]];x[x%in%MISS]<-NA;x})
mx<-rowSums(clean==1,na.rm=TRUE); valid<-rowSums(!is.na(clean))>0
b$COMP<-ifelse(valid,as.integer(mx>0),NA)
cov<-c("age","SEX","RACETHX","ins3","POVCAT24","chronic_count")
dd<-b[complete.cases(b[,c("COMP","case",cov,"VARSTR","VARPSU","PERWT24F")]),]
dd$ins3<-droplevels(dd$ins3)
des<-svydesign(ids=~VARPSU,strata=~VARSTR,weights=~PERWT24F,data=dd,nest=TRUE,check.strata=FALSE)
fit<-svyglm(as.formula(paste("COMP~case+",paste(cov,collapse="+"))),design=des,family=binomial())
stdp<-function(dset,grp,ft){d2<-dset;d2$ins3<-factor(grp,levels=levels(dset$ins3))
  weighted.mean(predict(ft,newdata=d2,type="response"),dset$PERWT24F)}
pP<-stdp(dd,"Private",fit);pU<-stdp(dd,"Uninsured",fit);pPu<-stdp(dd,"Public",fit)
set.seed(20261223);B<-500;psu<-unique(dd$VARPSU);bd<-numeric(B)
for(i in seq_len(B)){pick<-sample(psu,length(psu),replace=TRUE)
  idx<-unlist(lapply(pick,function(k)which(dd$VARPSU==k)));ds<-dd[idx,]
  if(length(unique(ds$ins3))<3){bd[i]<-NA;next}
  fb<-tryCatch(svyglm(as.formula(paste("COMP~case+",paste(cov,collapse="+"))),
    design=svydesign(ids=~VARPSU,strata=~VARSTR,weights=~PERWT24F,data=ds,nest=TRUE,check.strata=FALSE),
    family=binomial()),error=function(e)NULL)
  if(is.null(fb)){bd[i]<-NA;next}
  bd[i]<-(stdp(ds,"Uninsured",fb)-stdp(ds,"Private",fb))*100
}
bd<-bd[!is.na(bd)]
out<-data.frame(n=nrow(dd),std_private=round(pP*100,2),std_public=round(pPu*100,2),std_uninsured=round(pU*100,2),
  diff_unins_priv_pp=round((pU-pP)*100,2),boot_lo=round(quantile(bd,.025),2),boot_hi=round(quantile(bd,.975),2),B=length(bd))
write.csv(out,file.path(AU,"v3_marginal.csv"),row.names=FALSE,fileEncoding="UTF-8")
print(out,row.names=FALSE)
