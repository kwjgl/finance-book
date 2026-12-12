# 살림의 경제학

**「살림의 경제학: 금리와 환율, 경기로 읽는 두 사람의 첫 10년」** 원고 저장소입니다. 청년과 신혼부부를 위한 경제 교양서(크라운판 176×248mm, 흑백)이고, 이준유 with Claude.ai 지음입니다.

- 구성: 3부 11장과 부록 3개. 장 목록은 `book/_quarto.yml`에 있습니다.
- 코드를 실행하지 않는 책입니다. 통계 그래프와 개념도는 미리 SVG로 만들어 넣습니다.
- 문체, 자료, 쓰지 않을 말의 규칙은 `book/WRITING_GUIDE.md`에 있습니다.
- 작업 순서: 브랜치를 만들어 고치고 → 풀 리퀘스트(PR)를 엽니다 → PR에서 렌더 검사가 성공하면 → main에 병합합니다. 병합하면 PDF가 `book-rendered` 브랜치에 올라갑니다.

아래는 이 저장소를 만든 템플릿(book-template)의 설명입니다.

---

## 책 틀 (Quarto 교재 템플릿)

한국어 교재를 **HTML과 인쇄용 PDF(크라운판 176×248mm, 흑백)** 로 만드는 빈 틀입니다. 원고는 마크다운(`.qmd`)으로 쓰고, GitHub에 올리면 자동으로 PDF가 만들어집니다.

- 기본은 **코드 없는 책**입니다. R이나 Python을 설치하지 않아도 됩니다.
- 필요하면 **코드를 실행하는 책**(R 또는 Python)으로 바꿀 수 있습니다(아래 "코드를 쓰는 책으로 바꾸기").
- 디자인: 크라운판(176×248mm) 판형, 흑백 4단계(검정 100/70/40/15 %), 장 시작 쪽, 부 표지, 표제지, 판권면, 정의/주의/팁/노트/퀴즈 상자, 개념도(SVG) 도구.
- 글꼴은 저장소에 들어 있습니다(`book/fonts/`, 모두 무료 OFL 글꼴).

## 새 책을 시작하는 순서

1. **저장소 만들기**: GitHub에서 이 저장소 화면의 초록색 **Use this template** 버튼 → **Create a new repository**. 새 저장소 이름을 정합니다.
2. **책 정보 고치기**: `book/_quarto.yml` 맨 위의 `title`(제목), `subtitle`(부제), `author`(지은이)를 고칩니다. 그다음 `book/typst/book-info.typ`에서 표제지, 판권면(발행일, 출판사 등), 제작 과정 쪽을 고칩니다. 값을 `""`로 비우면 그 줄은 PDF에 찍히지 않습니다.
3. **장 목록 고치기**: `book/_quarto.yml`의 `chapters:` 목록에 부와 장 파일을 적습니다. 견본 장과 견본 부록은 `book/_samples/`에 참고용으로 옮겨 두었습니다(렌더되지 않습니다).
4. **원고 쓰기**: `book/WRITING_GUIDE.md`(문체와 디자인 규칙)를 먼저 읽고, 견본 장을 복사해서 씁니다. 다 쓴 장은 검사합니다.
   ```
   python3 book/tools/check_chapter.py book/chapters/*.qmd
   ```
   "0건"이 나오면 통과입니다.
5. **올리기**: 풀 리퀘스트를 열면 GitHub Actions가 렌더가 되는지 검사합니다. main에 병합하면 HTML과 PDF를 만들어 `book-rendered` 브랜치에 올립니다(몇 분 걸립니다).

## 결과 PDF 받는 곳

- **book-rendered 브랜치**: 저장소 화면 왼쪽 위 브랜치 목록에서 `book-rendered`를 고르면 `책-제목.pdf`와 HTML 파일이 있습니다. PDF를 누르고 내려받기 버튼을 누릅니다.
- **Actions 탭**: 맨 위 실행 기록 → 아래쪽 **Artifacts**의 `book-rendered`를 누르면 zip으로 받습니다.
- PDF 파일 이름은 `_quarto.yml`의 제목에서 띄어쓰기를 `-`로 바꾼 이름입니다(예: `책-제목.pdf`). 분책을 켜면 `책-제목-1권.pdf`, `책-제목-2권.pdf`도 생깁니다.

## 자주 바꾸는 곳

| 바꾸고 싶은 것 | 파일 | 무엇을 고치나 |
|---|---|---|
| 제목, 부제, 지은이 | `book/_quarto.yml` | `book:` 아래 `title`, `subtitle`, `author` |
| 장과 부 목록, 순서 | `book/_quarto.yml` | `chapters:` 목록 |
| 표제지(제목 줄 나눔, 영문 제목, 출판사) | `book/typst/book-info.typ` | `title-lines`, `english-title`, `publisher-mark` |
| 판권면(발행일, 발행처, 주소, 문의 등) | `book/typst/book-info.typ` | `colophon-items`, `colophon-contact-items`, `copyright-*` |
| 제작 과정 쪽(끄기, 단계 목록) | `book/typst/book-info.typ` | `making-enabled`, `making-steps` |
| 두 권으로 나누기 | `book/typst/book-info.typ` | `split-volumes`, `volumes` |
| 문체 규칙, 예제 원칙 | `book/WRITING_GUIDE.md` | "분야별 예제 원칙" 절 |
| 금지 낱말, 쓰면 안 되는 이름 | `book/tools/check_chapter.py` | 맨 위 `BANNED`, `FORBIDDEN_NAMES` |
| 개념도(SVG) | `book/tools/make_figures.py` | 함수 추가 후 `python3 book/tools/make_figures.py` |
| PDF 판형, 여백, 쪽 디자인 | `book/typst/book-design.typ` | (디자인을 바꿀 때만) |
| PDF 상자 모양 | `book/typst-style.typ` | (디자인을 바꿀 때만) |
| HTML 모양 | `book/styles.css` | (디자인을 바꿀 때만) |

## 두 권으로 나누기 (선택)

무선 제본 때문에 책을 두 권으로 나눌 때만 씁니다. 한 권짜리 책이면 건드리지 않습니다.

1. `book/typst/book-info.typ`에서 `#let split-volumes = false`를 `true`로 바꿉니다.
2. 같은 파일의 `volumes`에 권 이름과 설명을 적고, 2권의 `first-part`에 2권이 시작하는 부 제목을 `_quarto.yml`의 part 이름과 똑같이 적습니다.
3. 올리면 CI가 전체 PDF와 함께 1권, 2권 PDF를 만듭니다. 2권 표제지와 판권면은 2권 맨 앞에, 제작 과정 쪽은 두 권 맨 끝에 붙습니다.

## 코드를 쓰는 책으로 바꾸기

기본 상태에서는 코드를 실행하지 않습니다. 실행할 코드 상자(` ```{r} `나 ` ```{python} `)가 없으면 Quarto는 R이나 Python 없이 렌더합니다. 중괄호 없는 코드 상자(` ```r `)는 모양만 보여 주므로 코드 없는 책에서도 예시 표기에 쓸 수 있습니다.

### R 책

1. `book/requirements-r.txt` 파일을 만들고 쓸 R 패키지 이름을 한 줄에 하나씩 적습니다. 이 파일이 있으면 CI가 R과 패키지를 설치합니다(`rmarkdown`, `knitr`는 자동으로 더합니다).
   ```
   ggplot2
   ```
2. 코드 견본 장(`99_code_sample.qmd`)은 이 저장소에서 지웠습니다. 필요하면 book-template 저장소에서 가져와 `chapters` 목록에 넣고 렌더 결과를 확인합니다.
3. 장 맨 앞 setup 코드 상자에서 `source("../R/helpers.R")`로 도우미를 불러옵니다. 그림의 흑백 모양(`theme_book()`, `book_colors`)과 퀴즈 정답 도우미(`ans()`, `print_answers()`)가 들어 있습니다.
4. (선택) `_quarto.yml` 맨 아래 `execute:` 블록의 `#`를 지워 경고 문구를 숨깁니다.
5. 내 컴퓨터에서 렌더하려면 R과 RStudio, 그리고 같은 패키지를 설치합니다.

### Python 책

1. `book/requirements.txt` 파일을 만들고 pip 형식으로 패키지를 적습니다. 이 파일이 있으면 CI가 Python, jupyter, 패키지를 설치합니다.
   ```
   matplotlib
   ```
2. 코드 견본 장(`99_code_sample_python.qmd`)은 이 저장소에서 지웠습니다. 필요하면 book-template 저장소에서 가져옵니다.
3. 장 맨 앞 setup 코드 상자에서 `python/book_helpers.py`를 불러옵니다(견본 장 참고). 흑백 그림 모양(`use_book_style()`)과 정답 도우미(`ans()`, `print_answers()`)가 들어 있습니다.
4. 한 장에는 한 언어만 씁니다(R 장과 Python 장을 섞는 것은 됩니다).

코드가 있는 장에서는 `check_chapter.py`가 코드 줄 너비(70칸), 직접 쓴 색, 도우미 불러오기와 정답 모음도 검사합니다.

## 내 컴퓨터에서 렌더하기 (선택)

1. Quarto 1.9 이상을 설치합니다(<https://quarto.org/docs/get-started/>). 부 표지와 부록이 있는 Typst 책은 1.9 이상이 필요합니다.
2. 저장소 맨 위 폴더에서:
   ```
   quarto render book            # HTML + PDF
   quarto render book --to typst # PDF만
   ```
3. 결과는 `book/_book/`에 생깁니다(저장소에는 올라가지 않습니다).

## 폴더 구조

```
README.md                    이 문서
.github/workflows/render-book.yml   자동 렌더(CI)
book/
  _quarto.yml                책 설정(제목, 장 목록, 출력 형식)
  index.qmd                  머리말
  chapters/                  장 원고 (01_news.qmd ~ 11_weekly_report.qmd)
  _samples/                  템플릿 견본 장과 견본 부록(참고용, 렌더되지 않음)
  appendices/                부록 원고
  figures/                   개념도 SVG (make_figures.py가 만든다)
  typst/book-info.typ        책 정보(표제지, 판권면, 제작 과정, 분책)
  typst/book-design.typ      PDF 디자인(판형, 장 시작, 부 표지, 표제지 틀)
  typst-show.typ             Quarto와 PDF 디자인을 잇는 파일
  typst-style.typ            PDF 상자 모양
  styles.css, caption-fix.html  HTML 모양
  code.theme                 코드 구문 강조(흑백)
  fonts/                     글꼴(OFL)과 라이선스
  tools/check_chapter.py     원고 검사
  tools/make_figures.py      개념도(SVG) 만들기
  tools/split_volumes.py     두 권 나누기(선택)
  tools/make_gowun_otf.py    고운 바탕 부분 글꼴 다시 만들기(필요할 때만)
  R/helpers.R                R 책 도우미(코드 책에서만)
  python/book_helpers.py     Python 책 도우미(코드 책에서만)
  WRITING_GUIDE.md           문체, 디자인, 기술 규칙
```
