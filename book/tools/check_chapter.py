#!/usr/bin/env python3
"""장 원고(.qmd)가 WRITING_GUIDE.md의 기계로 확인할 수 있는 규칙을 지키는지 검사한다.

실행(저장소 맨 위 폴더에서):
    python3 book/tools/check_chapter.py book/chapters/02_descriptive_inferential.qmd
    python3 book/tools/check_chapter.py book/chapters/*.qmd        # 여러 장을 한꺼번에
    python3 book/tools/check_chapter.py --summary book/chapters/*.qmd   # 항목별 개수만

결과는 "파일:줄 [항목] 내용" 형식이다. 아래 항목은 **의심 위치를 찾는 것**이라 오탐이 있을 수 있다.
고친 뒤 다시 실행해 줄어드는지 본다. 판단이 필요한 항목(개념도가 필요한 곳, 사족 등)은 사람이 읽고 정한다.

검사는 모든 장에 하는 것과, 실행할 코드 상자({r} 또는 {python})가 있는 장에만 하는 것으로 나뉜다.
  모든 장: 금지 표현, 다른 강의 용어, 해라체와 해요체, 지시문, 캡션 사족, 색 이름, 상자 제목 첫 낱말, 장면 소개, 장 제목 꼴,
          꾸밈 기호와 괄호 뒤 조사(은/는, 이/가 등)
  코드가 있는 장만: 코드 줄 너비, 직접 쓴 색, 그림 속 한글, 도우미 불러오기와 정답 모음(아래 R_REQUIRED, PY_REQUIRED)
부록처럼 번호 없는 장({.unnumbered})은 장 제목 꼴 검사를 하지 않는다.
"""
import re
import sys
import unicodedata
from collections import Counter

BANNED = ["갈린", "흐른", "걷는", "첫걸음", "여정", "핵심은", "가운데점", "·", "∙", "•", "길잡이", "뼈대", "토대", "발판", "징검다리", "밑거름",
          "녹아 있", "맞닿", "아우른", "되새긴", "스며든", "비로소", "탄탄", "차근차근", "한층", "살펴보자", "알아보자", "지은이 계산", "몇 년 간"]
SENTENCE_FILLER = ["(검은 점", "음영 친", "번호를 붙", "분석 단위입니다", "나타냈습니다", "보여 줍니다)"]
# 본문에 쓰면 안 되는 이름(실존 회사, 상품 등). 책에 맞게 채운다. 예: ["어느회사", "어느상품"]
FORBIDDEN_NAMES = ["시투", "시나리오 투자법"]
# 다른 강의의 고유한 틀과 용어(WRITING_GUIDE.md "쓰지 않을 것"). 일반 낱말("국면" 등)도 들어 있어 오탐이 있을 수 있다.
# 찾으면 "확장과 수축", "불황을 앞서 알려 온 신호"처럼 공개된 말로 바꿨는지 사람이 확인한다.
AVOID_TERMS = ["국면", "전조 현상", "전조현상", "3대 스프레드", "3대 금리 스프레드", "자산 주기율표", "위기 등급",
               "피라미딩", "3MC", "주도 업종", "주도업종", "체온계", "경기의 봄", "경기의 여름", "경기의 가을",
               "경기의 겨울", "경제의 봄", "경제의 여름", "경제의 가을", "경제의 겨울", "투자의 겨울", "한센 파동"]
# 코드를 실행하는 장에만 요구하는 요소 (찾을 글자, 설명). 도우미를 쓰지 않는 책이면 비워 둔다.
R_REQUIRED = [("../R/helpers.R", "helpers.R 불러오기"), ("print_answers()", "정답 모음(print_answers())")]
PY_REQUIRED = [("book_helpers", "book_helpers 불러오기"), ("print_answers()", "정답 모음(print_answers())")]
NAMED_COLORS = r"(red|blue|green|orange|purple|steelblue|skyblue|navy|darkblue|firebrick|tomato|gold|pink|brown|yellow)"
MAX_CODE_WIDTH = 63          # B5 코드 상자(본문 폭 118mm, 코드 8.4pt) 한 줄에 들어가는 너비(영문 1, 한글 2로 센다). 이보다 길면 인수 단위로 줄을 나눈다
MAX_CAPTION = 45             # 캡션 글자 수 상한(넘으면 사족 의심)
CAPTION_STYLE = re.compile(r"(입니다|습니다|합니다|됩니다|보입니다|나타냅니다|보여 줍니다)")
HAE_STYLE = re.compile(r"(?<![가-힣])[가-힣]*(해요|에요|예요|죠|네요)[.?!]")   # "~하세요"는 문제 지시문에서 허용
HASIO = re.compile(r"[가-힣](시오|십시오)[.?!]?")   # 문제 지시문은 "~하세요"로 통일(2026-12-03 사용자 결정)
QUIZ_Q = re.compile(r"^(\*\*\(?\d+\)?\.?\*\*|\d+\.)\s.*[가-힣]\?\s*$")   # 문항이 "~는가?", "~은?"처럼 물음으로 끝남
PLAIN_STYLE = re.compile(r"[가-힣](?<!니)(?<!시)다\.(?=\s|$)")   # "~이다." "~한다." 같은 해라체(입니다, 합시다는 제외)


# ---- 조사 검사: 굵은 글씨, 따옴표, 괄호, 그림 참조 뒤의 은/는, 이/가, 을/를, 과/와, 으로/로 ----
# 2026-12-05 「살림의 경제학」에서 "**2장 금리: 돈의 가격**는"처럼 꾸밈 기호 뒤 조사가 틀린 일이 있어 더했다.
# 괄호는 괄호 앞 낱말을 기준으로 본다("물가(월평균)가" → "물가"+가). 영문 약어(NBER, R-ONE)는 읽는 법에 따라
# 달라서 검사하지 않는다(사람이 확인).
JOSA_PAIR = {"은": 1, "는": 0, "이": 1, "가": 0, "을": 1, "를": 0, "과": 1, "와": 0}
JOSA_AFTER_MARK = re.compile(r'(\*\*|\*|"|”|’|」|』|\)|\]|`)(으로|은|는|이|가|을|를|과|와|로)(?=[\s,.!?)]|$)')
DIGIT_BATCHIM = {"0": 1, "1": 1, "2": 0, "3": 1, "4": 0, "5": 0, "6": 1, "7": 1, "8": 1, "9": 0}


def _batchim(ch):
    """한글 글자의 받침: None(한글 아님), 0(없음), 8(ㄹ), 그 밖의 숫자(있음)."""
    o = ord(ch) - 0xAC00
    return None if not 0 <= o < 11172 else o % 28


def _josa_wrong(josa, b):
    if josa in ("로", "으로"):
        return (josa == "로" and b not in (0, 8)) or (josa == "으로" and b in (0, 8))
    return (JOSA_PAIR[josa] == 1) != (b != 0)


def josa_problems(ln):
    """꾸밈 기호 뒤 조사가 앞 글자 받침과 안 맞는 곳. 괄호가 끼면 괄호 앞 낱말과 괄호 안 끝 글자
    가운데 어느 쪽으로 읽어도 틀릴 때만 알린다("물가(월평균)가", "국고채(3년)을" 둘 다 통과)."""
    out = []
    for m in JOSA_AFTER_MARK.finditer(ln):
        k = m.start(1)
        cands = []                        # 조사가 붙을 수 있는 글자 후보
        while k >= 0:
            ch = ln[k]
            if ch == ")":
                if k > 0:
                    cands.append(ln[k - 1])   # 괄호 안 끝 글자
                depth = 0
                while k >= 0:
                    if ln[k] == ")":
                        depth += 1
                    elif ln[k] == "(":
                        depth -= 1
                        if depth == 0:
                            break
                    k -= 1
                k -= 1
                continue
            if ch in '*"”’」』]`[':
                k -= 1
                continue
            break
        if k >= 0:
            cands.append(ln[k])
        verdicts = []
        if not cands or (_batchim(cands[-1]) is None and cands[-1] not in DIGIT_BATCHIM):
            continue                      # 앞 낱말이 영문이나 기호(ETF, 15.4%)면 읽는 법을 알 수 없어 건너뛴다
        for c in cands:
            bt = _batchim(c)
            if bt is None and c in DIGIT_BATCHIM:
                bt = DIGIT_BATCHIM[c]
                bt = 0 if bt == 0 else (8 if c in "178" else 1)   # 일, 칠, 팔은 ㄹ 받침
            if bt is not None:
                verdicts.append(_josa_wrong(m.group(2), bt))
        if verdicts and all(verdicts):
            out.append(ln[max(0, k - 15):m.end() + 2].strip())
    return out

def width(s):
    return sum(2 if unicodedata.east_asian_width(ch) in "WF" else 1 for ch in s)


def check(path):
    found = []  # (줄, 항목, 내용)
    with open(path, encoding="utf-8") as f:
        lines = f.read().split("\n")
    in_code = False
    is_r = False     # 실행하는 코드 상자({r} 또는 {python}) 안인지
    hidden = False   # #| echo: false 청크(정답 등)는 독자에게 코드로 보이지 않으므로 줄 너비를 보지 않는다
    in_front = False
    callouts = {".callout-important": "정의", ".callout-warning": "주의", ".callout-tip": "팁",
                ".callout-caution": ("퀴즈", "정답")}
    text_all = "\n".join(lines)
    for no, ln in enumerate(lines, 1):
        if no == 1 and ln.strip() == "---":
            in_front = True
            continue
        if in_front:
            if ln.strip() == "---":
                in_front = False
            continue
        if ln.startswith("```"):
            if not in_code:
                in_code, is_r, hidden = True, bool(re.match(r"```\{(r|python)\b", ln)), False
            else:
                in_code, is_r = False, False
            continue
        if in_code and not is_r:
            continue
        if in_code:
            if ln.startswith("#| fig-cap:") or ln.startswith("#| tbl-cap:"):
                cap = ln.split(":", 1)[1].strip().strip('"')
                if len(cap) > MAX_CAPTION or CAPTION_STYLE.search(cap) or any(w in cap for w in SENTENCE_FILLER):
                    found.append((no, "캡션 사족", cap[:70]))
            elif ln.startswith("#| echo: false") or ln.startswith("#| include: false"):
                hidden = True
            elif ln and not ln.startswith("#|"):
                if width(ln) > MAX_CODE_WIDTH and not hidden:
                    found.append((no, "코드 줄 너비", f"{width(ln)}칸: {ln.strip()[:60]}"))
                if re.search(r'(color|colour|fill|col)\s*=\s*"' + NAMED_COLORS + '"', ln) or re.search(r'"#[0-9a-fA-F]{6}"', ln):
                    found.append((no, "직접 쓴 색", ln.strip()[:70]))
                if re.search(r"scale_(color|fill)_(brewer|viridis_[a-z]|gradient|distiller)", ln):
                    found.append((no, "색 척도 함수", ln.strip()[:70]))
                if re.match(r"\s*(labs\(|(x|y|title|subtitle|caption)\s*=)", ln) and re.search(r"[가-힣]", ln):
                    found.append((no, "그림 속 한글(영어로)", ln.strip()[:70]))
            continue
        # ---- 코드 밖(본문, 표, 상자) ----
        if re.search(r"(?<!헷)갈리", ln):
            found.append((no, "금지 표현", f"'갈리': {ln.strip()[:60]}"))
        for w in BANNED:
            if w in ln:
                found.append((no, "금지 표현", f"'{w}': {ln.strip()[:60]}"))
        if re.search(r"[가-힣]", ln) and not ln.lstrip().startswith(("|", "#", ">")):
            if PLAIN_STYLE.search(ln):
                found.append((no, "해라체 의심", ln.strip()[:70]))
            if HAE_STYLE.search(ln):
                found.append((no, "해요체 의심", ln.strip()[:70]))
            if HASIO.search(ln):
                found.append((no, "지시문 '하시오'(하세요로)", ln.strip()[:70]))
        if QUIZ_Q.match(ln.strip()):
            found.append((no, "문항 물음형(하세요로)", ln.strip()[:70]))
        if re.search(r"(?<!\[)@(fig|tbl)-[\w-]+\s+[가-힣]", ln):
            found.append((no, "그림 참조 꼴([@fig-…]조사)", ln.strip()[:60]))
        if ln.lstrip().startswith("|") and re.search(r"\([^()\s|,]{1,6} [^()\s|,]{1,6}\)", ln):
            found.append((no, "표 괄호 안 띄어쓰기(&nbsp;로)", ln.strip()[:60]))
        for frag in josa_problems(ln):
            found.append((no, "조사 의심(받침과 안 맞음)", frag[:60]))
        if re.search(r"\\@", ln):
            found.append((no, "메일 주소 \\@(그대로 찍힘)", ln.strip()[:60]))
        if re.search(r"맞으면\s*O.*틀리면\s*X", ln):
            found.append((no, "퀴즈 풀이 안내 문구(지움)", ln.strip()[:60]))
        for w in AVOID_TERMS:
            if w in ln:
                found.append((no, "다른 강의 용어", f"'{w}': {ln.strip()[:60]}"))
        for name in FORBIDDEN_NAMES:
            if name in ln:
                found.append((no, "쓰면 안 되는 이름", f"'{name}': {ln.strip()[:60]}"))
        if re.search(r"청록|주황|남청|빨간|파란|초록|붉은|노란", ln):
            found.append((no, "색 이름(흑백 책)", ln.strip()[:70]))
        m = re.match(r"!\[(.*?)\]\(", ln)
        if m:
            cap = m.group(1)
            if len(cap) > MAX_CAPTION or CAPTION_STYLE.search(cap) or any(w in cap for w in SENTENCE_FILLER):
                found.append((no, "캡션 사족", cap[:70]))
        m = re.match(r":{3,}\s*\{(\.callout-[a-z]+)[^}]*title=\"([^\"]*)\"", ln)
        if m and m.group(1) in callouts:
            want, title = callouts[m.group(1)], m.group(2)
            if not title.startswith(want):
                found.append((no, "상자 제목 첫 낱말", f"{m.group(1)} 는 '{want}'로 시작해야 함: {title[:30]}"))
    # ---- 장 전체 ----
    unnumbered = re.search(r"^#\s+.+\{[^}]*\.unnumbered[^}]*\}", text_all, re.M)
    if "chapter-scene" not in text_all:
        found.append((0, "필수 요소 없음", "장면 소개 블록(chapter-scene)"))
    if not unnumbered and not re.search(r"^#\s+.+\{#sec-ch\d+\}", text_all, re.M):
        found.append((0, "필수 요소 없음", "장 제목 '# 제목 {#sec-chN}'"))
    # 코드를 실행하는 장에만: 도우미와 정답 모음
    has_r = re.search(r"^```\{r\b", text_all, re.M)
    has_py = re.search(r"^```\{python\b", text_all, re.M)
    for flag, required in ((has_r, R_REQUIRED), (has_py, PY_REQUIRED)):
        if flag:
            for need, label in required:
                if need not in text_all:
                    found.append((0, "필수 요소 없음(코드 장)", label))
    return found


def main(argv):
    summary = "--summary" in argv
    paths = [a for a in argv if not a.startswith("--")]
    if not paths:
        print(__doc__)
        return 2
    total = 0
    for p in paths:
        found = check(p)
        total += len(found)
        if summary:
            c = Counter(k for _, k, _ in found)
            print(f"== {p}: {len(found)}건")
            for k, n in c.most_common():
                print(f"   {n:4d}  {k}")
        else:
            print(f"== {p}: {len(found)}건")
            for no, k, t in found:
                print(f"{p}:{no} [{k}] {t}")
    return 1 if total else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
