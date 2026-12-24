# 100_marginal.R
# 复合主结局：标准化（g-computation 式）预测概率与自助 CI，无保险 vs 私人。
# 口径严格对齐 77_locked_models.R；不改队列/模型/结论。仅核对用，不进投稿包。
suppressPackageStartupMessages(library(survey))
options(survey.lonely.psu = "adjust")
AN <- "C:/Users/Administrator/Doubao/chats/2026-12-20/new-chat-1/analysis"
MISS <- c(-1, -2, -7, -8, -10, -15)

b <- read.csv(file.path(AN, "analytic_base_v2.csv"), stringsAsFactors = FALSE,
              colClasses = "character")
num <- c("stone", "bph", "cancer", "PERWT24F", "age", "SEX", "RACETHX", "INSURC24",
         "POVCAT24", "chronic_count", "DLAYCA42", "AFRDCA42", "DLAYPM42", "AFRDPM42")
for (v in num) b[[v]] <- as.numeric(b[[v]])
b <- b[!is.na(b$PERWT24F) & b$PERWT24F > 0, ]
main2 <- ((b$stone == 1) | (b$bph == 1)) & (b$cancer == 0)
b$case <- as.integer(main2 & (b$cancer == 0))
b <- b[b$case == 1 | ((main2 == 0) & (b$cancer == 0)), ]
b$ins3 <- ifelse(b$INSURC24 %in% c(1, 5), "Private",
          ifelse(b$INSURC24 %in% c(2, 4, 6), "Public",
          ifelse(b$INSURC24 %in% c(3, 7, 8), "Uninsured", NA)))
b$ins3 <- factor(b$ins3, levels = c("Private", "Public", "Uninsured"))
b$SEX <- factor(b$SEX, levels = c(1, 2))
b$RACETHX <- factor(b$RACETHX, levels = c(1, 2, 3, 4, 5))
b$POVCAT24 <- factor(b$POVCAT24, levels = c(1, 2, 3, 4, 5))

acc <- c("DLAYCA42", "AFRDCA42", "DLAYPM42", "AFRDPM42")
mx <- rowSums(sapply(acc, function(v) { x <- b[[v]]; x[x %in% MISS] <- NA; x == 1 }), na.rm = TRUE)
valid <- rowSums(sapply(acc, function(v) !is.na(b[[v]]))) > 0
b$y <- ifelse(valid, as.integer(mx > 0), NA)
cov <- c("age", "SEX", "RACETHX", "ins3", "POVCAT24", "chronic_count")
dd <- b[complete.cases(b[, c("y", "case", cov, "VARSTR", "VARPSU", "PERWT24F")]), ]
cat("complete-case n=", nrow(dd), "\n")

# 未调整加权比例（按保险组）
dd$ins3 <- droplevels(dd$ins3)
for (g in levels(dd$ins3)) {
  sub <- dd[dd$ins3 == g, ]
  des <- svydesign(ids = ~VARPSU, strata = ~VARSTR, weights = ~PERWT24F, data = sub,
                   nest = TRUE, check.strata = FALSE)
  p <- svymean(~y, design = des)
  cat(sprintf("unadj %-10s weighted barrier = %.3f (%.3f, %.3f), n=%d\n",
              g, coef(p), confint(p)[1], confint(p)[2], nrow(sub)))
}

# 标准化预测概率函数（切换保险组，其余协变量保持原值）
std_prob <- function(dset, fit, group) {
  d2 <- dset
  d2$ins3 <- factor(group, levels = levels(dset$ins3))
  p <- predict(fit, newdata = d2, type = "response")
  weighted.mean(p, dset$PERWT24F)
}

fit <- svyglm(as.formula(paste("y ~ case +", paste(cov, collapse = " + "))),
              design = svydesign(ids = ~VARPSU, strata = ~VARSTR, weights = ~PERWT24F,
                                 data = dd, nest = TRUE, check.strata = FALSE),
              family = binomial())
p_priv <- std_prob(dd, fit, "Private")
p_pub  <- std_prob(dd, fit, "Public")
p_unin <- std_prob(dd, fit, "Uninsured")
cat(sprintf("std Private=%.3f Public=%.3f Uninsured=%.3f\n", p_priv, p_pub, p_unin))
cat(sprintf("std diff Uninsured-Private = %.3f pp\n", (p_unin - p_priv) * 100))

# 自助：按 PSU 重抽，重复拟合标准化差
set.seed(20261223)
B <- 500
psu <- unique(dd$VARPSU)
boot_diff <- numeric(B)
for (b_i in seq_len(B)) {
  pick <- sample(psu, length(psu), replace = TRUE)
  idx <- unlist(lapply(seq_along(pick), function(k) which(dd$VARPSU == pick[k])))
  ds <- dd[idx, ]
  if (length(unique(ds$ins3)) < 3) { boot_diff[b_i] <- NA; next }
  fb <- tryCatch(
    svyglm(as.formula(paste("y ~ case +", paste(cov, collapse = " + "))),
           design = svydesign(ids = ~VARPSU, strata = ~VARSTR, weights = ~PERWT24F,
                              data = ds, nest = TRUE, check.strata = FALSE),
           family = binomial()), error = function(e) NULL)
  if (is.null(fb)) { boot_diff[b_i] <- NA; next }
  boot_diff[b_i] <- (std_prob(ds, fb, "Uninsured") - std_prob(ds, fb, "Private")) * 100
}
boot_diff <- boot_diff[!is.na(boot_diff)]
cat(sprintf("bootstrap n=%d, diff=%.3f pp, 95%% CI (%.3f, %.3f)\n",
            length(boot_diff), mean(boot_diff),
            quantile(boot_diff, .025), quantile(boot_diff, .975)))

# 落冻结 CSV（供 86 脚本读取；不硬编码进正文）
unadj <- list()
for (g in levels(dd$ins3)) {
  sub <- dd[dd$ins3 == g, ]
  des <- svydesign(ids = ~VARPSU, strata = ~VARSTR, weights = ~PERWT24F, data = sub,
                   nest = TRUE, check.strata = FALSE)
  p <- svymean(~y, design = des)
  unadj[[g]] <- c(coef(p), confint(p)[1], confint(p)[2])
}
out <- data.frame(
  insurance = levels(dd$ins3),
  std_pred = c(p_priv, p_pub, p_unin),
  unadj_pct = c(unadj$Private[1], unadj$Public[1], unadj$Uninsured[1]),
  unadj_lo  = c(unadj$Private[2], unadj$Public[2], unadj$Uninsured[2]),
  unadj_hi  = c(unadj$Private[3], unadj$Public[3], unadj$Uninsured[3]),
  diff_pp = c(NA, NA, (p_unin - p_priv) * 100),
  diff_ci_lo = c(NA, NA, as.numeric(quantile(boot_diff, .025))),
  diff_ci_hi = c(NA, NA, as.numeric(quantile(boot_diff, .975)))
)
write.csv(out, file.path(AN, "en_marginal.csv"), row.names = FALSE, na = "")
