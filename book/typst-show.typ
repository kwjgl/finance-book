// Quarto 기본 책 틀(orange-book) 대신 이 저장소의 책 틀을 쓴다. 틀 본체는 typst/book-design.typ
#import "typst/book-design.typ": book, part, appendices, chapter-scene

#show: book.with(
$if(title)$
  title: [$title$],
$endif$
$if(subtitle)$
  subtitle: [$subtitle$],
$endif$
$if(by-author)$
  author: "$for(by-author)$$it.name.literal$$sep$, $endfor$",
$endif$
$if(date)$
  date: "$date$",
$endif$
$if(lang)$
  lang: "$lang$",
$endif$
$if(toc-depth)$
  outline-depth: $toc-depth$,
$endif$
)
