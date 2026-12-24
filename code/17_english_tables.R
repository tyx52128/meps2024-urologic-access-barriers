# 17 English-ready tables recomputed from frozen base (analytic_base_v2.csv)
# Purpose: reproduce Table 1, Fig.2 proportions, personal outcomes, family-level and
#          subgroup descriptions in English, and cross-check against frozen CSVs.
# Weighting: PERWT24F (individual) / FAMWT24F (family); design VARSTR/VARPSU.
# Observational: proportions are descriptive; no inference modelled.
library(dplyr)

AN <- "C:/Users/Administrator/Doubao/chats/2026-12-20/new-chat-1/analysis"
b <- read.csv(file.path(AN, "analytic_base_v2.csv"), check.names = FALSE, stringsAsFactors = FALSE)
b <- b[b$PERWT24F > 0, ]

MISS <- c(-1, -2, -7, -8, -10, -15)
miss_cols <- c("SEX", "RACETHX", "INSURC24", "POVCAT24", "EDUCYR", "AGE24X", "TOTSLF24", "MARRY24X", "EMPST42")
for (cc in miss_cols) b[[cc]][b[[cc]] %in% MISS] <- NA

b$female <- as.integer(b$SEX == 2)
b$priv   <- as.integer(b$INSURC24 %in% c(1, 5))
b$publ   <- as.integer(b$INSURC24 %in% c(2, 4, 6))
b$unins  <- as.integer(b$INSURC24 %in% c(3, 7, 8))
b$poor   <- as.integer(b$POVCAT24 == 1)
b$main2  <- as.integer(((b$stone == 1) | (b$bph == 1)) & b$cancer == 0)
b$ctrl   <- as.integer(b$main2 == 0 & b$cancer == 0)

wm  <- function(x, w) { m <- !is.na(x); weighted.mean(x[m], w[m]) }
wsd <- function(x, w) { m <- !is.na(x); mu <- weighted.mean(x[m], w[m]); sqrt(sum(w[m] * (x[m] - mu)^2) / sum(w[m])) }
wp  <- function(x, w) { m <- !is.na(x); weighted.mean(as.numeric(x[m]), w[m]) }

groups <- list(
  stone   = b[b$main2 == 1 & b$stone == 1, ],
  bph     = b[b$main2 == 1 & b$bph == 1, ],
  main2   = b[b$main2 == 1, ],
  control = b[b$ctrl == 1, ]
)

# ---- Table 1 ----
t1 <- data.frame(
  group = names(groups),
  n_unweighted = sapply(groups, nrow),
  n_weighted   = sapply(groups, function(d) round(sum(d$PERWT24F))),
  age_mean     = sapply(groups, function(d) round(wm(d$AGE24X, d$PERWT24F), 1)),
  age_sd       = sapply(groups, function(d) round(wsd(d$AGE24X, d$PERWT24F), 1)),
  female_n     = sapply(groups, function(d) sum(d$female, na.rm = TRUE)),
  female_pct   = sapply(groups, function(d) round(100 * wp(d$female, d$PERWT24F), 1)),
  priv_pct     = sapply(groups, function(d) round(100 * wp(d$priv, d$PERWT24F), 1)),
  publ_pct     = sapply(groups, function(d) round(100 * wp(d$publ, d$PERWT24F), 1)),
  unins_pct    = sapply(groups, function(d) round(100 * wp(d$unins, d$PERWT24F), 1)),
  poor_pct     = sapply(groups, function(d) round(100 * wp(d$poor, d$PERWT24F), 1)),
  edu_mean     = sapply(groups, function(d) round(wm(d$EDUCYR, d$PERWT24F), 1)),
  edu_sd       = sapply(groups, function(d) round(wsd(d$EDUCYR, d$PERWT24F), 1)),
  chronic_mean = sapply(groups, function(d) round(wm(d$chronic_count, d$PERWT24F), 2)),
  chronic_sd   = sapply(groups, function(d) round(wsd(d$chronic_count, d$PERWT24F), 2))
)
write.csv(t1, file.path(AN, "en_table1.csv"), row.names = FALSE, fileEncoding = "UTF-8")
print("=== en_table1 ==="); print(t1)

# ---- Fig.2 proportions ----
OUTCOMES <- list(
  c("PROBPY42", "Paying medical bills difficult"),
  c("CRFMPY42", "Bills paid in installments"),
  c("MEDDEBT42", "Medical debt"),
  c("DLAYCA42", "Delayed medical care"),
  c("AFRDCA42", "Could not afford medical care"),
  c("DLAYPM42", "Delayed prescription medicines"),
  c("AFRDPM42", "Could not afford medicines")
)
fig2 <- do.call(rbind, lapply(OUTCOMES, function(oc) {
  var <- oc[1]; lab <- oc[2]
  val <- lapply(groups, function(d) {
    x <- d[[var]]; x[x %in% MISS] <- NA; m <- !is.na(x)
    pos <- if (var == "MEDDEBT42") x[m] >= 1 else x[m] == 1
    round(100 * weighted.mean(as.numeric(pos), d$PERWT24F[m]), 1)
  })
  data.frame(outcome = lab, variable = var,
             case_pct = val$main2, control_pct = val$control)
}))
write.csv(fig2, file.path(AN, "en_fig2.csv"), row.names = FALSE, fileEncoding = "UTF-8")
print("=== en_fig2 ==="); print(fig2)

# ---- Personal outcomes + OOP ----
ACCESS <- list(DLAYCA42 = "Delayed medical care", AFRDCA42 = "Could not afford medical care",
               DLAYPM42 = "Delayed prescription medicines", AFRDPM42 = "Could not afford medicines")
pers <- list()
for (nm in c("main2", "control")) {
  d <- groups[[nm]]; w <- d$PERWT24F; gname <- if (nm == "main2") "Cases" else "Controls"
  any_bar <- rep(FALSE, nrow(d))
  for (v in names(ACCESS)) {
    x <- d[[v]]; x[x %in% MISS] <- NA; m <- !is.na(x)
    any_bar[m] <- any_bar[m] | (x[m] == 1)
  }
  # composite: denominator = full sample (missing treated as not positive)
  pers[[length(pers) + 1]] <- data.frame(
    group = gname, outcome = "Any access barrier", line = "Composite",
    valid_n = nrow(d), positive_n = sum(any_bar),
    weighted_pct = round(100 * weighted.mean(as.numeric(any_bar), w), 1),
    oop_median_positive = NA, oop_weighted_mean = NA, oop_zero_pct = NA)
  # per access outcome
  for (v in names(ACCESS)) {
    x <- d[[v]]; x[x %in% MISS] <- NA; m <- !is.na(x)
    pers[[length(pers) + 1]] <- data.frame(
      group = gname, outcome = ACCESS[[v]],
      line = if (v %in% c("DLAYCA42", "AFRDCA42")) "Medical" else "Prescription",
      valid_n = sum(m), positive_n = sum(x[m] == 1),
      weighted_pct = round(100 * weighted.mean(as.numeric(x[m] == 1), w[m]), 1),
      oop_median_positive = NA, oop_weighted_mean = NA, oop_zero_pct = NA)
  }
  o <- d$TOTSLF24
  pers[[length(pers) + 1]] <- data.frame(
    group = gname, outcome = "Personal out-of-pocket expenditure", line = "Expenditure",
    valid_n = sum(!is.na(o)), positive_n = sum(o > 0),
    weighted_pct = round(100 * weighted.mean(as.numeric(o > 0), w), 1),
    oop_median_positive = round(median(o[o > 0]), 1),
    oop_weighted_mean = round(weighted.mean(o, w), 1),
    oop_zero_pct = round(100 * weighted.mean(as.numeric(o == 0), w), 1))
}
pers <- do.call(rbind, pers)
write.csv(pers, file.path(AN, "en_personal_outcomes.csv"), row.names = FALSE, fileEncoding = "UTF-8")
print("=== en_personal_outcomes ==="); print(pers)

# family hardship flags (any-adult rule, mirroring 13_family.py)
famflag <- function(s, debt = FALSE) {
  vals <- s[!is.na(s)]
  if (length(vals) == 0) return(NA)
  if (debt) return(as.integer(any(vals >= 1)))
  if (all(vals == vals[1])) return(as.integer(vals[1]))
  return(1)
}
fam_input <- b[b$FAMWT24F > 0, ]
ins_cat <- function(ins) {
  ins <- ins[!is.na(ins)]
  if (length(ins) == 0) return(NA)
  if ("unins" %in% ins) return("With uninsured member")
  if (all(ins == "priv")) return("All private")
  if (all(ins == "publ")) return("All public")
  "Mixed private/public"
}
ref_age_fun <- function(ref, ag) {
  i <- which(ref == 1)
  if (length(i) == 0) return(ag[1])
  ag[i[1]]
}
fam <- fam_input %>% group_by(DUID, FAMID24) %>% summarise(
  FAMWT24F = first(FAMWT24F),
  case = as.integer(any(main2 == 1)),
  family_size = n(),
  ref_age = ref_age_fun(REFRL24X, AGE24X),
  ins_cat = ins_cat(ifelse(INSURC24 %in% c(1, 5), "priv",
                    ifelse(INSURC24 %in% c(2, 4, 6), "publ",
                    ifelse(INSURC24 %in% c(3, 7, 8), "unins", NA)))),
  fam_oop = sum(TOTSLF24, na.rm = TRUE),
  PROBPY42_fam = famflag(PROBPY42),
  CRFMPY42_fam = famflag(CRFMPY42),
  MEDDEBT42_fam = famflag(MEDDEBT42, debt = TRUE),
  PYUNBL42_fam = famflag(PYUNBL42),
  .groups = "drop")

fam_out <- do.call(rbind, lapply(list(Case = fam[fam$case == 1, ], Control = fam[fam$case == 0, ]), function(d) {
  w <- d$FAMWT24F
  data.frame(
    sample = if (d$case[1] == 1) "Case families" else "Control families",
    n_family = nrow(d), weighted_family = round(sum(w)),
    mean_size = round(wm(d$family_size, w), 2),
    median_oop = round(median(d$fam_oop), 1),
    mean_ref_age = round(wm(d$ref_age, w), 1),
    ins_private = round(100 * wp(d$ins_cat == "All private", w), 1),
    ins_public = round(100 * wp(d$ins_cat == "All public", w), 1),
    ins_mixed = round(100 * wp(d$ins_cat == "Mixed private/public", w), 1),
    ins_unins = round(100 * wp(d$ins_cat == "With uninsured member", w), 1),
    PROBPY42_pct = round(100 * wp(d$PROBPY42_fam == 1, w), 1),
    PROBPY42_pos = sum(d$PROBPY42_fam == 1, na.rm = TRUE),
    CRFMPY42_pct = round(100 * wp(d$CRFMPY42_fam == 1, w), 1),
    CRFMPY42_pos = sum(d$CRFMPY42_fam == 1, na.rm = TRUE),
    MEDDEBT42_pct = round(100 * wp(d$MEDDEBT42_fam == 1, w), 1),
    MEDDEBT42_pos = sum(d$MEDDEBT42_fam == 1, na.rm = TRUE),
    PYUNBL42_pct = round(100 * wp(d$PYUNBL42_fam == 1, w), 1),
    PYUNBL42_pos = sum(d$PYUNBL42_fam == 1, na.rm = TRUE))
}))
write.csv(fam_out, file.path(AN, "en_family_level.csv"), row.names = FALSE, fileEncoding = "UTF-8")
print("=== en_family_level ==="); print(fam_out)

# Family OOP summary
fam_oop <- do.call(rbind, lapply(list(Case = fam[fam$case == 1, ], Control = fam[fam$case == 0, ]), function(d) {
  w <- d$FAMWT24F; x <- d$fam_oop
  data.frame(group = if (d$case[1] == 1) "Case families" else "Control families",
             n_family = nrow(d), weighted_family = round(sum(w)),
             oop_median = round(median(x), 1),
             oop_median_positive = round(median(x[x > 0]), 1),
             oop_weighted_mean = round(weighted.mean(x, w), 1),
             zero_oop_pct = round(100 * weighted.mean(as.numeric(x == 0), w), 1))
}))
write.csv(fam_oop, file.path(AN, "en_family_oop.csv"), row.names = FALSE, fileEncoding = "UTF-8")
print("=== en_family_oop ==="); print(fam_oop)

print("DONE")
