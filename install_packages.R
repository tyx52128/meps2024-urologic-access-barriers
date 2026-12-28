# R 4.6.2 — install required packages once.
# Run: source("install_packages.R")
pkgs <- c("survey", "ggplot2", "dplyr", "haven")
install.packages(pkgs, repos = "https://cloud.r-project.org")
