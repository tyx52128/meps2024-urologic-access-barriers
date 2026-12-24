# 78_family_sdoh_lock.R — 家庭层主结局（账单困难）SDOH 系数锁定复核（female_pct 连续）
suppressPackageStartupMessages(library(survey))
options(survey.lonely.psu = "adjust")
AN <- "C:/Users/Administrator/Doubao/chats/2026-12-20/new-chat-1/analysis"
f <- read.csv(file.path(AN, "family_analytic.csv"), stringsAsFactors = FALSE,
              colClasses = "character")
for (v in c("FAMWT24F","family_size","ref_age","female_pct","povcat","case_family","PROBPY42_fam"))
  f[[v]] <- as.numeric(f[[v]])
f$case <- as.integer(f$case_family == 1)
f$povcat <- factor(f$povcat, levels = c(1,2,3,4,5))
f$ins_cat <- factor(f$ins_cat)
f$y <- as.integer(f$PROBPY42_fam == 1)
dd <- f[complete.cases(f[, c("y","case","ref_age","female_pct","povcat","ins_cat","family_size","VARSTR","VARPSU","FAMWT24F")]), ]
des <- svydesign(ids = ~VARPSU, strata = ~VARSTR, weights = ~FAMWT24F, data = dd,
                 nest = TRUE, check.strata = FALSE)
fit <- svyglm(y ~ case + ref_age + female_pct + povcat + ins_cat + family_size,
              design = des, family = binomial())
co <- coef(fit); ci <- confint(fit); pv <- summary(fit)$coefficients[,4]
rows <- list()
for (nm in names(co)) if (nm != "(Intercept)") {
  cat(sprintf("%-18s OR=%.2f (%.2f-%.2f) p=%.3g %s\n", nm, exp(co[nm]), exp(ci[nm,1]),
              exp(ci[nm,2]), pv[nm], ifelse(pv[nm]<0.05,"*","")))
  rows[[nm]] <- data.frame(term = nm, or = round(exp(co[nm]),2),
                           lo = round(exp(ci[nm,1]),2), hi = round(exp(ci[nm,2]),2),
                           p = signif(pv[nm],3), sig = ifelse(pv[nm]<0.05,"*",""))
}
out <- do.call(rbind, rows)
write.csv(out, file.path(AN, "locked_family_sdoh.csv"), row.names = FALSE,
          fileEncoding = "UTF-8")
cat("SAVED locked_family_sdoh.csv\n")
