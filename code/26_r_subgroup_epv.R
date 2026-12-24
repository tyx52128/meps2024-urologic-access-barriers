# 26 R independent recomputation: subgroup, individual EPV, family EPV, condition register.
# Read frozen analytic base and raw dta; output en_*.csv for cross-check against frozen tables.
library(haven)
library(dplyr)

AN <- "C:/Users/Administrator/Doubao/chats/2026-12-20/new-chat-1/analysis"
RAW <- "D:/date/MEPS"
MISS <- c(-1, -2, -7, -8, -10, -15)

b <- read.csv(file.path(AN, "analytic_base_v2.csv"), check.names = FALSE, stringsAsFactors = FALSE)
b <- b[b$PERWT24F > 0, ]
for (cc in c("SEX", "RACETHX", "INSURC24", "POVCAT24", "EDUCYR", "AGE24X", "TOTSLF24", "REFRL24X")) {
  b[[cc]][b[[cc]] %in% MISS] <- NA
}
b$main2 <- as.integer(((b$stone == 1) | (b$bph == 1)) & b$cancer == 0)
b$ctrl  <- as.integer(b$main2 == 0 & b$cancer == 0)

wm  <- function(x, w) { m <- !is.na(x); weighted.mean(x[m], w[m]) }
wprop <- function(x, w) { m <- !is.na(x); weighted.mean(as.numeric(x[m] == 1), w[m]) }

# ---- subgroup ----
age_grp <- function(a) ifelse(a < 45, "18-44", ifelse(a < 65, "45-64", "65+"))
ins_cls <- function(x) ifelse(x %in% c(1, 5), "私人", ifelse(x %in% c(2, 4, 6), "公共", ifelse(x %in% c(3, 7, 8), "无保险", NA)))
b$age_grp <- age_grp(b$AGE24X)
b$ins_cls <- ins_cls(b$INSURC24)
b$sex_lab <- ifelse(b$SEX == 1, "1", "2")
b$pov_lab <- as.character(b$POVCAT24)

OUTCOMES <- c("PROBPY42", "CRFMPY42", "MEDDEBT42", "DLAYCA42", "AFRDCA42", "DLAYPM42", "AFRDPM42")
sub_rows <- list()
for (gname in c("main2", "ctrl")) {
  d <- b[b[[gname]] == 1, ]; w <- d$PERWT24F
  strata <- list(年龄组 = "age_grp", 性别 = "sex_lab", 保险 = "ins_cls", 贫困层级 = "pov_lab")
  for (sname in names(strata)) {
    vcol <- strata[[sname]]
    for (lev in sort(unique(d[[vcol]]))) {
      if (is.na(lev)) next
      dd <- d[d[[vcol]] == lev, ]; ww <- dd$PERWT24F
      row <- data.frame(group = if (gname == "main2") "两病组" else "对照",
                        stratum = sname, level = as.character(lev),
                        n = nrow(dd), weighted_n = round(sum(ww)),
                        oop_median_positive = round(median(dd$TOTSLF24[dd$TOTSLF24 > 0]), 1))
      for (oc in OUTCOMES) {
        x <- dd[[oc]]; x[x %in% MISS] <- NA; m <- !is.na(x)
        pos <- if (oc == "MEDDEBT42") x[m] >= 1 else x[m] == 1
        row[[paste0(oc, "_pct")]] <- round(100 * weighted.mean(as.numeric(pos), ww[m]), 1)
      }
      sub_rows[[length(sub_rows) + 1]] <- row
    }
  }
}
sub <- do.call(rbind, sub_rows)
# align column order/names with frozen subgroup_table.csv
sub_out <- data.frame(
  group = sub$group, stratum = sub$stratum, level = sub$level, n = sub$n, weighted_n = sub$weighted_n,
  oop_median_positive = sub$oop_median_positive,
  账单困难_pct = sub$PROBPY42_pct, 账单分期_pct = sub$CRFMPY42_pct, 医疗债务_pct = sub$MEDDEBT42_pct,
  延误就医_pct = sub$DLAYCA42_pct, 付不起就医_pct = sub$AFRDCA42_pct,
  延误处方药_pct = sub$DLAYPM42_pct, 付不起处方药_pct = sub$AFRDPM42_pct)
write.csv(sub_out, file.path(AN, "en_subgroup.csv"), row.names = FALSE, fileEncoding = "UTF-8")
cat("subgroup rows:", nrow(sub_out), "\n")

# ---- individual EPV ----
EPV_IND <- list(PROBPY42 = "bill_prob_pay", CRFMPY42 = "bills_over_time", PYUNBL42 = "unable_pay",
                MEDDEBT42 = "medical_debt", DLAYCA42 = "delay_care", AFRDCA42 = "afford_care",
                DLAYPM42 = "delay_rx", AFRDPM42 = "afford_rx")
m2 <- b[b$main2 == 1, ]
epv_ind <- list()
for (v in names(EPV_IND)) {
  x <- m2[[v]]; x[x %in% MISS] <- NA; valid <- x[!is.na(x)]
  pos <- if (v == "MEDDEBT42") sum(valid >= 1) else sum(valid == 1)
  epv_ind[[length(epv_ind) + 1]] <- data.frame(
    outcome = EPV_IND[[v]], variable = v, valid_n = length(valid), positive = pos)
}
epv_ind <- do.call(rbind, epv_ind)
write.csv(epv_ind, file.path(AN, "en_epv_ind.csv"), row.names = FALSE, fileEncoding = "UTF-8")
cat("individual EPV rows:", nrow(epv_ind), "\n")

# ---- family EPV ----
fam_input <- b[b$FAMWT24F > 0, ]
famflag <- function(s, debt = FALSE) {
  vals <- s[!is.na(s)]
  if (length(vals) == 0) return(NA)
  if (debt) return(as.integer(any(vals >= 1)))
  if (all(vals == vals[1])) return(as.integer(vals[1]))
  return(1)
}
fam <- fam_input %>% group_by(DUID, FAMID24) %>% summarise(
  FAMWT24F = first(FAMWT24F),
  case = as.integer(any(main2 == 1)),
  PROBPY42_fam = famflag(PROBPY42), CRFMPY42_fam = famflag(CRFMPY42),
  MEDDEBT42_fam = famflag(MEDDEBT42, debt = TRUE), PYUNBL42_fam = famflag(PYUNBL42),
  .groups = "drop")
fc <- fam[fam$case == 1, ]
EPV_FAM <- list(PROBPY42_fam = "付账单困难", CRFMPY42_fam = "账单分期支付",
                MEDDEBT42_fam = "有医疗债务", PYUNBL42_fam = "无力付账单(备注)")
epv_fam <- list()
for (v in names(EPV_FAM)) {
  pos <- sum(fc[[v]] == 1, na.rm = TRUE)
  epv_fam[[length(epv_fam) + 1]] <- data.frame(
    outcome = EPV_FAM[[v]], variable = v, case_families = nrow(fc), positive = pos)
}
epv_fam <- do.call(rbind, epv_fam)
write.csv(epv_fam, file.path(AN, "en_epv_fam.csv"), row.names = FALSE, fileEncoding = "UTF-8")
cat("family EPV rows:", nrow(epv_fam), "\n")

# ---- condition register from raw dta ----
h <- read_dta(file.path(RAW, "h256.dta"))
c <- read_dta(file.path(RAW, "H255.dta"))
h <- as.data.frame(h); c <- as.data.frame(c)
h$age <- as.numeric(h$AGE24X)
hadult <- h[h$age >= 18 & h$PERWT24F > 0, ]
DISEASES <- c(stone = "GEN005", bph = "GEN012", uti = "GEN004", ui = "GEN008", ed = "GEN014", pop = "GEN020")
reg <- list()
for (k in names(DISEASES)) {
  lab <- DISEASES[k]
  rec <- c[c$CCSR1X == lab, ]
  ids <- unique(rec$DUPERSID)
  sub <- hadult[hadult$DUPERSID %in% ids, ]
  reg[[length(reg) + 1]] <- data.frame(
    disease = k, CCSR1X = lab, records = nrow(rec), linked_records = length(unique(rec$CONDIDX)),
    persons_unweighted = nrow(sub), persons_weighted = round(sum(sub$PERWT24F)),
    cancer_persons = sum(sub$CANCERDX == 1, na.rm = TRUE))
}
reg <- do.call(rbind, reg)
write.csv(reg, file.path(AN, "en_register.csv"), row.names = FALSE, fileEncoding = "UTF-8")
cat("register rows:", nrow(reg), "\n")
cat("DONE\n")
