# exact.R:白板版、全隨機、屠邊規則的「好人精確勝率」
# 規則:夜晚狼人在存活好人中隨機刀一人;白天在全部存活者中隨機放逐一人。
# 預期結果(由 Python 版 exact.py 算出):
#   5人 0.25 / 6人 0.08888889 / 9人 0.028125 / 12人 0.03575345

memo <- new.env()   # 記憶表:算過的狀態不重算

# w = 存活狼數,civ = 存活平民數,god = 存活神職數(夜晚剛開始時)
p_good <- function(w, civ, god) {
  key <- paste(w, civ, god)
  if (!is.null(memo[[key]])) return(memo[[key]])

  result <- 0
  total_good <- civ + god

  # 夜晚:刀平民或刀神職
  night <- list(
    list(civ - 1, god, civ / total_good),
    list(civ, god - 1, god / total_good)
  )
  for (n in night) {
    civ2 <- n[[1]]; god2 <- n[[2]]; pr <- n[[3]]
    if (pr == 0) next
    if (civ2 == 0 || god2 == 0) next      # 屠邊,狼人勝

    # 白天:放逐狼、平民或神職
    total <- w + civ2 + god2
    day <- list(
      list(w - 1, civ2, god2, w / total),
      list(w, civ2 - 1, god2, civ2 / total),
      list(w, civ2, god2 - 1, god2 / total)
    )
    for (d in day) {
      w3 <- d[[1]]; civ3 <- d[[2]]; god3 <- d[[3]]; p2 <- d[[4]]
      if (p2 == 0) next
      if (w3 == 0) {
        result <- result + pr * p2                      # 狼全出局,好人勝
      } else if (civ3 == 0 || god3 == 0) {
        next                                            # 屠邊,狼人勝
      } else {
        result <- result + pr * p2 * p_good(w3, civ3, god3)
      }
    }
  }

  assign(key, result, envir = memo)
  result
}

cases <- list("5人" = c(1, 2, 2), "6人" = c(2, 2, 2),
              "9人" = c(3, 3, 3), "12人" = c(4, 4, 4))
for (name in names(cases)) {
  s <- cases[[name]]
  cat(name, p_good(s[1], s[2], s[3]), "\n")
}
