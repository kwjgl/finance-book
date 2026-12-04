#!/usr/bin/env python3
"""11장 "AI와 함께 쓰는 우리 집 경제 주간 보고서" 개념도. 실행: python3 book/tools/make_charts.py 11
make_figures.py 의 Svg 클래스를 쓴다(make_figures.py 는 고치지 않는다). 결과는 book/figures/ch11-*.svg.
보고서 첫 장(front_page)과 판정표 4주(verdict_weeks)의 숫자와 화살표는 가상의 예이다.
흐름 읽기 칸(flow_lines)과 속도 고르기 표(pace_table)의 내용은 현우와 수아의 가상의 예이며, 이 책의 정답 기준이 아니다.
경기순환시계의 네 칸 이름(상승, 둔화, 하강, 회복)은 국가데이터처(옛 통계청)가 붙인 공식 이름이다.
검증 예시(fact_check)의 원자료 숫자는 book/data/ 의 ECOS 일별 자료(환율, 국고채 3년)에서 확인한 실제 값이다.
"""
import math

import make_figures as mf
from make_figures import K100, K70, K40, K15, K5, WHITE

W = 640


def arrow_to(s, x1, y1, x2, y2, sw=1.4, stroke=K100, dash=None):
    """임의 방향 화살표(x2, y2가 끝)."""
    ang = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - 8 * math.cos(ang), y2 - 8 * math.sin(ang)
    s.line(x1, y1, bx, by, stroke=stroke, sw=sw, dash=dash)
    p1 = (x2 - 10 * math.cos(ang) + 5 * math.sin(ang), y2 - 10 * math.sin(ang) - 5 * math.cos(ang))
    p2 = (x2 - 10 * math.cos(ang) - 5 * math.sin(ang), y2 - 10 * math.sin(ang) + 5 * math.cos(ang))
    s.add(f'<polygon points="{x2:.1f},{y2:.1f} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}" fill="{stroke}"/>')


def box(s, x, y, w, h, title, sub=None, fill=WHITE, dash=None, sw=1.4, size=13.5, sub_size=11.5):
    s.rect(x, y, w, h, fill=fill, stroke=K100, sw=sw, rx=8, dash=dash)
    if sub:
        lines = sub.split("\n")
        top = y + h / 2 - 7.5 * len(lines)
        s.text(x + w / 2, top + 3, title, size, "bold", "middle")
        for i, line in enumerate(lines):
            s.text(x + w / 2, top + 21 + i * 15, line, sub_size, "normal", "middle", K70)
    else:
        s.text(x + w / 2, y + h / 2 + 5, title, size, "bold", "middle")


def sign(s, x, y, kind, size=7):
    """방향 기호: up(검은 위 삼각형), down(흰 아래 삼각형), flat(가로 막대)."""
    if kind == "up":
        s.add(f'<polygon points="{x},{y - size} {x - size},{y + size * 0.7} {x + size},{y + size * 0.7}" fill="{K100}"/>')
    elif kind == "down":
        s.add(f'<polygon points="{x},{y + size} {x - size},{y - size * 0.7} {x + size},{y - size * 0.7}" '
              f'fill="{WHITE}" stroke="{K100}" stroke-width="1.4"/>')
    else:
        s.rect(x - size, y - 2, 2 * size, 4, fill=K70, stroke=None)


def dial(s, cx, cy, r, pos, labels, title):
    """반원 계기판. labels는 왼쪽부터 칸 이름, pos는 바늘이 가리키는 칸 번호."""
    n = len(labels)
    for i in range(n):
        a0 = math.pi - i * math.pi / n
        a1 = math.pi - (i + 1) * math.pi / n
        x0, y0 = cx + r * math.cos(a0), cy - r * math.sin(a0)
        x1, y1 = cx + r * math.cos(a1), cy - r * math.sin(a1)
        fill = K15 if i == pos else WHITE
        s.path(f"M {cx} {cy} L {x0:.1f} {y0:.1f} A {r} {r} 0 0 1 {x1:.1f} {y1:.1f} Z", stroke=K100, sw=1.0, fill=fill)
        am = (a0 + a1) / 2
        lx, ly = cx + (r + 12) * math.cos(am), cy - (r + 12) * math.sin(am)
        anchor = "end" if math.cos(am) < -0.3 else ("start" if math.cos(am) > 0.3 else "middle")
        s.text(lx, ly + 4, labels[i], 11, "normal", anchor, K70)
    am = math.pi - (pos + 0.5) * math.pi / n
    s.line(cx, cy, cx + (r - 6) * math.cos(am), cy - (r - 6) * math.sin(am), stroke=K100, sw=2.4)
    s.circle(cx, cy, 3.5, fill=K100)
    s.text(cx, cy + 20, title, 12, "bold", "middle")


# 1. 보고서 첫 장 예시(가상): 이번 주 경제 날씨 다섯 줄과 원형 계기판
def front_page():
    s = mf.Svg(W, 560, "보고서 첫 장 예시",
               "가상의 한 주를 정리한 보고서 첫 장. 위에는 금리, 물가, 환율, 경기와 일자리, 집의 다섯 줄 요약이 방향 기호와 함께 있고, "
               "아래에는 공개 지표로 만든 계기판 여섯 개(금리 방향, 물가와 목표, 환율 방향, 경기순환시계 칸, 실업률 방향, 대출 금리 방향)가 있습니다.")
    s.rect(20, 10, 600, 540, fill=WHITE, stroke=K100, sw=1.6, rx=4)
    s.text(40, 44, "우리 집 경제 주간 보고서", 17, "bold")
    s.text(600, 44, "12월 첫째 주(가상의 예)", 12, "normal", "end", K70)
    s.line(40, 56, 600, 56, stroke=K100, sw=1.2)
    s.text(40, 82, "이번 주 경제 날씨", 13.5, "bold")
    rows = [("금리", "up", "기준금리 0.25%p 인상, 국고채 3년 금리도 한 주 사이 올랐습니다"),
            ("물가", "flat", "소비자물가 상승률 2%대 후반, 지난달과 비슷합니다"),
            ("환율", "down", "원/달러 환율이 한 주 사이 1%대 내렸습니다"),
            ("경기와 일자리", "flat", "동행지수 순환변동치와 실업률 모두 큰 변화가 없습니다"),
            ("집", "up", "전세대출 금리와 전셋값이 함께 올랐습니다")]
    y = 108
    for name, kind, txt in rows:
        s.rect(40, y - 16, 560, 30, fill=K5 if kind != "flat" else WHITE, stroke=K40, sw=0.8, rx=4)
        s.text(56, y + 4, name, 12.5, "bold")
        sign(s, 170, y - 1, kind)
        s.text(190, y + 4, txt, 12, "normal", "start")
        y += 36
    s.text(40, 302, "계기판", 13.5, "bold")
    s.text(600, 302, "칸은 공개 지표를 미리 정한 규칙으로 읽은 결과", 11, "normal", "end", K70)
    r = 44
    xs = [130, 320, 510]
    dial(s, xs[0], 370, r, 2, ["내림", "그대로", "오름"], "금리 방향(4주)")
    dial(s, xs[1], 370, r, 2, ["2% 아래", "근처", "2% 위"], "물가와 목표")
    dial(s, xs[2], 370, r, 0, ["내림", "그대로", "오름"], "환율 방향(4주)")
    # 경기순환시계 칸: 작은 네 칸
    cx, cy, q = xs[0], 470, 30
    for i, (dx, dy, lab) in enumerate(((0, -1, "상승"), (-1, -1, "둔화"), (-1, 0, "하강"), (0, 0, "회복"))):
        x, yy = cx + dx * q * 1.6, cy + dy * q
        s.rect(x, yy, q * 1.6, q, fill=WHITE, stroke=K100, sw=1.0)
        s.text(x + q * 0.8, yy + q / 2 + 4, lab, 11, "normal", "middle", K70)
    s.circle(cx + q * 1.4, cy - q * 0.78, 4.5, fill=K100)
    s.text(cx, cy + q + 20, "경기순환시계 칸", 12, "bold", "middle")
    dial(s, xs[1], 490, r, 1, ["내림", "그대로", "오름"], "실업률 방향")
    dial(s, xs[2], 490, r, 2, ["내림", "그대로", "오름"], "대출 금리 방향")
    s.text(320, 540, "자료: 한국은행 ECOS, 국가데이터처   |   이 보고서는 예측이나 매매 신호가 아닙니다", 10.5,
           "normal", "middle", K70)
    s.save("ch11-front-page.svg")


# 2. 꼭지 구조도: 첫 장, 여섯 꼭지, 판정표
def sections():
    s = mf.Svg(W, 470, "보고서의 꼭지 구성",
               "맨 위 첫 장(경제 날씨 다섯 줄과 계기판) 아래에 여섯 꼭지가 두 줄로 있습니다. 금리, 물가, 환율, 경기와 일자리, 집, 우리 집 점검이고, "
               "꼭지마다 질문형 제목과 보는 숫자가 적혀 있습니다. 맨 아래 판정표는 지난주와 비교해 바뀐 것을 모읍니다.")
    box(s, 170, 12, 300, 52, "첫 장", "경제 날씨 다섯 줄 + 계기판", fill=K15)
    items = [("금리", "이번 주 대출 금리는\n왜 올랐나", "기준금리, 국고채 3년"),
             ("물가", "장바구니는 지난달보다\n얼마나 비싸졌나", "소비자물가, 근원물가"),
             ("환율", "해외 결제 금액은\n왜 줄었나", "원/달러 환율"),
             ("경기와 일자리", "회사 분위기와 통계는\n같은 쪽을 가리키나", "순환변동치, 실업률"),
             ("집", "전세 만기 전에\n무엇이 바뀌었나", "전세대출 금리, 전셋값"),
             ("우리 집 점검", "이번 달 우리 집 숫자는\n계획대로인가", "이자, 저축, 비상금")]
    w, h, gx, gy = 188, 128, 18, 20
    x0, y0 = (W - (3 * w + 2 * gx)) / 2, 100
    for i, (name, q, nums) in enumerate(items):
        x, y = x0 + (i % 3) * (w + gx), y0 + (i // 3) * (h + gy)
        last = name == "우리 집 점검"
        s.rect(x, y, w, h, fill=WHITE, stroke=K100, sw=1.4 if not last else 1.6, rx=8, dash="6 4" if last else None)
        s.text(x + 14, y + 26, name, 14, "bold")
        for j, ln in enumerate(q.split("\n")):
            s.text(x + 14, y + 54 + j * 17, ln, 12, "normal")
        s.line(x + 14, y + 92, x + w - 14, y + 92, stroke=K40, sw=0.8)
        s.text(x + 14, y + 114, nums, 11, "normal", "start", K70)
    arrow_to(s, 320, 64, 320, 96)
    yb = y0 + 2 * h + gy + 30
    arrow_to(s, 320, yb - 26, 320, yb - 2)
    box(s, 170, yb, 300, 52, "판정표", "지난주와 비교해 바뀐 것", fill=WHITE)
    s.save("ch11-sections.svg")


# 3. 한 꼭지의 구성과 만드는 손
def section_anatomy():
    s = mf.Svg(W, 362, "한 꼭지의 구성",
               "한 꼭지는 위에서부터 질문형 제목, 숫자 세 개, 그래프, 해설 세 문장, 우리 집에 주는 뜻 한 줄, 용어 주석과 출처로 구성됩니다. "
               "오른쪽에는 각 칸을 만드는 손이 프로그램, AI 초안과 사람 확인, 사람으로 적혀 있습니다.")
    rows = [("질문형 제목", "이번 주 대출 금리는 왜 올랐나", "사람이 정함", 40, WHITE),
            ("숫자 세 개", "이번 주 | 지난주 | 4주 전", "프로그램", 40, WHITE),
            ("그래프 한 장", "매주 같은 양식, 같은 기간", "프로그램", 74, K5),
            ("해설 세 문장", "무엇이 바뀌었나, 왜, 얼마나", "AI 초안 → 사람 확인", 52, WHITE),
            ("우리 집에 주는 뜻", "우리 대출 이자는 한 달 얼마?", "사람", 40, K15),
            ("용어 주석과 출처", "가산금리: 은행이 더하는 금리 | 자료: ECOS", "프로그램", 40, WHITE)]
    x, w, y = 30, 420, 14
    for name, ex, who, h, fill in rows:
        s.rect(x, y, w, h, fill=fill, stroke=K100, sw=1.2, rx=6)
        s.text(x + 14, y + h / 2 + 5, name, 12.5, "bold")
        s.text(x + 160, y + h / 2 + 5, ex, 11.5, "normal", "start", K70)
        s.line(x + w + 8, y + h / 2, x + w + 28, y + h / 2, stroke=K40, sw=1.0, dash="3 3")
        tag_w = 132
        dash = None if who != "사람" and who != "사람이 정함" else None
        s.rect(x + w + 30, y + h / 2 - 13, tag_w, 26, fill=WHITE if "AI" not in who else K15,
               stroke=K100, sw=1.0 if "AI" not in who else 1.4, rx=13, dash=dash)
        s.text(x + w + 30 + tag_w / 2, y + h / 2 + 4.5, who, 11.5, "bold" if who.startswith("사람") else "normal",
               "middle")
        y += h + 10
    s.save("ch11-section-anatomy.svg")


# 4. 한 달 동안 숫자가 나오는 때
def calendar():
    s = mf.Svg(W, 284, "한 달 동안 숫자가 나오는 때",
               "한 달을 1일부터 말일까지 가로로 놓고, 매일 나오는 환율과 시장금리, 월초의 소비자물가, 중순의 고용동향과 COFIX, "
               "월말의 산업활동동향(경기종합지수)과 예금은행 대출금리를 표시했습니다. 금통위 기준금리 결정은 1년에 8번, 정해진 달에만 있습니다.")
    x0, x1, yl = 60, 600, 150
    s.line(x0, yl, x1, yl, stroke=K100, sw=1.6)
    for day in (1, 5, 10, 15, 20, 25, 30):
        x = x0 + (day - 1) / 30 * (x1 - x0)
        s.line(x, yl - 5, x, yl + 5, stroke=K100, sw=1.2)
        s.text(x, yl + 22, f"{day}일", 11, "normal", "middle", K70)
    # 매일
    s.rect(x0, yl - 34, x1 - x0, 18, fill=K15, stroke=None)
    s.text((x0 + x1) / 2, yl - 21, "매일(영업일): 원/달러 환율, 국고채 금리", 11.5, "normal", "middle")

    def mark(day0, day1, y, label, sub, up=True):
        xa = x0 + (day0 - 1) / 30 * (x1 - x0)
        xb = x0 + (day1 - 1) / 30 * (x1 - x0)
        s.rect(xa, yl - 4 if up else yl - 4, xb - xa, 8, fill=K100, stroke=None)
        xm = (xa + xb) / 2
        s.line(xm, yl - 36 if up else yl + 30, xm, y + (12 if up else -26), stroke=K40, sw=0.8, dash="2 2")
        s.text(xm, y, label, 12, "bold", "middle")
        s.text(xm, y + 16, sub, 10.5, "normal", "middle", K70)

    mark(1, 5, 64, "소비자물가동향", "지난달 물가")
    mark(10, 17, 64, "고용동향", "지난달 실업률")
    mark(14, 16, 210, "COFIX", "변동금리 대출의 지표", up=False)
    mark(27, 31, 64, "산업활동동향", "경기종합지수")
    mark(25, 31, 210, "예금은행 금리", "지난달 대출금리", up=False)
    s.text(x0, 270, "금통위 기준금리 결정: 1년에 8번, 회의가 있는 달에만(날짜는 한 해 전에 공개)", 11.5, "normal", "start")
    s.save("ch11-calendar.svg")


# 5. 자료에서 PDF까지
def pipeline():
    s = mf.Svg(W, 226, "자료에서 PDF까지",
               "자료 받기, 계산과 그래프, AI 해설 초안, 사람 검증, PDF로 묶기의 다섯 단계가 왼쪽에서 오른쪽으로 이어집니다. "
               "검증에서 틀린 곳이 나오면 해설 초안으로 돌아가 고칩니다. 칸 아래에는 맡는 손과 예약 시각의 예가 있습니다.")
    steps = [("자료 받기", "ECOS, FRED\n공개 통계", "프로그램", WHITE, None),
             ("계산과 그래프", "변화량, 판정\n같은 양식", "프로그램", WHITE, None),
             ("해설 초안", "지시문 +\n숫자 표", "대화형 AI", K15, None),
             ("검증", "숫자 대조\n출처 확인", "사람", WHITE, None),
             ("PDF로 묶기", "첫 장 +\n여섯 꼭지", "프로그램", WHITE, None)]
    w, h, gap, y = 104, 86, 20, 44
    x0 = (W - (5 * w + 4 * gap)) / 2
    for i, (name, sub, who, fill, dash) in enumerate(steps):
        x = x0 + i * (w + gap)
        sw = 2.2 if who == "사람" else 1.4
        box(s, x, y, w, h, name, sub, fill=fill, dash=dash, sw=sw, size=13, sub_size=11)
        s.text(x + w / 2, y + h + 22, who, 12, "bold" if who == "사람" else "normal", "middle")
        if i < 4:
            s.arrow(x + w + 3, y + h / 2, x + w + gap - 3)
    # 검증에서 해설 초안으로 돌아가는 화살표
    xa = x0 + 3 * (w + gap) + w / 2
    xb = x0 + 2 * (w + gap) + w / 2
    s.path(f"M {xa} {y} L {xa} {y - 22} L {xb} {y - 22} L {xb} {y - 9}", stroke=K70, sw=1.2, dash="4 3")
    arrow_to(s, xb, y - 14, xb, y - 1, sw=1.2, stroke=K70)
    s.text((xa + xb) / 2, y - 28, "틀린 곳이 있으면 고쳐 쓰기", 11, "normal", "middle", K70)
    s.line(30, 186, 610, 186, stroke=K15, sw=1.0)
    s.text(30, 210, "예약 실행의 예: 금요일 밤 자료 받기와 그래프 → 토요일 7시 해설 초안과 PDF → 토요일 9시 검증하며 읽기",
           11.5, "normal", "start", K70)
    s.save("ch11-pipeline.svg")


# 6. 프로그램, AI, 사람의 분업
def division():
    s = mf.Svg(W, 300, "프로그램, AI, 사람의 분업",
               "세 칸에 맡는 일을 나눴습니다. 프로그램은 자료 받기, 계산, 그래프, 판정 규칙 적용, 숫자 대조를 맡습니다. 대화형 AI는 해설 초안, "
               "질문형 제목 후보, 용어 풀이 초안을 맡습니다. 사람은 지시문과 규칙 정하기, 검증, 우리 집 한 줄, 결정을 맡습니다.")
    cols = [("프로그램", "숫자를 맡습니다", ["자료 받기", "변화량 계산", "그래프 그리기", "판정 규칙 적용", "숫자 대조"], WHITE, 1.4),
            ("대화형 AI", "문장 초안을 맡습니다", ["해설 세 문장 초안", "질문형 제목 후보", "용어 풀이 초안", "어려운 문장 쉽게"], K15, 1.4),
            ("사람", "판단을 맡습니다", ["지시문과 규칙 정하기", "검증(숫자, 출처)", "우리 집 한 줄", "계획을 바꿀지 결정"], WHITE, 2.4)]
    w, gap, y, h = 186, 18, 16, 268
    x0 = (W - (3 * w + 2 * gap)) / 2
    for i, (name, sub, items, fill, sw) in enumerate(cols):
        x = x0 + i * (w + gap)
        s.rect(x, y, w, h, fill=WHITE, stroke=K100, sw=sw, rx=8)
        s.rect(x, y, w, 58, fill=fill, stroke=K100, sw=sw, rx=8)
        s.text(x + w / 2, y + 27, name, 15, "bold", "middle")
        s.text(x + w / 2, y + 47, sub, 11.5, "normal", "middle", K70)
        for j, it in enumerate(items):
            yy = y + 92 + j * 36
            s.rect(x + 16, yy - 11, 10, 10, fill=K100 if i != 1 else K70, stroke=None)
            s.text(x + 34, yy - 1, it, 12.5, "normal")
    s.save("ch11-division.svg")


# 7. 판정표 4주 변화 예시(가상)
def verdict_weeks():
    s = mf.Svg(W, 350, "판정표 4주 변화",
               "가상의 4주 동안 여섯 꼭지의 판정을 칸에 적은 표입니다. 위 삼각형은 오름, 아래 삼각형은 내림, 가로 막대는 그대로이고, "
               "지난주와 판정이 바뀐 칸에는 음영을 넣었습니다. 맨 오른쪽에는 4주 동안 바뀐 횟수가 있습니다. 물가, 일자리, 우리 집 점검은 "
               "새 발표가 있는 주에만 판정이 바뀝니다.")
    names = ["금리", "물가", "환율", "경기와 일자리", "집(대출 금리)", "우리 집 점검"]
    weeks = ["첫째 주", "둘째 주", "셋째 주", "넷째 주"]
    grid = [["flat", "up", "up", "flat"],
            ["flat", "flat", "flat", "down"],
            ["up", "down", "flat", "down"],
            ["flat", "flat", "flat", "flat"],
            ["up", "up", "up", "up"],
            ["flat", "flat", "down", "down"]]
    note = ["", "월초 발표", "", "월말 발표", "월말 발표", "월말 정리"]
    x0, y0, cw, rh, nw = 30, 50, 92, 42, 150
    s.text(x0, 30, "판정 칸", 12, "bold")
    for j, wk in enumerate(weeks):
        s.text(x0 + nw + j * cw + cw / 2, y0 - 10, wk, 12, "bold", "middle")
    s.text(x0 + nw + 4 * cw + 46, y0 - 10, "바뀐 횟수", 12, "bold", "middle")
    for i, nm in enumerate(names):
        y = y0 + i * rh
        s.text(x0 + 4, y + (19 if note[i] else rh / 2 + 5), nm, 12.5, "bold" if i < 5 else "normal")
        changes = 0
        for j in range(4):
            x = x0 + nw + j * cw
            changed = j > 0 and grid[i][j] != grid[i][j - 1]
            changes += changed
            s.rect(x, y, cw, rh, fill=K15 if changed else WHITE, stroke=K40, sw=0.8)
            sign(s, x + cw / 2, y + rh / 2, grid[i][j])
        s.text(x0 + nw + 4 * cw + 46, y + rh / 2 + 5, f"{changes}번", 12.5, "normal", "middle")
        if note[i]:
            s.text(x0 + 4, y + 35, note[i], 10, "normal", "start", K70)
    s.line(x0, y0, x0 + nw + 4 * cw + 92, y0, stroke=K100, sw=1.2)
    s.line(x0, y0 + 6 * rh, x0 + nw + 4 * cw + 92, y0 + 6 * rh, stroke=K100, sw=1.2)
    yl = y0 + 6 * rh + 26
    sign(s, x0 + 8, yl - 4, "up", 6)
    s.text(x0 + 20, yl, "오름", 11, "normal", "start", K70)
    sign(s, x0 + 78, yl - 4, "down", 6)
    s.text(x0 + 90, yl, "내림", 11, "normal", "start", K70)
    sign(s, x0 + 148, yl - 4, "flat", 6)
    s.text(x0 + 160, yl, "그대로", 11, "normal", "start", K70)
    s.rect(x0 + 222, yl - 12, 18, 14, fill=K15, stroke=K40, sw=0.8)
    s.text(x0 + 246, yl, "지난주와 판정이 바뀐 칸", 11, "normal", "start", K70)
    s.text(W - 20, yl, "가상의 예", 11, "normal", "end", K70)
    s.save("ch11-verdict-weeks.svg")


# 8. AI 해설을 원자료와 대조하기(원자료는 실제 값)
def fact_check():
    s = mf.Svg(W, 356, "AI 해설과 원자료 대조",
               "왼쪽은 AI가 쓴 해설 네 문장, 가운데는 판정, 오른쪽은 원자료 표입니다. 첫 문장은 맞고, 둘째 문장은 환율 방향이 틀렸고, "
               "셋째 문장은 0.08%p를 0.8%p로 쓴 단위 실수이며, 넷째 문장은 자료에 없는 전망이라 지웁니다.")
    s.text(30, 28, "AI가 쓴 해설 초안", 13, "bold")
    s.text(610, 28, "원자료(ECOS 일별)", 13, "bold", "end")
    # 원자료 표
    tx, ty, tw = 420, 44, 190
    s.rect(tx, ty, tw, 150, fill=K5, stroke=K100, sw=1.0, rx=6)
    lines = [("원/달러 환율", True), ("11월 27일  1,342.7원", False), ("12월 4일   1,321.0원", False),
             ("국고채 3년", True), ("11월 27일  3.685%", False), ("12월 3일   3.766%", False)]
    for i, (t, b) in enumerate(lines):
        s.text(tx + 14, ty + 24 + i * 22, t, 11.5 if not b else 12, "bold" if b else "normal", "start",
               K100 if b else K70)
    sents = [("① 원/달러 환율은 1,321.0원으로", "한 주 전보다 21.7원 내렸습니다.", "맞음", "ok"),
             ("② 환율이 1.6% 올라 해외 결제", "부담이 커졌습니다.", "방향 틀림", "bad"),
             ("③ 국고채 3년 금리는 0.8%p 올라", "3.77%가 되었습니다.", "단위 틀림", "bad"),
             ("④ 전문가들은 다음 달에도 금리가", "오를 것으로 봅니다.", "자료에 없음", "cut")]
    y = 54
    for a, b, verdict, kind in sents:
        s.rect(30, y - 8, 290, 62, fill=WHITE, stroke=K100 if kind != "cut" else K40, sw=1.0, rx=6,
               dash="5 4" if kind == "cut" else None)
        s.text(44, y + 14, a, 12, "normal")
        s.text(44, y + 34, b, 12, "normal")
        if kind == "cut":
            s.line(40, y + 10, 300, y + 10, stroke=K70, sw=1.0)
            s.line(40, y + 30, 230, y + 30, stroke=K70, sw=1.0)
        cx = 360
        if kind == "ok":
            s.path(f"M {cx - 8} {y + 22} L {cx - 2} {y + 29} L {cx + 9} {y + 12}", stroke=K100, sw=2.4)
        else:
            s.line(cx - 7, y + 13, cx + 7, y + 29, stroke=K100, sw=2.4)
            s.line(cx + 7, y + 13, cx - 7, y + 29, stroke=K100, sw=2.4)
        s.text(cx, y + 48, verdict, 10.5, "bold", "middle")
        y += 76
    s.save("ch11-fact-check.svg")


# 9. AI 글 검증 점검표
def verify_checklist():
    s = mf.Svg(W, 470, "AI 글 검증 점검표",
               "네 묶음의 점검 항목이 네모 칸과 함께 있습니다. 숫자 대조 네 항목, 출처 확인 두 항목, 지어낸 사실 두 항목, 선을 넘는 말 두 항목입니다.")
    groups = [("숫자 대조", ["글에 나온 숫자가 모두 숫자 표에 있는가", "단위(%, %p, 원)가 맞는가",
                           "오름과 내림의 방향이 맞는가", "비교 기간(지난주, 지난달, 1년 전)이 맞는가"]),
              ("출처 확인", ["문단마다 자료 기관과 기준 날짜가 있는가", "표에 없는 기관, 보고서, 기사를 끌어오지 않았는가"]),
              ("지어낸 사실", ["사람 이름, 발언, 인용이 들어 있지 않은가", "원인을 단정하지 않고 '~때문일 수 있습니다'로 썼는가"]),
              ("선을 넘는 말", ["'오를 것', '내릴 것' 같은 전망이 없는가", "'사라', '팔라', '지금이 기회' 같은 권유가 없는가"])]
    y = 22
    s.rect(20, 8, 600, 454, fill=WHITE, stroke=K100, sw=1.4, rx=6)
    for g, items in groups:
        y += 14
        s.text(40, y + 8, g, 13.5, "bold")
        y += 16
        for it in items:
            y += 26
            s.rect(52, y - 13, 15, 15, fill=WHITE, stroke=K100, sw=1.3, rx=2)
            s.text(80, y, it, 12.5, "normal")
        y += 10
        s.line(40, y, 600, y, stroke=K15, sw=1.0)
    s.save("ch11-verify-checklist.svg")


# 10. 용어 주석 붙이기
def glossary_note():
    s = mf.Svg(W, 300, "용어 주석 붙이기",
               "왼쪽 위 우리 집 용어 목록에서 프로그램이 해설 문단 속 낱말을 찾아, 보고서에서 처음 나온 곳에 번호를 붙이고 쪽 아래에 짧은 풀이를 답니다. "
               "목록에 없는 어려운 낱말은 AI가 풀이 초안을 쓰고 사람이 확인한 뒤 목록에 더합니다.")
    s.rect(20, 20, 170, 150, fill=K5, stroke=K100, sw=1.2, rx=6)
    s.text(105, 44, "우리 집 용어 목록", 12.5, "bold", "middle")
    for i, t in enumerate(["가산금리", "COFIX", "근원물가", "순환변동치", "매매기준율", "…"]):
        s.text(38, 70 + i * 17, t, 11.5, "normal", "start", K70)
    s.rect(230, 20, 390, 150, fill=WHITE, stroke=K100, sw=1.2, rx=6)
    s.text(246, 44, "해설 문단", 12.5, "bold")
    F = mf.SANS

    def rich(y, parts):
        spans = []
        for kind, txt in parts:
            if kind == "b":
                spans.append(f'<tspan font-weight="bold" text-decoration="underline">{txt}</tspan>')
            elif kind == "sup":
                spans.append(f'<tspan baseline-shift="super" font-size="8.5">{txt}</tspan>')
            else:
                spans.append(f"<tspan>{txt}</tspan>")
        s.add(f'<text x="246" y="{y}" font-family="{F}" font-size="12" fill="{K100}">{"".join(spans)}</text>')

    rich(72, [("n", "변동금리 대출의 지표인 "), ("b", "COFIX"), ("sup", "1"), ("n", "가 지난달 조금")])
    rich(96, [("n", "올랐고, 은행의 "), ("b", "가산금리"), ("sup", "2"), ("n", "도 내려가지 않아")])
    rich(120, [("n", "이번 달 새로 받는 대출의 금리가 넉 달째")])
    rich(144, [("n", "올랐습니다.")])
    arrow_to(s, 192, 95, 228, 95, sw=1.2)
    s.text(210, 85, "찾기", 10.5, "normal", "middle", K70)
    s.line(230, 196, 620, 196, stroke=K100, sw=0.8)
    s.text(246, 220, "1. COFIX: 은행이 새로 모은 돈에 준 금리의 평균. 변동금리 대출의 기준(2장).", 11.5, "normal", "start")
    s.text(246, 242, "2. 가산금리: 은행이 지표금리에 더하는 금리(2장).", 11.5, "normal", "start")
    s.rect(20, 200, 190, 80, fill=WHITE, stroke=K100, sw=1.0, rx=6, dash="5 4")
    s.text(115, 226, "목록에 없는 낱말", 12, "bold", "middle")
    s.text(115, 246, "AI가 풀이 초안", 11, "normal", "middle", K70)
    s.text(115, 264, "→ 사람 확인 → 목록에 더함", 11, "normal", "middle", K70)
    arrow_to(s, 105, 198, 105, 172, sw=1.0, stroke=K70, dash="3 3")
    s.save("ch11-glossary-note.svg")


# 11. 우리 집 투자 원칙 점검과 결정 일지의 고리
def rules_loop():
    s = mf.Svg(W, 330, "원칙 점검과 결정 일지의 고리",
               "원칙 카드를 기준으로 행동(샀음, 팔았음, 하지 않음)을 하고, 결정 일지에 한 줄을 남기고, 보고서와 한 달 회의의 원칙 점검표로 "
               "지켰는지 확인합니다. 시장 분위기와 권유는 점선 상자에서 행동 쪽으로 들어옵니다. 원칙을 고치는 것은 1년에 한 번 조용한 날입니다.")
    # 위 줄: 원칙 카드, 행동, 바깥의 분위기
    box(s, 30, 30, 210, 90, "원칙 카드", "차분할 때 적은 약속\n목적, 기간, 상한, 나눠 담기", sw=2.2)
    box(s, 310, 30, 180, 90, "행동", "샀음, 팔았음,\n하지 않음")
    box(s, 528, 40, 96, 70, "분위기", "단톡방, 권유,\n뉴스", dash="5 4", size=12.5, sub_size=11)
    s.arrow(244, 75, 306)
    s.text(275, 66, "기준", 11, "normal", "middle", K70)
    arrow_to(s, 526, 75, 494, 75, sw=1.2, stroke=K70, dash="4 3")
    # 아래 줄: 원칙 점검표, 결정 일지
    box(s, 30, 200, 210, 90, "원칙 점검표", "지켰음, 어겼음, 해당 없음\n매주 보고서, 매달 회의", fill=K15)
    box(s, 310, 200, 180, 90, "결정 일지", "근거한 원칙 줄,\n그때의 기분, 다시 볼 날")
    arrow_to(s, 460, 122, 460, 198)
    arrow_to(s, 308, 245, 244, 245)
    arrow_to(s, 200, 198, 200, 122, sw=1.2, dash="4 3")
    s.text(212, 156, "원칙을 고치는 것은", 11, "normal", "start", K70)
    s.text(212, 172, "1년에 한 번, 조용한 날", 11, "normal", "start", K70)
    # 맡는 손
    s.text(135, 138, "사람", 11.5, "bold", "middle")
    s.text(400, 138, "사람", 11.5, "bold", "middle")
    s.text(400, 310, "사람이 쓰고 AI가 표로 정리", 11.5, "normal", "middle", K70)
    s.text(135, 310, "AI가 어긋난 줄 표시, 사람이 확인", 11.5, "normal", "middle", K70)
    s.save("ch11-rules-loop.svg")


# 12. 흐름 읽기 칸(가상의 예): 경기의 자리, 돈의 흐름, 시장의 열기
def flow_lines():
    s = mf.Svg(W, 372, "흐름 읽기 칸",
               "보고서 첫 장 아래에 두는 세 줄 칸의 가상의 예입니다. 경기의 자리(경기순환시계 칸과 동행지수 순환변동치 방향), "
               "돈의 흐름(기준금리 방향과 장단기 금리차), 시장의 열기(투자자 예탁금, 거래대금, 소비자심리지수)를 한 줄씩 옮겨 적습니다. "
               "줄마다 왼쪽에 이름과 배운 장, 가운데에 보는 숫자, 오른쪽에 옮겨 적은 예가 있습니다.")
    s.rect(20, 10, 600, 352, fill=WHITE, stroke=K100, sw=1.6, rx=4)
    s.text(40, 42, "흐름 읽기 세 줄", 15, "bold")
    s.text(176, 42, "한 달에 한 번, 월말 발표 뒤에 고쳐 씁니다", 11.5, "normal", "start", K70)
    s.text(600, 42, "가상의 예", 11.5, "bold", "end", K70)
    s.line(40, 54, 600, 54, stroke=K100, sw=1.2)
    s.text(52, 76, "줄", 11, "normal", "start", K70)
    s.text(186, 76, "보는 숫자", 11, "normal", "start", K70)
    s.text(386, 76, "옮겨 적은 예", 11, "normal", "start", K70)
    rows = [("경기의 자리", "5장", ["경기순환시계 칸", "(국가데이터처 화면 그대로)", "동행지수 순환변동치 방향"],
             [("clock", "시계 칸: 회복(화면 옮김)"), ("up", "순환변동치 지난달보다 늘어남")]),
            ("돈의 흐름", "2장, 5장", ["기준금리 최근 결정의 방향", "장단기 금리차", "(국고채 10년 - 3년)"],
             [("flat", "기준금리 지난 결정: 그대로"), ("flat", "금리차 0.4%p, 지난달과 비슷")]),
            ("시장의 열기", "6장", ["투자자 예탁금, 거래대금", "소비자심리지수", "(1년 전과 비교)"],
             [("up", "예탁금, 거래대금 1년 전의 2배 넘음"), ("up", "심리지수 112, 지난달보다 오름")])]
    y = 86
    rh = 76
    for i, (name, ch, nums, ex) in enumerate(rows):
        s.rect(40, y, 560, rh, fill=K5 if i % 2 == 0 else WHITE, stroke=K40, sw=0.8, rx=4)
        s.text(52, y + 32, name, 13.5, "bold")
        s.text(52, y + 52, ch, 11, "normal", "start", K70)
        for j, t in enumerate(nums):
            s.text(186, y + 24 + j * 18, t, 11.5, "normal", "start", K70 if t.startswith("(") else K100)
        for j, (kind, t) in enumerate(ex):
            yy = y + 28 + j * 26
            if kind == "clock":
                for q in range(4):
                    s.rect(386 + (q % 2) * 9, yy - 9 + (q // 2) * 6, 9, 6, fill=WHITE, stroke=K100, sw=0.8)
                s.circle(386 + 13.5, yy, 2.2, fill=K100)
            else:
                sign(s, 395, yy - 2, kind, 6)
            s.text(412, yy + 3, t, 11.5, "normal")
        y += rh + 8
    s.text(40, 348, "자료: 국가데이터처, 한국은행 ECOS   |   최근 값은 바뀔 수 있음   |   판정이나 신호가 아닙니다", 10.5,
           "normal", "start", K70)
    s.save("ch11-flow-lines.svg")


# 13. 속도 고르기 표(가상의 예): 미리 적어 둔 경우와 고른 속도
def pace_table():
    s = mf.Svg(W, 436, "속도 고르기 표",
               "현우와 수아가 조용한 날 미리 적어 둔 속도 고르기 표의 가상의 예입니다. 왼쪽 칸은 흐름 세 줄이 어떤 모습일 때인지, "
               "가운데 칸은 고른 속도(평소대로, 천천히, 멈추고 점검), 오른쪽 칸은 그때 할 일과 원칙 카드의 줄 번호입니다. "
               "표에 없는 조합은 평소대로이고, 맨 아래에는 어느 속도에서도 하지 않을 일이 적혀 있습니다.")
    s.text(24, 26, "현우와 수아의 속도 고르기 표", 14, "bold")
    s.text(616, 26, "가상의 예, 정답 기준이 아닙니다", 11.5, "bold", "end", K70)
    x0, x1, x2, x3 = 24, 268, 392, 616
    s.line(x0, 40, x3, 40, stroke=K100, sw=1.4)
    s.text(x0 + 8, 60, "흐름 세 줄이 이럴 때", 11.5, "bold", "start", K70)
    s.text((x1 + x2) / 2, 60, "고른 속도", 11.5, "bold", "middle", K70)
    s.text(x2 + 12, 60, "할 일(원칙 카드의 줄)", 11.5, "bold", "start", K70)
    s.line(x0, 70, x3, 70, stroke=K40, sw=0.8)
    rows = [(["세 줄 모두 지난달과 비슷"], "평소대로", ["월급날 적립 그대로(3)"]),
            (["시장의 열기: 예탁금과 거래대금이", "1년 전의 두 배를 넘음"], "천천히",
             ["새로 들어온 큰돈은 한 번에 넣지 않고", "6개월에 나눠 넣음(2, 3)"]),
            (["경기의 자리: 시계 칸이 하강에", "석 달째, 실업률도 오름"], "멈추고 점검",
             ["새 투자보다 비상금이 몇 달 치인지", "먼저 확인(1)"]),
            (["돈의 흐름: 기준금리가 두 번", "잇달아 오름"], "멈추고 점검",
             ["전세대출 이자 다시 계산, 투자 비율", "상한 확인(1, 2)"]),
            (["위의 어느 것에도 맞지 않음"], "평소대로", ["다음 달 회의에서 다시 봄"])]
    y = 70
    rh = 58
    for i, (cond, pace, todo) in enumerate(rows):
        last = i == len(rows) - 1
        top = y + 6
        for j, t in enumerate(cond):
            s.text(x0 + 8, top + rh / 2 - 6 * len(cond) + 10 + j * 18, t, 12, "normal", "start", K70 if last else K100)
        bw, bh = 108, 30
        bx, by = (x1 + x2) / 2 - bw / 2, y + rh / 2 - bh / 2
        if pace == "평소대로":
            s.rect(bx, by, bw, bh, fill=WHITE, stroke=K100, sw=1.0, rx=15)
        elif pace == "천천히":
            s.rect(bx, by, bw, bh, fill=K15, stroke=K100, sw=1.0, rx=15)
        else:
            s.rect(bx, by, bw, bh, fill=WHITE, stroke=K100, sw=2.4, rx=15)
        s.text(bx + bw / 2, by + 19.5, pace, 12.5, "bold", "middle")
        arrow_to(s, x1 - 14, y + rh / 2, bx - 4, y + rh / 2, sw=1.0, stroke=K70)
        for j, t in enumerate(todo):
            s.text(x2 + 12, top + rh / 2 - 6 * len(todo) + 10 + j * 18, t, 12, "normal")
        y += rh
        s.line(x0, y, x3, y, stroke=K40 if not last else K100, sw=0.8 if not last else 1.4,
               dash="4 3" if i == len(rows) - 2 else None)
    # 어느 속도에서도 하지 않을 일
    yb = y + 18
    s.rect(x0, yb, x3 - x0, 50, fill=K5, stroke=K100, sw=1.0, rx=6)
    s.text(x0 + 14, yb + 21, "어느 속도에서도 하지 않을 일", 12, "bold")
    s.text(x0 + 14, yb + 40, "월급날 적립 끊기, 투자 비율 상한 넘기기, 혼자 밤에 정하기, 남이 알려 준 것 사기", 11.5,
           "normal", "start", K70)
    s.save("ch11-pace-table.svg")


def main():
    front_page()
    sections()
    section_anatomy()
    calendar()
    pipeline()
    division()
    verdict_weeks()
    fact_check()
    verify_checklist()
    glossary_note()
    rules_loop()
    flow_lines()
    pace_table()


if __name__ == "__main__":
    main()
