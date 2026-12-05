# 책에 쓰는 글꼴

모두 SIL Open Font License(OFL 1.1) 글꼴이라 저장소에 함께 둘 수 있다(라이선스 전문은 같은 폴더의 `OFL-*.txt`).
출처: Google Fonts (https://github.com/google/fonts 의 `ofl/` 폴더).

| 용도 | 글꼴 | 파일 |
|---|---|---|
| 강조(굵은 글씨, 기울임, 인용) | 고운 바탕 (Gowun Batang) | GowunBatang-Regular.otf, GowunBatang-Bold.otf (부분 글꼴), woff2 |
| 본문, 제목, 상자, 표, 그림 설명 | IBM Plex Sans KR | IBMPlexSansKR-Regular.ttf, IBMPlexSansKR-Bold.ttf |
| 코드 | IBM Plex Mono | IBMPlexMono-Regular.ttf, IBMPlexMono-Bold.ttf |

- HTML: `styles.css`의 `@font-face`가 이 폴더의 파일을 불러온다(렌더하면 `_book/fonts/`로 복사된다).
- PDF(Typst): `_quarto.yml`의 `font-paths`가 이 폴더를 가리킨다. 컴퓨터에 글꼴을 따로 설치하지 않아도 된다.
- 코드 상자의 한글은 IBM Plex Mono에 글자가 없어서 IBM Plex Sans KR로 대신 나온다.

- HTML용으로는 글자를 한글 2,350자(KS X 1001)와 책에 쓰인 글자로 줄인 `*.woff2` 파일을 먼저 불러온다(각 20~30만 바이트). 원본 TTF는 PDF(Typst)와 대체용이다. 책에 새 글자가 늘어 네모(□)로 보이면 `book/fonts/` 의 woff2를 다시 만든다.
- 고운 바탕은 용량과 호환성 때문에 부분 글꼴만 저장소에 둔다. PDF용 OTF(CFF)와 HTML용 woff2다. 원본 TTF를 PDF에 넣으면 macOS 미리보기에서 굵은 글자가 네모로 깨져서 OTF로 바꿨다. 다시 만들려면 `tools/make_gowun_otf.py` (원본 TTF를 `tools/src/`에 두고 실행).

## 새 책에서 확인할 것

- IBM Plex Sans KR(본문)은 한글 11,172자를 모두 담은 원본 TTF라 PDF에서 글자가 빠질 걱정이 없다.
- 고운 바탕 OTF(굵은 글씨와 강조)는 한글 2,350자(KS X 1001)와 기호만 담은 **부분 글꼴**이다. 새 책의 굵은 글씨에 드문 글자(예: 똠, 햏)가 나오면 PDF에서 네모(□)로 보일 수 있다. 그때는 Google Fonts에서 원본 TTF를 받아 `tools/src/`에 두고 `tools/make_gowun_otf.py`로 다시 만든다(새 책 원고의 글자를 자동으로 더한다).
- HTML용 `*.woff2`도 앞의 책 기준 부분 글꼴이다. HTML에서 어떤 글자만 다른 모양으로 보이면 woff2를 다시 만든다(`pyftsubset`, `--flavor=woff2`).
