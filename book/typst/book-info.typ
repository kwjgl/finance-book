// =====================================================================================
// 책 정보 (PDF의 표제지, 판권면, 제작 과정 쪽, 분책 설정)
// 새 책을 시작하면 이 파일만 고치면 됩니다. 디자인 파일(book-design.typ)은 건드리지 않아도 됩니다.
//
// 제목, 부제, 지은이는 _quarto.yml 의 book: title / subtitle / author 에서 가져옵니다.
// 아래에서 auto 라고 적힌 값은 _quarto.yml 의 값을 그대로 쓴다는 뜻입니다.
// 값을 "" (빈 글자)로 두면 그 줄은 PDF에 찍히지 않습니다.
// 글자 안에 @ 를 쓰려면 \@ 로 적습니다(예: "name\@example.com"). 글자 안의 큰따옴표는 \" 로 적습니다.
// =====================================================================================

// ----- 표제지(속표지) -----

// 표제지의 큰 제목 줄 나눔. auto 면 _quarto.yml 의 title 에서 마지막 낱말만 둘째 줄로 내립니다.
// 직접 나누려면 줄마다 글자를 적습니다. 예: ("첫째 줄 제목", "둘째 줄")   한 줄로: ("짧은 제목",)
#let title-lines = auto

// 제목 아래 작은 영문 제목. 줄을 나누려면 \n 을 넣습니다. 비우면 찍지 않습니다.
#let english-title = "The Economics of Household:\nInterest Rates, Exchange Rates, and Cycles\nfor Your First Ten Years Together"

// 지은이 줄: [지은이][뒤에 붙일 말] [역할]  예: "홍길동 with Claude.ai 지음"
#let author-name = auto          // auto 면 _quarto.yml 의 author
#let author-suffix = " with Claude.ai"          // 예: " with Claude.ai"
#let author-role = "지음"        // 예: "지음", "엮음", "옮김"

// 표제지 맨 아래 출판사 이름(로고 대신 글자). 비우면 찍지 않습니다.
#let publisher-mark = ""        // 출판사가 정해지면 적습니다


// ----- 판권면 -----

// 판권면 맨 위에 넣는 안내 문장. 비우면 찍지 않습니다.
#let colophon-notice = "이 책의 인물과 살림 숫자는 모두 가상입니다. 공개 통계와 역사 사건은 출처를 밝혀 실었습니다.\n이 책은 특정 금융상품을 권하거나 사고팔 때를 말하지 않습니다."

// 판권면 항목 (항목 이름, 값). 값이 "" 이면 그 줄을 생략합니다. auto 는 _quarto.yml 의 author.
// 줄을 더하거나 빼거나 순서를 바꿔도 됩니다. 두 묶음 사이에는 빈 줄이 하나 들어갑니다.
#let colophon-items = (
  ("발행일", "2026년 12월 4일"),
  ("지은이", "이준유 with Claude.ai"),
  ("디자인", "Claude.ai"),
  ("편집", "이준유"),
  ("발행처", "퍼플"),
  ("출판등록", "제300-2012-167호 (2012년 09월 07일)"),
  ("주소", "서울시 종로구 종로1"),  // 교보 판권페이지 견본 그대로(임의 수정 금지)
  ("대표전화", "1544-1900"),
  ("홈페이지", "www.kyobobook.co.kr"),
)
#let colophon-contact-items = (
  ("문의", "koinobia.admin@gmail.com"),
  ("저자 홈페이지", "koinobia.com"),
  ("글꼴", "IBM Plex Sans KR, 고운 바탕, IBM Plex Mono (SIL Open Font License 1.1)"),
)

// 저작권 표시: "ⓒ 저작권자 연도" 다음 줄에 저작권 문구. 저작권자를 비우면 ⓒ 줄을 찍지 않습니다.
#let copyright-holder = auto     // auto 면 _quarto.yml 의 author
#let copyright-year = "2026"
#let copyright-text = "본 책 내용의 전부 또는 일부를 재사용하려면\n반드시 저작권자의 동의를 받으셔야 합니다."


// ----- 제작 과정 쪽 (책 맨 끝 한 쪽) -----

// false 로 바꾸면 제작 과정 쪽을 찍지 않습니다.
#let making-enabled = true

#let making-kicker = "제작 과정"
#let making-title = "이 책은 이렇게 만들었습니다"
#let making-intro = "이 책은 생성형 인공지능 Claude(Anthropic)와 함께 만들었습니다. 누구나 따라 해 볼 수 있도록, 어떤 도구가 어느 단계에 어떻게 쓰였고 사람이 어느 부분에서 확인했는지 밝힙니다."

// 위쪽 세 칸의 원칙 (제목, 설명). 비우면 () 로 둡니다. 칸 수는 1~3개를 권합니다.
#let making-principles = (
  ("Orchestrator Agent", "지휘 역할의 AI가 일을 장 단위로 나누어 여러 AI에게 맡기고, 돌아온 결과를 모아 살핍니다."),
  ("Loop Engineering", "쓰고, 그래프를 그리고, 검사하고, 고치는 일을 기준에 이를 때까지 되풀이합니다."),
  ("Human-in-the-Loop", "처음 기획과 마지막 확인은 반드시 사람이 맡습니다."),
)

// 단계 목록. 번호는 순서대로 자동으로 붙습니다.
//   name: 단계 이름, who: 맡은 사람이나 도구, what: 하는 일
//   tag: 오른쪽 끝 꼬리표(없으면 생략)
//   kind: "human"(검정 바탕, 사람이 맡은 단계) / "gray"(회색 바탕) / "light"(옅은 테두리) / "plain"(기본)
//   loop: true 인 단계가 이어지면 점선 상자("되풀이 단계") 안에 묶입니다.
#let making-loop-title = "Loop Engineering"
#let making-loop-note = "기준에 이를 때까지 되풀이"
#let making-steps = (
  (name: "기획", who: "이준유", what: "주제, 장 구성, 집필 규칙, 점검표", tag: "사람", kind: "human"),
  (name: "계획과 분배", who: "Claude Code (Claude Opus)", what: "장을 나누어 각 AI에게 맡김", tag: "Orchestrator", kind: "gray"),
  (name: "원고 작성", who: "Claude Opus", what: "장 원고, 가상의 살림 숫자", loop: true),
  (name: "그래프", who: "Python, matplotlib", what: "공개 통계로 그래프를 그리고 본문 숫자를 맞춤", loop: true),
  (name: "자동 검사", who: "check_chapter.py", what: "금지 표현, 문체, 캡션, 표 형식", loop: true),
  (name: "원고 검토", who: "Claude Opus", what: "사실 관계, 출처, 설명의 빈틈, 장 사이 일관성", loop: true),
  (name: "검토", who: "Claude Code", what: "계획과 점검표에 비춰 보고 미흡하면 되돌림", loop: true),
  (name: "개념도와 디자인", who: "Claude", what: "개념도(SVG)와 판형, 글꼴, 쪽 디자인", kind: "gray"),
  (name: "저장소와 렌더", who: "GitHub", what: "모든 원고와 고친 기록 보관, PDF 자동 생성", kind: "light"),
  (name: "편집과 수정", who: "이준유", what: "전체 원고를 읽고 고쳐서 확정", tag: "사람", kind: "human"),
)

// 단계 목록 아래 작은 글씨 안내. 비우면 찍지 않습니다.
#let making-note = "AI는 틀릴 수 있습니다. 그래서 그림의 숫자는 공개 통계를 프로그램으로 직접 받아 그렸고, 사실 관계는 검토 단계에서 다시 확인했으며, 마지막에는 사람이 읽고 고쳤습니다. 사용한 모델은 2026년 12월을 기준으로 적었습니다.\n잘못된 부분이 보이면 koinobia.admin@gmail.com으로 알려 주세요."
// 쪽 맨 아래 가운데 한 줄. 비우면 찍지 않습니다.
#let making-closing = "인공지능의 도움으로, 건강한 가정 살림을 꾸리는 데 이 책이 쓰이기를 소망합니다."


// ----- 분책 (두 권으로 나누어 제본할 때만) -----

// true 로 바꾸면 CI가 전체 PDF를 두 권으로도 나눕니다(book/tools/split_volumes.py).
// false 면 한 권짜리 책으로 만들고, 아래 volumes 는 쓰지 않습니다.
#let split-volumes = false

// 각 권의 이름(label)과 표제지에 함께 찍을 설명(desc).
// 2권의 first-part 는 2권이 시작하는 부의 제목입니다. _quarto.yml 의 part 이름과 똑같이 적습니다.
// (split_volumes.py 가 이 파일에서 label 과 first-part 를 읽습니다. 한 줄에 한 권씩 이 모양 그대로 적습니다.)
#let volumes = (
  (label: "1권", desc: "1~3부와 부록 A"),
  (label: "2권", desc: "4~6부와 부록 B", first-part: "4부. 부 제목"),
)
