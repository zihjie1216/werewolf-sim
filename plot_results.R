# plot_results.R
# 讀取 results.csv,畫出兩張圖並算出「公平範圍」表。
# 使用方式:把這個檔案和 results.csv 放在同一個資料夾,
#          在 RStudio 打開本檔後,先執行 Session -> Set Working Directory -> To Source File Location,
#          再按右上角 Source。
# 輸出:figure1_win_vs_q.png、figure2_skills_vs_plain.png、balance_table.csv
# 只用 R 內建繪圖功能,不需要安裝任何套件。

dat <- read.csv("results.csv")

# ---- 字型設定:Windows 要指定中文字型,否則圖上的中文會變成方框 ----
if (.Platform$OS.type == "windows") {
  windowsFonts(CH = windowsFont("Microsoft JhengHei"))
  fam <- "CH"
} else {
  fam <- "sans"
}

boards <- c(6, 9, 12)
cols <- c("6" = "#1b7837", "9" = "#2166ac", "12" = "#b2182b")

main <- dat[dat$scenario == "skills", ]
plain <- dat[dat$scenario == "plain", ]
main <- main[order(main$n_players, main$q), ]
plain <- plain[order(plain$n_players, plain$q), ]

# ---- 圖 1:好人勝率 vs q(有技能版),含 95% 信賴區間 ----
png("figure1_win_vs_q.png", width = 1600, height = 1000, res = 200)
par(family = fam, mar = c(5, 5, 4, 2))
plot(NA, xlim = c(0, 1), ylim = c(0, 1),
     xlab = "好人推理能力 q(0 = 完全亂投,1 = 一定投中狼)",
     ylab = "好人勝率",
     main = "不同人數板子的好人勝率(有技能版,每點 20,000 場)")
rect(0, 0.45, 1, 0.55, col = "#e6e6e6", border = NA)   # 公平範圍:45% 到 55%
abline(h = 0.5, lty = 2)
for (n in boards) {
  d <- main[main$n_players == n, ]
  col_n <- cols[as.character(n)]
  polygon(c(d$q, rev(d$q)), c(d$ci_low, rev(d$ci_high)),
          col = adjustcolor(col_n, alpha.f = 0.25), border = NA)
  lines(d$q, d$good_win_rate, col = col_n, lwd = 3)
}
legend("topleft", legend = paste0(boards, " 人局"), col = cols[as.character(boards)],
       lwd = 3, bty = "n")
text(0.98, 0.5, "灰色帶 = 公平範圍(45% 到 55%)", adj = c(1, -0.8), cex = 0.8)
dev.off()

# ---- 圖 2:有技能 vs 白板(神職沒有技能),每個人數一格 ----
png("figure2_skills_vs_plain.png", width = 2000, height = 800, res = 200)
par(family = fam, mfrow = c(1, 3), mar = c(5, 4, 4, 1))
for (n in boards) {
  s <- main[main$n_players == n, ]
  p <- plain[plain$n_players == n, ]
  plot(NA, xlim = c(0, 1), ylim = c(0, 1),
       xlab = "推理能力 q", ylab = "好人勝率", main = paste0(n, " 人局"))
  abline(h = 0.5, lty = 2)
  lines(s$q, s$good_win_rate, col = cols[as.character(n)], lwd = 3)
  lines(p$q, p$good_win_rate, col = "gray40", lwd = 3, lty = 3)
  legend("topleft", legend = c("有技能", "白板"),
         col = c(cols[as.character(n)], "gray40"), lwd = 3, lty = c(1, 3), bty = "n")
}
dev.off()

# ---- 表:每個人數的「公平範圍」(好人勝率落在 45% 到 55% 的 q)----
rows <- list()
for (n in boards) {
  d <- main[main$n_players == n, ]
  ok <- d[abs(d$good_win_rate - 0.5) <= 0.05, ]
  closest <- d[which.min(abs(d$good_win_rate - 0.5)), ]
  rows[[as.character(n)]] <- data.frame(
    n_players = n,
    balanced_q_min = if (nrow(ok) > 0) min(ok$q) else NA,
    balanced_q_max = if (nrow(ok) > 0) max(ok$q) else NA,
    closest_q = closest$q,
    win_rate_at_closest = closest$good_win_rate
  )
}
balance <- do.call(rbind, rows)
write.csv(balance, "balance_table.csv", row.names = FALSE)
print(balance)
cat("完成:已產生 figure1_win_vs_q.png、figure2_skills_vs_plain.png、balance_table.csv\n")
