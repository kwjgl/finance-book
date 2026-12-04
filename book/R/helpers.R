# 코드를 실행하는 R 책에서만 쓰는 도우미 함수(코드 없는 책에서는 쓰지 않는다).
# 각 장 맨 앞의 setup 코드 상자에서  source("../R/helpers.R")  로 불러온다.
#
# 들어 있는 것
#   theme_book()        그림 공통 모양(ggplot2)
#   book_colors         그림 공통 색(흑백 전용: 검정과 회색 명암)
#   ans(번호, 본문...)   퀴즈 정답. HTML에서는 그 자리에 접힌 상자로, PDF에서는 장 끝 "정답과 해설"로 모은다
#   print_answers()     (PDF용) 모아 둔 정답을 장 끝에 한꺼번에 찍는다. 장 맨 끝 코드 상자에서 부른다
#
# 필요한 패키지: ggplot2, knitr (book/requirements-r.txt 에 적는다)

library(ggplot2)

# 그림 색: 내지는 흑백 전용이므로 그림도 검정과 회색 명암만 쓴다(검정 100 / 70 / 40 / 15 %).
# 집단은 색이 아니라 점 모양(shape), 선 종류(linetype), 명암으로 구분한다.
book_colors <- c(primary = "#4d4d4d", accent = "#000000", accent_light = "#d9d9d9", mid = "#999999",
                 grey = "#4d4d4d", paper = "#ffffff", ink = "#000000", grid = "#d9d9d9")

theme_book <- function(base_size = 12) {
  theme_minimal(base_size = base_size) +
    theme(
      text = element_text(color = book_colors[["ink"]]),
      plot.background = element_rect(fill = book_colors[["paper"]], color = NA),
      panel.background = element_rect(fill = book_colors[["paper"]], color = NA),
      plot.title = element_text(face = "bold", size = base_size + 1),
      plot.subtitle = element_text(color = book_colors[["grey"]]),
      panel.grid.major = element_line(color = book_colors[["grid"]], linewidth = 0.3),
      panel.grid.minor = element_blank(),
      axis.text = element_text(color = book_colors[["grey"]]),
      legend.position = "bottom"
    )
}
theme_set(theme_book())

.answers <- new.env()
.answers$items <- list()

# 퀴즈 정답. label 은 문항 번호(1, 2, 3 …)만 쓴다.
# 코드 상자에  #| echo: false  와  #| output: asis  를 붙여 부른다.
ans <- function(label, ...) {
  body <- paste(c(...), collapse = "\n\n")
  if (knitr::is_html_output()) {
    cat("\n\n::: {.callout-caution collapse=\"true\" title=\"정답 보기\"}\n\n",
        "**", label, ".** ", body, "\n\n:::\n\n", sep = "")
  } else {
    .answers$items[[length(.answers$items) + 1]] <- list(label = label, body = body)
  }
  invisible(NULL)
}

print_answers <- function() {
  if (knitr::is_html_output() || length(.answers$items) == 0) return(invisible(NULL))
  cat("\n\n## 정답과 해설 {.unnumbered}\n\n")
  for (it in .answers$items) {
    cat("**", it$label, ".** ", it$body, "\n\n", sep = "")
  }
  .answers$items <- list()   # 다음 장을 위해 비운다
  invisible(NULL)
}
