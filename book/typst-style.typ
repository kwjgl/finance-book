// PDF(Typst)에서 책 틀(typst/book-design.typ) 밖의 설정: 상자(callout) 모양.
// 글꼴 파일은 book/fonts/ (_quarto.yml 의 font-paths). 디자인 명세는 WRITING_GUIDE.md 참고.
//
// 내지는 흑백 전용이다. 상자 종류는 색이 아니라 테두리 모양과 기호로 구분한다.
//   정의 ◆ 실선 / 주의 ▲ 굵은 왼쪽 선 / 팁 ● 점선 / 퀴즈와 정답 ? 이중선 / 노트, 학습 목표, 코드 읽기 ◇ 가는 실선
// 종류는 상자 제목의 첫 낱말로 가린다: "정의…", "주의…", "팁…", "퀴즈…", "정답…", 그 밖은 노트.
#let ink = rgb("#000000")   // 상자는 모두 검정 선. 종류는 선 모양, 굵기와 앞의 기호로 구분한다
#let sans-font = ("IBM Plex Sans KR",)

#let callout-kind(t) = {
  if t.starts-with("정의") { "def" }
  else if t.starts-with("주의") { "warn" }
  else if t.starts-with("팁") { "tip" }
  else if t.starts-with("퀴즈") or t.starts-with("정답") { "quiz" }
  else { "note" }
}

// 제목(content)에서 글자만 뽑는다. (repr를 쓰면 "[정의…" 처럼 되어 종류 판별이 틀어진다)
#let plain(c) = {
  if type(c) == str { c }
  else if type(c) == content {
    if c.has("text") { c.text }
    else if c.has("children") { c.children.map(plain).join() }
    else if c.has("body") { plain(c.body) }
    else { " " }
  } else { "" }
}

#let callout(body: [], title: "", background_color: none, icon: none, icon_color: none, body_background_color: none) = {
  let t = plain(title).trim()
  let kind = callout-kind(t)
  let color = ink
  let symbol = (def: "◆", warn: "▲", tip: "●", quiz: "?", note: "◇").at(kind)
  let inner = [
    #text(font: sans-font, weight: "bold", fill: color, size: 0.95em)[#symbol #h(0.25em) #title]
    #if body != [] { v(0.1em); body }
  ]
  if kind == "warn" {
    // 굵은 왼쪽 선 + 가는 나머지 테두리
    block(breakable: true, width: 100%, above: 1.2em, below: 1.2em, radius: (right: 4pt),
      stroke: (left: 4pt + ink, rest: 0.9pt + ink), inset: (left: 12pt, rest: 9pt), inner)
  } else if kind == "tip" {
    // 점선
    block(breakable: true, width: 100%, above: 1.2em, below: 1.2em, radius: 5pt,
      stroke: (paint: ink, thickness: 0.8pt, dash: "dotted"), inset: (x: 10pt, y: 9pt), inner)
  } else if kind == "quiz" {
    // 이중선: 바깥 선과 안쪽 선. 퀴즈와 정답은 양쪽 정렬을 끈다(OX 괄호가 다음 줄로 내려갈 때 앞 줄이 벌어지지 않게).
    block(breakable: true, width: 100%, above: 1.2em, below: 1.2em, radius: 5pt,
      stroke: 0.6pt + ink, inset: 2.2pt,
      block(width: 100%, radius: 3pt, stroke: 0.6pt + ink, inset: (x: 9pt, y: 8pt), { set par(justify: false); inner }))
  } else if kind == "def" {
    // 굵은 실선
    block(breakable: true, width: 100%, above: 1.2em, below: 1.2em, radius: 5pt,
      stroke: 1.2pt + ink, inset: (x: 10pt, y: 9pt), inner)
  } else {
    // 노트: 가는 실선
    block(breakable: true, width: 100%, above: 1.2em, below: 1.2em, radius: 5pt,
      stroke: 0.5pt + ink, inset: (x: 10pt, y: 9pt), inner)
  }
}
