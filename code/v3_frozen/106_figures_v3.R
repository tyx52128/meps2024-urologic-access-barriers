# 106 Figure 2/3 v3 (MEPS 2024): individual 5 outcomes + cancer-free family 4.
# Style inherited from 84_figures_final.R: 6.69 in width, 300 dpi, blue/grey, no in-graphic title.
suppressMessages({library(ggplot2)})
AUD <- "<AUDIT_DIR>"
OUT <- "<WORK_ROOT>/Figures_v3"
dir.create(OUT, showWarnings=FALSE, recursive=TRUE)

ind <- read.csv(file.path(AUD,"v3_individual_or.csv"), check.names=FALSE, stringsAsFactors=FALSE)
fam <- read.csv(file.path(AUD,"v3_family_or.csv"), check.names=FALSE, stringsAsFactors=FALSE)
fam <- fam[fam$sample=="primary_noCancer",]

ind_lab <- c("Delayed medical care"="Delayed medical care",
             "Could not afford medical care"="Could not afford medical care",
             "Delayed prescription medicines"="Delayed Rx medicines",
             "Could not afford prescription medicines"="Could not afford Rx medicines",
             "Any access barrier (composite)"="Any access barrier (composite)")
fam_lab <- c("Difficulty paying bills"="Difficulty paying bills",
             "Bills paid in installments"="Bills in installments",
             "Medical debt"="Medical debt",
             "Unable to pay family bills (all-family denominator)"="Unable to pay bills")

# ---------------- Figure 2: grouped bars, two panels ----------------
d2i <- data.frame(layer="Individual",
                 outcome=ind_lab[ind$outcome],
                 cases=ind$case_wpct, controls=ind$ctrl_wpct,
                 stringsAsFactors=FALSE)
d2f <- data.frame(layer="Family (cancer-free)",
                 outcome=fam_lab[fam$outcome],
                 cases=fam$case_wpct, controls=fam$ctrl_wpct,
                 stringsAsFactors=FALSE)
d2 <- rbind(d2i,d2f)
d2$layer <- factor(d2$layer, levels=c("Individual","Family (cancer-free)"))
# keep within-panel order as listed
d2$outcome <- factor(d2$outcome,
  levels=c(ind_lab, fam_lab))
long <- rbind(
  data.frame(layer=d2$layer, outcome=d2$outcome, group="Cases", pct=d2$cases),
  data.frame(layer=d2$layer, outcome=d2$outcome, group="Controls", pct=d2$controls))
long$group <- factor(long$group, levels=c("Cases","Controls"))

p2 <- ggplot(long, aes(x=outcome, y=pct, fill=group)) +
  geom_col(position=position_dodge(0.9), width=0.78) +
  geom_text(aes(label=sprintf("%.2f%%", pct)),
            position=position_dodge(0.9), vjust=-0.4, size=2.1) +
  facet_wrap(~layer, ncol=1, scales="free_x", strip.position="right") +
  scale_fill_manual(values=c("Cases"="#4C78A8","Controls"="#B0B0B0")) +
  labs(x=NULL, y="Survey-weighted proportion (%)", fill=NULL) +
  scale_y_continuous(limits=c(0,16.5), expand=expansion(mult=c(0,0.02))) +
  theme_bw(base_size=8) +
  theme(axis.text.x=element_text(angle=20, hjust=1, size=6.6),
        axis.text.y=element_text(size=7),
        legend.title=element_blank(), legend.position="top",
        panel.grid.major.x=element_blank(),
        panel.grid.minor.y=element_blank(),
        strip.text=element_text(size=8, face="bold"),
        plot.margin=margin(8,10,10,8))

ggsave(file.path(OUT,"fig2_burden_bar_v3.png"), p2, width=6.69, height=5.4, dpi=300, bg="white")
ggsave(file.path(OUT,"fig2_burden_bar_v3.pdf"), p2, width=6.69, height=5.4, device=cairo_pdf, bg="white")
ggsave(file.path(OUT,"fig2_burden_bar_v3.tif"), p2, width=6.69, height=5.4, dpi=300,
       device=grDevices::tiff, compression="lzw", bg="white")
cat("SAVED fig2\n")

# ---------------- Figure 3: forest, crude vs adjusted, two panels ----------------
build <- function(d, layer, lab) {
  o <- lab[d$outcome]
  rbind(
    data.frame(layer=layer, outcome=o, type="Unadjusted OR",
               est=d$crude_or, lo=d$crude_lo, hi=d$crude_hi),
    data.frame(layer=layer, outcome=o, type="Adjusted aOR",
               est=d$adj_or, lo=d$adj_lo, hi=d$adj_hi))
}
d3 <- rbind(build(ind,"Individual",ind_lab), build(fam,"Family (cancer-free)",fam_lab))
d3$layer <- factor(d3$layer, levels=c("Individual","Family (cancer-free)"))
d3$type  <- factor(d3$type, levels=c("Unadjusted OR","Adjusted aOR"))
# global y levels bottom-to-top so first outcome is top within each facet
top2bottom <- c(ind_lab, fam_lab)
d3$y <- factor(paste(d3$layer,d3$outcome,sep="||"),
               levels=rev(paste(rep(c("Individual","Family (cancer-free)"),
                                    c(nrow(ind),nrow(fam))), top2bottom, sep="||")))

p3 <- ggplot(d3, aes(x=est, y=y, color=type, shape=type)) +
  geom_vline(xintercept=1, linetype="dashed", linewidth=0.4, color="#555555") +
  geom_errorbarh(aes(xmin=lo, xmax=hi), height=0.18, linewidth=0.4,
                 position=position_dodge(width=0.5)) +
  geom_point(size=2.1, position=position_dodge(width=0.5)) +
  facet_grid(layer~., scales="free_y", space="free_y") +
  scale_x_log10(limits=c(0.08,3.2), breaks=c(0.1,0.25,0.5,1,2,3)) +
  scale_color_manual(values=c("Unadjusted OR"="#9AA0A6","Adjusted aOR"="#2F6F9F")) +
  scale_shape_manual(values=c("Unadjusted OR"=1,"Adjusted aOR"=16)) +
  scale_y_discrete(labels=function(z) sub("^.*\\|\\|","",z)) +
  labs(x="Odds ratio (95% CI, log scale)", y=NULL, color=NULL, shape=NULL) +
  theme_bw(base_size=8) +
  theme(legend.position="top",
        axis.text.y=element_text(size=6.8),
        axis.text.x=element_text(size=7.2),
        strip.text=element_text(size=8, face="bold"),
        panel.grid.major.y=element_blank(),
        panel.grid.minor.x=element_blank(),
        plot.margin=margin(8,10,10,8))

ggsave(file.path(OUT,"fig3_forest_v3.png"), p3, width=6.69, height=5.8, dpi=300, bg="white")
ggsave(file.path(OUT,"fig3_forest_v3.pdf"), p3, width=6.69, height=5.8, device=cairo_pdf, bg="white")
ggsave(file.path(OUT,"fig3_forest_v3.tif"), p3, width=6.69, height=5.8, dpi=300,
       device=grDevices::tiff, compression="lzw", bg="white")
cat("SAVED fig3\n")
