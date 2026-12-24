# 77_locked_models.R
# 正式锁定模型：方案 2，全分析样本以病例状态为暴露，粗 OR + 调整 aOR(95%CI) 双列。
# 个人层 PERWT24F / VARSTR / VARPSU；家庭层 FAMWT24F / VARSTR / VARPSU。
# 协变量集按锁定口径：个人 p=14（含暴露）；家庭 p=11（含暴露）。
# 输出 locked_individual_or.csv / locked_family_or.csv / locked_individual_sdoh.csv
suppressPackageStartupMessages(library(survey))
options(survey.lonely.psu = "adjust")
AN <- "C:/Users/Administrator/Doubao/chats/2026-12-20/new-chat-1/analysis"
MISS <- c(-1, -2, -7, -8, -10, -15)

# ---------------- 个人层 ----------------
b <- read.csv(file.path(AN, "analytic_base_v2.csv"), stringsAsFactors = FALSE,
              colClasses = "character")
num <- c("stone","bph","cancer","PERWT24F","age","SEX","RACETHX","INSURC24",
         "POVCAT24","chronic_count","PROBPY42","CRFMPY42","MEDDEBT42",
         "DLAYCA42","AFRDCA42","DLAYPM42","AFRDPM42")
for (v in num) b[[v]] <- as.numeric(b[[v]])
b <- b[!is.na(b$PERWT24F) & b$PERWT24F > 0, ]
b$main2 <- ((b$stone == 1) | (b$bph == 1)) & (b$cancer == 0)
b$case <- as.integer(b$main2 & (b$cancer == 0))
b <- b[b$case == 1 | ((b$main2 == 0) & (b$cancer == 0)), ]
b$ins3 <- ifelse(b$INSURC24 %in% c(1,5), "Private",
          ifelse(b$INSURC24 %in% c(2,4,6), "Public",
          ifelse(b$INSURC24 %in% c(3,7,8), "Uninsured", NA)))
b$ins3 <- factor(b$ins3, levels = c("Private","Public","Uninsured"))
b$SEX <- factor(b$SEX, levels = c(1,2))
b$RACETHX <- factor(b$RACETHX, levels = c(1,2,3,4,5))
b$POVCAT24 <- factor(b$POVCAT24, levels = c(1,2,3,4,5))

ind_out <- list(
  c("PROBPY42", "Difficulty paying bills", "eq1", "Secondary"),
  c("CRFMPY42", "Bills paid in installments", "eq1", "Secondary"),
  c("MEDDEBT42", "Medical debt", "ge1", "Secondary"),
  c("DLAYCA42", "Delayed medical care", "eq1", "Secondary"),
  c("AFRDCA42", "Could not afford medical care", "eq1", "Secondary"),
  c("DLAYPM42", "Delayed prescription medicines", "eq1", "Secondary"),
  c("AFRDPM42", "Could not afford medicines", "eq1", "Secondary"),
  c("COMP", "Any access barrier (composite, primary)", "composite", "Primary")
)
ind_cov <- c("age","SEX","RACETHX","ins3","POVCAT24","chronic_count")
ind_rows <- list(); sdoh_rows <- list()
P_IND <- 14
for (o in ind_out) {
  var <- o[1]; lab <- o[2]; mode <- o[3]; prim <- o[4]
  if (mode == "composite") {
    acc <- c("DLAYCA42","AFRDCA42","DLAYPM42","AFRDPM42")
    mx <- rowSums(sapply(acc, function(v) { x <- b[[v]]; x[x %in% MISS] <- NA; x == 1 }), na.rm = TRUE)
    valid <- rowSums(sapply(acc, function(v) !is.na(b[[v]]))) > 0
    b$y <- ifelse(valid, as.integer(mx > 0), NA)
  } else {
    x <- b[[var]]; x[x %in% MISS] <- NA
    b$y <- if (mode == "ge1") as.integer(x >= 1) else as.integer(x == 1)
  }
  dd <- b[complete.cases(b[, c("y","case",ind_cov,"VARSTR","VARPSU","PERWT24F")]), ]
  des <- svydesign(ids = ~VARPSU, strata = ~VARSTR, weights = ~PERWT24F, data = dd,
                   nest = TRUE, check.strata = FALSE)
  cp <- sum(dd$case == 1 & dd$y == 1); ctp <- sum(dd$case == 0 & dd$y == 1); tot <- cp + ctp
  f_c <- svyglm(y ~ case, design = des, family = binomial())
  f_a <- svyglm(as.formula(paste("y ~ case +", paste(ind_cov, collapse = " + "))),
                design = des, family = binomial())
  kc <- grep("^case", names(coef(f_c)), value = TRUE)[1]
  ka <- grep("^case", names(coef(f_a)), value = TRUE)[1]
  cc <- coef(f_c); ci_c <- confint(f_c)
  ca <- coef(f_a); ci_a <- confint(f_a); pv <- summary(f_a)$coefficients[,4]
  ind_rows[[length(ind_rows)+1]] <- data.frame(
    outcome = lab, primary = prim, n = nrow(dd), case_pos = cp, ctrl_pos = ctp,
    total_pos = tot, p_model = P_IND,
    crude_or = round(exp(cc[kc]),2), crude_lo = round(exp(ci_c[kc,1]),2),
    crude_hi = round(exp(ci_c[kc,2]),2),
    adj_or = round(exp(ca[ka]),2), adj_lo = round(exp(ci_a[ka,1]),2),
    adj_hi = round(exp(ci_a[ka,2]),2), p_case = signif(pv[ka],3),
    epv = round(tot / P_IND,1), sig = ifelse(pv[ka] < 0.05, "Yes", "No"))
  for (nm in names(ca)) {
    if (nm == "(Intercept)") next
    sdoh_rows[[length(sdoh_rows)+1]] <- data.frame(
      outcome = lab, term = nm, or = round(exp(ca[nm]),2),
      lo = round(exp(ci_a[nm,1]),2), hi = round(exp(ci_a[nm,2]),2),
      p = signif(pv[nm],3), sig = ifelse(pv[nm] < 0.05, "*", ""))
  }
}
ind_res <- do.call(rbind, ind_rows)
sdoh_res <- do.call(rbind, sdoh_rows)
write.csv(ind_res, file.path(AN, "locked_individual_or.csv"), row.names = FALSE, fileEncoding = "UTF-8")
write.csv(sdoh_res, file.path(AN, "locked_individual_sdoh.csv"), row.names = FALSE, fileEncoding = "UTF-8")
print(ind_res, row.names = FALSE)

# ---------------- 家庭层 ----------------
f <- read.csv(file.path(AN, "family_analytic.csv"), stringsAsFactors = FALSE,
              colClasses = "character")
fam_num <- c("FAMWT24F","family_size","ref_age","female_pct","povcat","case_family",
             "PROBPY42_fam","CRFMPY42_fam","MEDDEBT42_fam","PYUNBL42_fam")
for (v in fam_num) f[[v]] <- as.numeric(f[[v]])
f$case <- as.integer(f$case_family == 1)
f$povcat <- factor(f$povcat, levels = c(1,2,3,4,5))
f$ins_cat <- factor(f$ins_cat)

fam_out <- list(
  c("PROBPY42_fam", "Difficulty paying bills", "eq1", "Primary"),
  c("CRFMPY42_fam", "Bills paid in installments", "eq1", "Secondary"),
  c("MEDDEBT42_fam", "Medical debt", "eq1", "Secondary"),
  c("PYUNBL42_fam", "Unable to pay bills (supplementary)", "eq1", "Secondary")
)
fam_cov <- c("ref_age","female_pct","povcat","ins_cat","family_size")
fam_rows <- list(); P_FAM <- 11
for (o in fam_out) {
  var <- o[1]; lab <- o[2]; mode <- o[3]; prim <- o[4]
  x <- f[[var]]; x[x %in% MISS] <- NA
  f$y <- if (mode == "ge1") as.integer(x >= 1) else as.integer(x == 1)
  dd <- f[complete.cases(f[, c("y","case",fam_cov,"VARSTR","VARPSU","FAMWT24F")]), ]
  des <- svydesign(ids = ~VARPSU, strata = ~VARSTR, weights = ~FAMWT24F, data = dd,
                   nest = TRUE, check.strata = FALSE)
  cp <- sum(dd$case == 1 & dd$y == 1); ctp <- sum(dd$case == 0 & dd$y == 1); tot <- cp + ctp
  f_c <- svyglm(y ~ case, design = des, family = binomial())
  f_a <- svyglm(as.formula(paste("y ~ case +", paste(fam_cov, collapse = " + "))),
                design = des, family = binomial())
  kc <- grep("^case", names(coef(f_c)), value = TRUE)[1]
  ka <- grep("^case", names(coef(f_a)), value = TRUE)[1]
  cc <- coef(f_c); ci_c <- confint(f_c)
  ca <- coef(f_a); ci_a <- confint(f_a); pv <- summary(f_a)$coefficients[,4]
  fam_rows[[length(fam_rows)+1]] <- data.frame(
    outcome = lab, primary = prim, n = nrow(dd), case_pos = cp, ctrl_pos = ctp,
    total_pos = tot, p_model = P_FAM,
    crude_or = round(exp(cc[kc]),2), crude_lo = round(exp(ci_c[kc,1]),2),
    crude_hi = round(exp(ci_c[kc,2]),2),
    adj_or = round(exp(ca[ka]),2), adj_lo = round(exp(ci_a[ka,1]),2),
    adj_hi = round(exp(ci_a[ka,2]),2), p_case = signif(pv[ka],3),
    epv = round(tot / P_FAM,1), sig = ifelse(pv[ka] < 0.05, "Yes", "No"))
}
fam_res <- do.call(rbind, fam_rows)
write.csv(fam_res, file.path(AN, "locked_family_or.csv"), row.names = FALSE, fileEncoding = "UTF-8")
print(fam_res, row.names = FALSE)
cat("\nSAVED locked_individual_or.csv / locked_family_or.csv / locked_individual_sdoh.csv\n")
