// 흑백 크라운판 교재 디자인의 PDF(Typst) 책 틀. Quarto 기본 책 틀(orange-book)을 대신한다.
// 쓰는 곳: book/typst-show.typ (template-partials). 글꼴 파일은 book/fonts/.
// 책마다 달라지는 정보(표제지, 판권면, 제작 과정, 분책)는 이 파일이 아니라 book-info.typ 에 적는다.
// 판형 크라운판(176x248mm), 안쪽 34mm / 바깥 24mm / 위 29mm / 아래 29mm(본문 폭 118mm), 본문 9.5pt, 흰 바탕(칼로스 총서 판면). 내지는 처음부터 흑백 전용으로 설계했다(표지만 컬러).
// 회색 단계는 검정 100 / 70 / 40 / 15 % 네 가지와 코드 상자 바탕(5 %)만 쓴다.

#let paper = white
#let k100 = rgb("#000000")   // 검정 100 %: 제목, 본문, 굵은 선
#let k70 = rgb("#4d4d4d")    // 검정 70 %: 보조 글자, 절 번호
#let k40 = rgb("#999999")    // 검정 40 %: 가는 보조 선
#let k15 = rgb("#d9d9d9")    // 검정 15 %: 표 선, 옅은 구분선
#let code-bg = rgb("#f2f2f2") // 코드 상자 바탕(검정 5 %)
#let ink = k100
#let muted = k70
#let rule-gray = k15

#let sans-font = ("IBM Plex Sans KR",)
#let serif-font = ("Gowun Batang", "IBM Plex Sans KR")
#let mono-font = ("IBM Plex Mono", "IBM Plex Sans KR")

#import "book-info.typ" as info

#let appendix-state = state("appendix-mode", false)

// 부 구분 쪽: Lua 필터가 #part[제목] 으로 내보낸다
#let part(title) = heading(level: 1, numbering: none, supplement: [부], outlined: true, title)

// 부록: Lua 필터가 #show: appendices.with("부록", hide-parent: true) 로 내보낸다
#let appendices(title, doc, hide-parent: false) = {
  counter(heading).update(0)
  appendix-state.update(true)
  set heading(numbering: (..nums) => {
    let v = nums.pos()
    if v.len() == 1 { numbering("A", ..v) } else if v.len() <= 3 { numbering("A.1.1", ..v) }
  })
  set figure(numbering: num => numbering("A-1", counter(heading).get().first(), num))
  doc
}

// 장 소개 한 줄 (장 제목 바로 아래)
#let chapter-scene(body) = block(below: 2.2em, text(size: 10.5pt, fill: muted)[#body])

// 내용(content)에서 글자만 뽑는다(띄어쓰기 포함)
#let content-str(c) = {
  if type(c) == str { c }
  else if c == [ ] { " " }
  else if c.has("text") { c.text }
  else if c.has("children") { c.children.map(content-str).join() }
  else if c.has("body") { content-str(c.body) }
  else { "" }
}

// 설정 값이 auto 면 _quarto.yml 에서 온 값(fallback)을 쓴다
#let or-auto(v, fallback) = if v == auto { fallback } else { v }
// 비어 있는 값인지("" 또는 none 또는 빈 내용)
#let is-empty(v) = v == none or v == "" or v == [] or (type(v) == array and v.len() == 0)

// ----- 제작 과정(책 맨 끝 한 쪽). 내용은 book-info.typ 의 making-* 값. 분책 때 split_volumes.py가 1권 끝에도 붙인다 -----
#let making-page() = page(margin: (inside: 22mm, outside: 16mm, top: 16mm, bottom: 14mm), header: none, footer: none)[
  #set par(justify: false, leading: 0.75em)
  #set text(size: 9pt, fill: ink)
  #if not is-empty(info.making-kicker) [
    #text(size: 8.5pt, weight: "bold", tracking: 0.12em)[#info.making-kicker]
    #v(0.6em)
  ]
  #text(size: 19pt, weight: "bold", font: serif-font)[#info.making-title]
  #if not is-empty(info.making-intro) [
    #v(0.7em)
    #text(size: 9.5pt, font: serif-font, fill: muted)[#info.making-intro]
  ]
  #if info.making-principles.len() > 0 [
    #v(1em)
    #grid(columns: (1fr,) * info.making-principles.len(), column-gutter: 10pt,
      ..info.making-principles.map(((h, b)) => block(width: 100%)[
        #line(length: 100%, stroke: 0.8pt + ink)
        #v(0.3em)
        #text(size: 9pt, weight: "bold")[#h] \
        #text(size: 8.3pt, fill: muted)[#b]
      ])
    )
  ]
  #v(1.1em)
  #let badge(n, fill: ink) = box(width: 18pt, height: 18pt, radius: 9pt, fill: fill, align(center + horizon, text(size: 8.5pt, weight: "bold", fill: white)[#n]))
  #let step(n, s) = {
    let kind = s.at("kind", default: "plain")
    let tag = s.at("tag", default: none)
    let (bg, fg, st) = if kind == "human" { (ink, white, none) } else if kind == "gray" { (k15, ink, 0.8pt + k70) } else if kind == "light" { (white, ink, 0.8pt + k40) } else { (white, ink, 0.8pt + ink) }
    grid(columns: (18pt, 1fr), column-gutter: 8pt, align: horizon,
      badge(n, fill: if kind == "light" { k70 } else { ink }),
      block(width: 100%, fill: bg, stroke: st, radius: 4pt, inset: (x: 9pt, y: 5.5pt),
        grid(columns: (2.6cm, 3.4cm, 1fr, auto), column-gutter: 6pt, align: horizon,
          text(size: 10pt, weight: "bold", fill: fg, s.name),
          text(size: 7.6pt, fill: fg, s.at("who", default: "")),
          text(size: 7.8pt, fill: fg, s.at("what", default: "")),
          if not is-empty(tag) { text(size: 7.6pt, weight: "bold", fill: fg, tag) } else { [] },
        )))
  }
  #let inner(n, s) = grid(columns: (18pt, 1fr), column-gutter: 8pt, align: horizon,
    badge(n),
    block(width: 100%, stroke: 0.8pt + ink, radius: 4pt, inset: (x: 9pt, y: 5pt), fill: white,
      grid(columns: (2.6cm - 34pt, 3.4cm, 1fr), column-gutter: 6pt, align: horizon,
        text(size: 10pt, weight: "bold", s.name), text(size: 7.6pt, s.at("who", default: "")), text(size: 7.8pt, s.at("what", default: "")))))
  // 이어지는 loop: true 단계를 한 묶음으로 모은다
  #let groups = ()
  #for (i, s) in info.making-steps.enumerate() {
    let is-loop = s.at("loop", default: false)
    if is-loop and groups.len() > 0 and groups.last().loop {
      groups.last().items.push((i + 1, s))
    } else {
      groups.push((loop: is-loop, items: ((i + 1, s),)))
    }
  }
  #for (gi, g) in groups.enumerate() {
    if gi > 0 { v(if g.loop or groups.at(gi - 1).loop { 6pt } else { 4pt }) }
    if g.loop {
      block(width: 100%, inset: (left: 26pt, right: 0pt, top: 0pt, bottom: 0pt))[
        #block(width: 100%, stroke: (paint: ink, thickness: 0.8pt, dash: "dashed"), radius: 6pt, inset: (x: 8pt, top: 7pt, bottom: 8pt), fill: rgb("#fafafa"))[
          #text(size: 7.8pt, weight: "bold")[#info.making-loop-title] #h(0.6em) #text(size: 7.6pt, fill: muted)[#info.making-loop-note]
          #v(2pt)
          #set block(above: 3pt, below: 3pt)
          #for (n, s) in g.items { inner(n, s) }
        ]
      ]
    } else {
      for (n, s) in g.items { step(n, s) }
    }
  }
  #if not is-empty(info.making-note) [
    #v(1.1em)
    #text(size: 8.3pt, fill: muted)[#info.making-note]
  ]
  #v(1fr)
  #if not is-empty(info.making-closing) [
    #align(center, text(size: 11pt, weight: "bold", font: serif-font)[#info.making-closing])
  ]
  #v(0.6em)
]

// 빈 쪽(부 표지 뒷면, 부 표지 앞에 끼워 넣은 쪽)인지 확인한다. 빈 쪽에는 머리글과 쪽 번호를 찍지 않는다.
#let is-blank-page() = {
  let n = here().page()
  let parts = query(heading.where(level: 1)).filter(h => h.supplement == [부])
  let after-part = parts.any(h => h.location().page() == n - 1)
  let before-part = parts.any(h => h.location().page() == n + 1) and query(<before-part>).any(m => m.location().page() == n - 1)
  after-part or before-part
}

// 표 칸의 글자만 뽑는다(표 정렬 판단용).
#let tbl-plain(c) = {
  if type(c) == str { c }
  else if type(c) == content {
    if c.has("text") { c.text }
    else if c.has("children") { (c.children.map(tbl-plain) + ("",)).join() }
    else if c.has("body") { tbl-plain(c.body) }
    else { " " }
  } else { "" }
}
#let tbl-sentence-cols = state("tbl-sentence-cols", ())

#let book(
  title: "", subtitle: "", author: "", date: "", lang: "ko",
  main-color: ink, outline-depth: 3, body,
) = {
  set document(author: author, title: title)
  set page(
    width: 176mm, height: 248mm,
    margin: (inside: 34mm, outside: 24mm, top: 29mm, bottom: 29mm),
    fill: none,
  )
  set text(font: sans-font, lang: lang, size: 9.5pt, fill: ink)
  // 한글 줄바꿈을 어절(띄어쓰기) 단위로: Typst는 한글을 글자 사이에서도 끊으므로, 띄어쓰기로 나뉜 덩어리를 한 상자로 묶어 중간에서 끊기지 않게 한다.
  // 한글이 든 덩어리만 묶는다. 모든 덩어리를 묶으면 수식 안의 글자까지 상자에 들어가 루트, 윗줄(x̄), 기울임이 깨진다.
  show regex("\\S*\\p{Hangul}\\S*"): box
  // OX 문항의 답 괄호 "( )": "( O / X )"로 바꿔 오른쪽 끝에 붙이고, 줄에 자리가 모자라면 괄호째 다음 줄 오른쪽으로 내린다.
  // 괄호 묶음 앞 최소 간격 1.5em. 단어 잇기(wj)로 괄호가 쪼개지거나 다음 줄 왼쪽에 붙지 않게 한다.
  show regex("\\(\\s\\)"): it => [ #box(width: 1.5em)#sym.wj#h(1fr)#sym.wj#box[(#h(0.6em)O#h(0.5em)/#h(0.5em)X#h(0.6em))]]
  set par(leading: 0.98em, spacing: 1.3em, justify: true)
  set list(marker: ([•], [–]), indent: 0.5em, body-indent: 0.7em)
  set enum(indent: 0.5em, body-indent: 0.7em)
  set heading(numbering: (..nums) => {
    let v = nums.pos()
    if v.len() == 1 { numbering("1", ..v) } else if v.len() <= 3 { numbering("1.1.1", ..v) }
  })
  set figure(numbering: num => numbering("1-1", counter(heading).get().first(), num), gap: 1em)
  set figure.caption(position: bottom)
  show figure: set align(center)
  show figure: it => { it; v(1.6em, weak: true) }
  show figure.where(kind: "quarto-float-fig"): set figure(placement: auto, scope: "column")
  show figure.caption: set text(size: 0.9em, fill: muted)
  // 캡션 모양: "[그림 1-1] 설명" (콜론 없이 대괄호)
  show figure.caption: it => context [\[#it.supplement~#it.counter.display(it.numbering)\]~#it.body]
  // 본문의 그림과 표 참조도 캡션과 같은 "[그림 1-1]" 모양으로 묶는다. 원고에는 [@fig-이름]처럼 쓰고 조사를 바로 붙인다.
  show ref: it => if it.element != none and it.element.func() == figure { [\[#it\]] } else { it }
  show figure.caption: set align(center)
  show table: set text(size: 0.92em)
  // 짧은 표(12행 이하)는 쪽 끝에서 쪼개지지 않게 한다. 긴 표만 나뉘고, 나뉘면 머리행이 다음 쪽에 다시 나온다.
  show table: it => {
    let nc = if type(it.columns) == array { it.columns.len() } else if type(it.columns) == int { it.columns } else { 1 }
    let rows = calc.ceil(it.children.len() / calc.max(nc, 1))
    if rows <= 12 { block(breakable: false, it) } else { it }
  }
  show table: set par(leading: 0.75em, justify: false)
  // 표 정렬: 문장이 들어가는 열(본문 칸 글 길이 평균이 12자 이상)은 왼쪽 맞춤 + 양쪽 정렬,
  // 개념 이름, 숫자처럼 짧은 열과 머리행은 가운데 정렬. 좁은 칸에서 낱말 사이가 크게 벌어지면
  // 열 너비(구분선 줄표 수)를 다시 나누거나 글을 줄여 한 줄에 들어가게 한다(WRITING_GUIDE "표 규칙").
  show table: it => {
    let nc = if type(it.columns) == array { it.columns.len() } else if type(it.columns) == int { it.columns } else { 1 }
    let cells = it.children.filter(c => c.func() == table.cell)
    let total = range(nc).map(_ => 0)
    let count = range(nc).map(_ => 0)
    let i = 0
    for c in cells {
      if i >= nc {                      // 머리행(첫 nc칸)은 세지 않는다
        let col = calc.rem(i, nc)
        total.at(col) += str(tbl-plain(c.body)).clusters().len()
        count.at(col) += 1
      }
      i += 1
    }
    tbl-sentence-cols.update(range(nc).map(k => count.at(k) > 0 and total.at(k) / count.at(k) >= 12))
    it
  }
  show table.cell: it => context {
    let cols = tbl-sentence-cols.get()
    if it.y > 0 and it.x < cols.len() and cols.at(it.x) {
      set align(left)
      // 양쪽 정렬은 한 줄에 낱말이 넉넉할 때(줄마다 평균 24자 이상, 곧 넓은 칸)만 한다. 좁은 칸에서 낱말 두세 개로
      // 줄을 채우면 낱말 사이가 크게 벌어지기 때문이다. 숫자를 늘어놓은 칸(숫자가 글자의 12% 넘게)도 하지 않는다.
      layout(size => {
        let t = str(tbl-plain(it.body))
        let ch = t.clusters()
        let digits = ch.filter(c => c.match(regex("[0-9]")) != none).len()
        let lead = 0.75em.to-absolute()
        let one = measure([가]).height
        let h = measure(block(width: size.width, { set par(justify: false); it.body })).height
        let lines = calc.max(1, calc.round((h + lead) / (one + lead)))
        let j = lines >= 2 and ch.len() / lines >= 24 and (ch.len() == 0 or digits / ch.len() <= 0.12)
        { set par(justify: j); it }
      })
    } else {
      set align(center)
      it
    }
  }

  show heading: set par(justify: false)
  show figure.caption: set par(justify: false)
  show link: set text(fill: ink)
  show strong: set text(font: serif-font, weight: "bold")
  show emph: set text(font: serif-font)
  show quote: set text(font: serif-font)
  show raw: set text(font: mono-font, size: 0.88em)
  show raw.where(block: true): set par(leading: 0.62em)
  // Quarto는 코드를 #Skylighting(색 입힌 상자)로, 결과를 #block[...]으로 감싸 낸다. 둘 사이 간격을 좁힌다.
  show block.where(fill: code-bg): set block(above: 1.2em, below: 1.2em)
  show block.where(fill: code-bg): set par(leading: 0.6em, justify: false)
  show block.where(fill: none, stroke: none, inset: 0pt, width: auto): set block(above: 0.5em, below: 0.5em)
  show raw.where(block: true): it => block(width: 100%, fill: code-bg, inset: (x: 9pt, y: 7pt), radius: 4pt, breakable: true, above: 0.9em, below: 0.9em, it)

  // ----- 표제지(속표지)와 판권면: 제목, 부제, 영문 제목, 선, 지은이, 출판사. 내용은 book-info.typ -----
  let title-str = content-str(title)
  let title-words = title-str.split(" ")
  let lines = or-auto(info.title-lines,
    if title-words.len() > 1 { (title-words.slice(0, -1).join(" "), title-words.last()) } else { (title-str,) })
  let author-name = or-auto(info.author-name, author)
  let author-line = author-name + info.author-suffix
  // 분책을 켰을 때만 권 이름을 찍는다. vi: 0이면 1권, 1이면 2권.
  // 2권 표제지와 판권면은 책 맨 끝에 찍고, split_volumes.py가 2권 맨 앞으로 옮긴다.
  let split = info.split-volumes and info.volumes.len() >= 2
  let vol(vi) = if split { info.volumes.at(vi) } else { none }
  let title-page(vi) = page(margin: (x: 22mm, top: 0mm, bottom: 0mm), header: none, footer: none)[
    #v(3fr)
    // 줄 간격은 pt로 준다. em으로 주면 본문 글자 크기(10pt) 기준이 되어 38pt 제목 두 줄이 붙어 보인다.
    #set par(leading: 14pt, justify: false)
    #lines.map(l => text(size: 38pt, weight: "bold", fill: ink, l)).join(linebreak())
    #if vol(vi) != none [
      #v(0.9em)
      #text(size: 15pt, weight: "bold", fill: ink)[#vol(vi).label] #h(0.4em) #text(size: 10.5pt, fill: muted)[#vol(vi).at("desc", default: "")]
    ]
    #if not is-empty(subtitle) [
      #v(1.2em)
      #text(size: 13.5pt, weight: "bold", fill: ink)[#subtitle]
    ]
    #if not is-empty(info.english-title) [
      #v(1em)
      #text(size: 9.5pt, fill: muted, info.english-title)
    ]
    #v(1.6em)
    #line(length: 2.6cm, stroke: 1.6pt + ink)
    #v(1.2em)
    #text(size: 11.5pt, weight: "bold", fill: ink, author-line) #h(0.3em) #text(size: 9.5pt, fill: muted, info.author-role)
    #v(4fr)
    #if not is-empty(info.publisher-mark) [
      #text(size: 9.5pt, tracking: 0.28em, weight: "bold", fill: muted)[#info.publisher-mark]
    ]
    #v(1.6cm)
  ]
  // 판권면 항목: 값이 비어 있으면 그 줄을 뺀다
  let rows(items) = {
    let out = ()
    for (k, val) in items {
      let val = or-auto(val, author-line)
      if not is-empty(val) { out.push([#k]); out.push([#val]) }
    }
    out
  }
  let colophon-page(vi) = page(margin: (x: 22mm, top: 0mm, bottom: 0mm), header: none, footer: none)[
    #set par(leading: 0.8em, justify: false)
    #set text(size: 8.8pt, fill: muted)
    #v(1fr)
    #text(size: 10pt, weight: "bold", fill: ink)[#title#if vol(vi) != none [ #vol(vi).label]]
    #if not is-empty(subtitle) [ \ #subtitle]
    #if not is-empty(info.colophon-notice) [
      #v(1em)
      #info.colophon-notice
    ]
    #let r1 = rows(info.colophon-items)
    #let r2 = rows(info.colophon-contact-items)
    #if r1.len() > 0 [
      #v(1.4em)
      #grid(columns: (2.6cm, 1fr), row-gutter: 0.7em, ..r1)
    ]
    #if r2.len() > 0 [
      #v(1.2em)
      #grid(columns: (2.6cm, 1fr), row-gutter: 0.7em, ..r2)
    ]
    #let holder = or-auto(info.copyright-holder, author-name)
    #if not is-empty(holder) or not is-empty(info.copyright-text) [
      #v(1.2em)
      #if not is-empty(holder) [ⓒ #holder #info.copyright-year \ ]
      #info.copyright-text
    ]
    #v(1.6cm)
  ]
  title-page(0)
  colophon-page(0)

  // ----- 머리쪽: 장 첫 쪽에는 없음, 바깥 모서리에 쪽 번호와 장 이름 -----
  set page(
    header: context {
      let n = counter(page).get().first()
      if is-blank-page() { return }
      let starts = query(heading.where(level: 1)).any(h => h.location().page() == n)
      if starts { return }
      let prev = query(heading.where(level: 1).before(here()))
      if prev.len() == 0 { return }
      let name = prev.last().body
      set text(size: 8.5pt, fill: muted)
      if calc.odd(n) { align(right, name) } else { align(left, name) }
    },
    footer: context {
      let n = counter(page).get().first()
      if is-blank-page() { return }
      set text(size: 8.5pt, fill: muted)
      if calc.odd(n) { align(right)[#n] } else { align(left)[#n] }
    },
  )

  // ----- 제목 -----
  show heading: it => {
    if it.level == 1 and it.supplement == [부] {
      // 부 구분 쪽: 오른쪽(홀수) 쪽에서 시작하고 뒷면은 비운다. 분책하면 2권도 부 첫 쪽에서 나뉜다.
      // 앞 장의 마지막 내용 위치를 표시해 둔다(그 뒤 부 표지 앞에 빈 쪽이 끼면 머리글과 쪽 번호를 지우는 데 씀).
      [#metadata(none) <before-part>]
      pagebreak(weak: true, to: "odd")
      set par(leading: 0.7em)
      v(1fr)
      text(size: 11pt, tracking: 0.35em, fill: muted)[PART]
      v(0.6em)
      text(size: 28pt, weight: "bold", fill: ink)[#it.body]
      v(0.9em)
      line(length: 2.2cm, stroke: 1.4pt + ink)
      v(2fr)
      pagebreak(to: "odd")
    } else if it.level == 1 {
      // 장 시작: 새 쪽, 작게 자간 넓힌 "1장", 큰 장 제목, 짧은 선
      pagebreak(weak: true)
      counter(figure.where(kind: "quarto-float-fig")).update(0)
      counter(figure.where(kind: "quarto-float-tbl")).update(0)
      counter(figure.where(kind: image)).update(0)
      counter(figure.where(kind: table)).update(0)
      set par(leading: 0.7em)
      v(2.4cm)
      if it.numbering != none {
        context {
          let appendix = appendix-state.at(it.location())
          let nums = counter(heading).at(it.location())
          text(size: 9.5pt, tracking: 0.35em, fill: muted, weight: "medium")[
            #if appendix { [부록 #numbering("A", ..nums)] } else { [#numbering("1", ..nums)장] }
          ]
        }
        v(0.5em)
      }
      text(size: 25pt, weight: "bold", fill: ink)[#it.body]
      v(0.9em)
      line(length: 2.2cm, stroke: 1.2pt + ink)
      v(0.8em)
    } else if it.level == 2 {
      v(2.2em, weak: true)
      block(below: 1.0em, sticky: true, text(size: 14pt, weight: "bold", fill: ink)[
        #if it.numbering != none { text(fill: k70)[#counter(heading).display(it.numbering)]; h(0.6em) }
        #it.body
      ])
    } else if it.level == 3 {
      v(1.8em, weak: true)
      block(below: 0.9em, sticky: true, text(size: 11.5pt, weight: "bold", fill: ink)[
        #if it.numbering != none { text(fill: muted)[#counter(heading).display(it.numbering)]; h(0.6em) }
        #it.body
      ])
    } else {
      v(1.4em, weak: true)
      block(below: 0.8em, sticky: true, text(size: 10pt, weight: "bold", fill: ink)[#it.body])
    }
  }

  // ----- 차례 -----
  show outline.entry.where(level: 1): it => {
    v(0.9em, weak: true)
    if it.element.supplement == [부] {
      text(size: 10.5pt, weight: "bold", fill: k70)[#it]
    } else {
      text(weight: "bold", fill: ink)[#it]
    }
  }
  show outline.entry.where(level: 2): set text(size: 9.5pt)
  show outline.entry.where(level: 3): set text(size: 9pt, fill: muted)
  {
    show heading: it => {
      pagebreak(weak: true)
      v(2.4cm)
      text(size: 25pt, weight: "bold", fill: ink)[#it.body]
      v(0.9em)
      line(length: 2.2cm, stroke: 1.2pt + ink)
      v(1em)
    }
    outline(title: [차례], depth: outline-depth, indent: 1.2em)
  }

  body

  // 제작 과정(책 맨 끝). 분책 때 split_volumes.py가 1권 끝에도 붙인다
  if info.making-enabled { making-page() }

  // 2권 표제지와 판권면: 분책을 켰을 때만 책 맨 끝에 찍고, split_volumes.py가 2권 맨 앞으로 옮긴다
  if split {
    title-page(1)
    colophon-page(1)
  }
}
