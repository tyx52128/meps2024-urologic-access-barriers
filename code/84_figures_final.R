# 84 Final figure package for BMC Health Services Research (scheme 2, locked).
# Compliance: figure titles and legends live in the manuscript, not in the graphic;
# canvas sized to the full-column width 170 mm (6.69 in); 300 dpi; LZW TIFF; EPS vector.
library(ggplot2)
AN  <- "C:/Users/Administrator/Doubao/chats/2026-12-20/new-chat-1/analysis"
OUT <- file.path(AN, "figures")
dir.create(OUT, showWarnings = FALSE)

# ---------------- Figure 1: participant flow (no in-graphic title) ----------------
p <- ggplot() + xlim(0, 100) + ylim(0, 112) + theme_void()

add_box <- function(x, y, w, h, text, fc = "#FFFFFF", ec = "#222222", fs = 2.6, bold = FALSE) {
  p <<- p +
    geom_rect(aes(xmin = x, xmax = x + w, ymin = y, ymax = y + h),
              fill = fc, color = ec, linewidth = 0.4) +
    annotate("text", x = x + w / 2, y = y + h / 2, label = text,
             size = fs, fontface = if (bold) "bold" else "plain", lineheight = 1.35)
}
add_arrow <- function(x1, y1, x2, y2) {
  p <<- p +
    geom_segment(aes(x = x1, y = y1, xend = x2, yend = y2),
                 arrow = arrow(length = unit(0.1, "in"), type = "closed"),
                 linewidth = 0.4, color = "#222222")
}

add_box(25, 100, 50, 9,
        "HC-256, 2024 Full-Year Consolidated\n19,140 persons; 18,683 with PERWT24F > 0", bold = TRUE)
add_box(25, 86, 50, 8,
        "Conditions from HC-255 (CCSR1X); link verified via HC-254I")
add_arrow(50, 100, 50, 94)

add_box(25, 72, 50, 8,
        "Adults aged 18 years or older with PERWT24F > 0\nAdult analytic sample: 14,975 persons")
add_arrow(50, 86, 50, 80)

add_box(6, 52, 40, 11,
        "Case candidates (stone GEN005 / BPH GEN012)\n453 adults after deduplication\n131 with co-occurring cancer", fc = "#F2F2F2")
add_box(54, 52, 40, 11,
        "Non-case adults\n14,522 persons\n1,993 with co-occurring cancer", fc = "#F2F2F2")
add_arrow(40, 72, 26, 63)
add_arrow(60, 72, 74, 63)

add_box(6, 38, 40, 8, "Excluded 131 with CANCERDX = 1", fs = 2.3)
add_box(54, 38, 40, 8, "Excluded 1,993 with CANCERDX = 1", fs = 2.3)
add_arrow(26, 52, 26, 46)
add_arrow(74, 52, 74, 46)

add_box(6, 18, 40, 11,
        "Final case sample: 322 adults\nWeighted population 4,800,257\nDescriptive and association analysis", bold = TRUE)
add_box(54, 18, 40, 11,
        "Control sample: 12,529 adults\nWeighted population 229,102,899\nDescriptive and association analysis", bold = TRUE)
add_arrow(26, 38, 26, 29)
add_arrow(74, 38, 74, 29)

ggsave(file.path(OUT, "fig1_flowchart_final.png"), p, width = 6.69, height = 7.6, dpi = 300, bg = "white")
ggsave(file.path(OUT, "fig1_flowchart_final.tif"), p, width = 6.69, height = 7.6, dpi = 300, bg = "white",
       device = grDevices::tiff, compression = "lzw")
ggsave(file.path(OUT, "fig1_flowchart_final.eps"), p, width = 6.69, height = 7.6, device = "eps")
cat("SAVED fig1_flowchart_final\n")

# ---------------- Figure 2: weighted burden bar (no in-graphic title/caption) ----------------
f2 <- read.csv(file.path(AN, "en_fig2.csv"), check.names = FALSE, stringsAsFactors = FALSE)
short <- c("Paying medical bills difficult" = "Bills difficult to pay",
           "Bills paid in installments" = "Bills in installments",
           "Medical debt" = "Medical debt",
           "Delayed medical care" = "Delayed medical care",
           "Could not afford medical care" = "Could not afford care",
           "Delayed prescription medicines" = "Delayed Rx medicines",
           "Could not afford medicines" = "Could not afford Rx")
df <- data.frame(
  outcome = rep(f2$outcome, 2),
  group = rep(c("Cases (stone + BPH)", "Controls"), each = nrow(f2)),
  pct = c(f2$case_pct, f2$control_pct)
)
df$outcome <- factor(df$outcome, levels = f2$outcome)

pb <- ggplot(df, aes(x = outcome, y = pct, fill = group)) +
  geom_col(position = position_dodge(0.9), width = 0.75) +
  geom_text(aes(label = sprintf("%.1f%%", pct)), position = position_dodge(0.9),
            vjust = -0.4, size = 2.4) +
  scale_fill_manual(values = c("#4C78A8", "#B0B0B0")) +
  scale_x_discrete(labels = short) +
  labs(x = NULL, y = "Weighted proportion (%)", fill = NULL) +
  ylim(0, max(df$pct) + 8) +
  theme_bw() +
  theme(axis.text.x = element_text(angle = 18, hjust = 1, size = 6.5),
        axis.text.y = element_text(size = 7),
        legend.title = element_blank(),
        legend.position = "upper right",
        panel.grid.major.x = element_blank(),
        panel.grid.major.y = element_blank(),
        plot.margin = margin(8, 8, 12, 10))

ggsave(file.path(OUT, "fig2_burden_bar_final.png"), pb, width = 6.69, height = 3.6, dpi = 300, bg = "white")
ggsave(file.path(OUT, "fig2_burden_bar_final.tif"), pb, width = 6.69, height = 3.6, dpi = 300, bg = "white",
       device = grDevices::tiff, compression = "lzw")
ggsave(file.path(OUT, "fig2_burden_bar_final.eps"), pb, width = 6.69, height = 3.6, device = "eps")
cat("SAVED fig2_burden_bar_final\n")

# ---------------- Figure 3: forest plot (unadjusted OR vs adjusted aOR) ----------------
ind <- read.csv(file.path(AN, "locked_or_table_ind.csv"), check.names = FALSE,
                stringsAsFactors = FALSE)
fam <- read.csv(file.path(AN, "locked_or_table_fam.csv"), check.names = FALSE,
                stringsAsFactors = FALSE)
ind$layer <- "Individual"
fam$layer <- "Family"

build <- function(d) {
  c1 <- data.frame(layer = d$layer, outcome = d$outcome, type = "Unadjusted OR",
                    est = d$crude_or, lo = d$crude_lo, hi = d$crude_hi)
  c2 <- data.frame(layer = d$layer, outcome = d$outcome, type = "Adjusted aOR",
                    est = d$adj_or, lo = d$adj_lo, hi = d$adj_hi)
  rbind(c1, c2)
}
df <- rbind(build(ind), build(fam))
df$layer <- factor(df$layer, levels = c("Individual", "Family"))
df$type  <- factor(df$type,  levels = c("Unadjusted OR", "Adjusted aOR"))
df$y <- paste(df$layer, df$outcome, sep = "||")
lev <- c(rev(paste("Family", fam$outcome, sep = "||")),
         rev(paste("Individual", ind$outcome, sep = "||")))
df$y <- factor(df$y, levels = lev)

fp <- ggplot(df, aes(x = est, y = y, color = type, shape = type)) +
  geom_vline(xintercept = 1, linetype = "dashed", linewidth = 0.4, color = "#555555") +
  geom_errorbarh(aes(xmin = lo, xmax = hi), height = 0.18, linewidth = 0.4,
                 position = position_dodge(width = 0.45)) +
  geom_point(size = 2.1, position = position_dodge(width = 0.45)) +
  facet_grid(layer ~ type, scales = "free_y", space = "free_y") +
  scale_x_log10() +
  scale_color_manual(values = c("#9AA0A6", "#2F6F9F")) +
  scale_shape_manual(values = c(1, 16)) +
  scale_y_discrete(labels = function(z) sub("^.*\\|\\|", "", z)) +
  labs(x = "Odds ratio (95% CI, log scale)", y = NULL, color = NULL, shape = NULL) +
  theme_bw() +
  theme(legend.position = "top",
        axis.text.y = element_text(size = 6.8),
        axis.text.x = element_text(size = 7.5),
        strip.text = element_text(size = 8),
        panel.grid.major.y = element_blank())

ggsave(file.path(OUT, "fig3_forest_final.png"), fp, width = 6.69, height = 5.2,
       dpi = 300, bg = "white")
ggsave(file.path(OUT, "fig3_forest_final.tif"), fp, width = 6.69, height = 5.2,
       dpi = 300, bg = "white", device = grDevices::tiff, compression = "lzw")
ggsave(file.path(OUT, "fig3_forest_final.eps"), fp, width = 6.69, height = 5.2,
       device = "eps")
cat("SAVED fig3_forest_final\n")
