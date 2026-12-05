#!/usr/bin/env python3
"""7장 "거품과 위기의 역사: 미국과 한국" 개념도(SVG). 결과는 book/figures/ch07-*.svg.

실행(저장소 맨 위 폴더에서):  python3 book/tools/make_charts.py 07
make_figures.py의 Svg 클래스를 쓴다(make_figures.py는 고치지 않는다).
대각선, 세로 화살표가 필요해서 이 파일 안에 arrow_to()와 box()를 따로 둔다.
"""
import math

import make_figures as mf
from make_figures import K100, K70, K40, K15, WHITE

W = 640


def arrow_to(s, x1, y1, x2, y2, sw=1.5, stroke=K100, dash=None, head=9):
    """(x1, y1)에서 (x2, y2)로 가는 화살표. 방향은 자유롭다."""
    ang = math.atan2(y2 - y1, x2 - x1)
    ex, ey = x2 - (head - 2) * math.cos(ang), y2 - (head - 2) * math.sin(ang)
    s.line(x1, y1, ex, ey, stroke=stroke, sw=sw, dash=dash)
    lx = x2 - head * math.cos(ang) + 5 * math.sin(ang)
    ly = y2 - head * math.sin(ang) - 5 * math.cos(ang)
    rx = x2 - head * math.cos(ang) - 5 * math.sin(ang)
    ry = y2 - head * math.sin(ang) + 5 * math.cos(ang)
    s.add(f'<polygon points="{x2:.1f},{y2:.1f} {lx:.1f},{ly:.1f} {rx:.1f},{ry:.1f}" fill="{stroke}"/>')


def box(s, x, y, w, h, lines, fill=WHITE, dash=None, size=12.5, sw=1.3):
    """둥근 상자 안에 여러 줄 글자를 가운데 맞춰 적는다. 첫 줄은 굵게, 나머지는 보조 글자."""
    s.rect(x, y, w, h, fill=fill, stroke=K100, sw=sw, rx=7, dash=dash)
    n = len(lines)
    lh = size + 5
    y0 = y + h / 2 - (n - 1) * lh / 2 + size * 0.36
    for i, t in enumerate(lines):
        s.text(x + w / 2, y0 + i * lh, t, size if i == 0 else size - 1.5,
               "bold" if i == 0 else "normal", "middle", K100 if i == 0 else K70)


# --------------------------------------------------------------------------------------------
# 1. 한미 위기 연표(1929~2022). 1925~1990은 좁게, 1990~2025는 넓게 그린다.
# --------------------------------------------------------------------------------------------
def timeline():
    H = 330
    s = mf.Svg(W, H, "한미 위기 연표",
               "위쪽은 미국, 아래쪽은 한국의 경제 위기. 미국은 1929년 대공황, 1970년대 석유 파동과 스태그플레이션, "
               "1979~1982년 볼커의 금리 인상, 1987년 블랙 먼데이, 2000년 닷컴 버블 붕괴, 2008년 금융위기. "
               "한국은 1997년 외환위기, 2003년 카드 대란, 2008년 금융위기. 2020년 코로나 충격과 2022년 금리 급등은 "
               "두 나라가 함께 겪음. 1990년 앞쪽은 가로 간격을 좁게 그림")
    x0, xb, x1, y = 24, 280, 616, 165

    def X(yr):
        if yr <= 1990:
            return x0 + (yr - 1925) * (xb - x0) / (1990 - 1925)
        return xb + (yr - 1990) * (x1 - xb) / (2026 - 1990)

    # 함께 겪은 위기 띠
    s.rect(X(2019.6), y - 40, X(2023) - X(2019.6), 80, fill=K15, stroke=None)
    # 축과 눈금
    s.line(x0, y, xb - 5, y, stroke=K100, sw=1.4)
    s.line(xb + 5, y, x1, y, stroke=K100, sw=1.4)
    s.line(xb - 9, y + 6, xb - 3, y - 6, stroke=K100, sw=1.2)
    s.line(xb + 3, y + 6, xb + 9, y - 6, stroke=K100, sw=1.2)
    for yr in [1930, 1950, 1970, 1990, 2000, 2010, 2020]:
        s.line(X(yr), y - 4, X(yr), y + 4, stroke=K100, sw=1)
        s.text(X(yr), y + 18, str(yr), 11, "normal", "middle", K70)
    s.text(x1, 22, "미국", 13.5, "bold", "end")
    s.text(x1, H - 12, "한국", 13.5, "bold", "end")

    up = [  # (연도, 높이, 제목, 둘째 줄, 글자 정렬)
        (1929, 3, "1929 대공황", "주가 폭락, 은행 도산", "start"),
        (1973, 1, "1973, 1979 석유 파동", "스태그플레이션", "end"),
        (1981, 2, "1979~1982 볼커", "금리 19%대까지", "end"),
        (1987, 3, "1987 블랙 먼데이", "하루 22.6% 하락", "start"),
        (2000, 1, "2000 닷컴 버블", "기술주 폭락", "middle"),
        (2008, 2, "2008 금융위기", "집값 하락, 금융 불안", "middle"),
    ]
    for yr, lvl, t1, t2, anc in up:
        x = X(yr)
        ty = y - 20 - 36 * lvl
        s.line(x, y, x, ty + 6, stroke=K70, sw=0.9)
        s.circle(x, y, 3.6, fill=K100)
        tx = x if anc == "middle" else (x + 4 if anc == "start" else x - 4)
        s.text(tx, ty - 10, t1, 11.5, "bold", anc)
        s.text(tx, ty + 4, t2, 11, "normal", anc, K70)
    down = [
        (1997, 2, "1997 외환위기", "환율 2배, 실업 급증", "middle"),
        (2003, 1, "2003 카드 대란", "신용불량자 급증", "middle"),
        (2008, 3, "2008 금융위기", "환율 급등, 수출 감소", "middle"),
    ]
    for yr, lvl, t1, t2, anc in down:
        x = X(yr)
        ty = y + 28 + 30 * lvl
        s.line(x, y, x, ty - 14, stroke=K70, sw=0.9)
        s.circle(x, y, 3.6, fill=K100)
        s.text(x, ty, t1, 11.5, "bold", anc)
        s.text(x, ty + 14, t2, 11, "normal", anc, K70)
    # 함께 겪은 위기(2020, 2022)
    for yr in (2020, 2022):
        s.rect(X(yr) - 4, y - 4, 8, 8, fill=K100, stroke=None)
    s.text(X(2021.3), y - 62, "2020 코로나", 11.5, "bold", "middle")
    s.text(X(2021.3), y - 48, "두 나라 함께", 11, "normal", "middle", K70)
    s.text(X(2021.3), y + 56, "2022 금리 급등", 11.5, "bold", "middle")
    s.text(X(2021.3), y + 70, "두 나라 함께", 11, "normal", "middle", K70)
    s.save("ch07-timeline.svg")


# --------------------------------------------------------------------------------------------
# 2. 거품의 다섯 단계(킨들버거가 민스키의 생각을 정리한 순서를 새로 그림)
# --------------------------------------------------------------------------------------------
def bubble_stages():
    H = 300
    s = mf.Svg(W, H, "거품의 다섯 단계",
               "가격 곡선이 처음에는 천천히, 이어서 가파르게 오르고, 꼭대기에서 꺾인 뒤 빠르게 떨어짐. "
               "아래에 다섯 단계 이름: 새로운 이야기, 돈이 몰림, 열광, 불안, 공황")
    ax0, ay0 = 40, 220
    s.line(ax0, ay0, 610, ay0, stroke=K100, sw=1.1)
    arrow_to(s, ax0, ay0, ax0, 26, sw=1.1)
    s.text(ax0 + 8, 34, "가격", 12, "bold", "start")
    s.text(606, ay0 + 16, "시간", 12, "bold", "end")
    # 단계 경계
    bounds = [ax0, 150, 270, 380, 450, 610]
    for b in bounds[1:-1]:
        s.line(b, 40, b, ay0, stroke=K40, sw=0.8, dash="3 4")
    # 꼭대기 부근 음영
    s.rect(270, 40, 110, ay0 - 40, fill=K15, stroke=None)
    s.path("M 45 200 C 110 196, 140 188, 165 175 C 215 150, 245 120, 275 95 "
           "C 305 70, 330 48, 352 50 C 372 52, 382 66, 400 90 C 425 125, 445 165, 470 185 "
           "C 500 205, 550 200, 605 196", stroke=K100, sw=2.6)
    names = [("① 새로운 이야기", "새 기술, 새 제도"), ("② 돈이 몰림", "값이 오르고 빚이 늘어남"),
             ("③ 열광", "이번엔 다르다"), ("④ 불안", "먼저 팔기"), ("⑤ 공황", "모두 팔려 함")]
    for i, (t1, t2) in enumerate(names):
        cx = (bounds[i] + bounds[i + 1]) / 2
        s.text(cx, ay0 + 26, t1, 12, "bold", "middle")
        s.text(cx, ay0 + 42, t2, 11, "normal", "middle", K70)
    s.text(352, 38, "꼭대기", 11, "normal", "middle", K70)
    s.save("ch07-bubble-stages.svg")


# --------------------------------------------------------------------------------------------
# 3. 1930년대 초 미국의 악순환
# --------------------------------------------------------------------------------------------
def depression_loop():
    H = 340
    s = mf.Svg(W, H, "대공황의 악순환",
               "주가 폭락에서 시작해 예금 인출, 은행 도산, 대출과 통화량 감소, 물가 하락과 기업 도산, "
               "실업 증가와 소비 감소로 이어지고 다시 은행 불안으로 돌아오는 여섯 칸 고리")
    cx, cy, rx, ry = 320, 170, 236, 128
    w, h = 160, 56
    items = [["주가 폭락", "1929년 10월"], ["예금 인출 소동", "은행을 믿지 못함"],
             ["은행 문 닫음", "1930~1933년 약 9천 곳"], ["돈줄이 마름", "대출과 통화량 감소"],
             ["물가 하락, 기업 도산", "빚의 무게가 커짐"], ["실업 증가, 소비 감소", "1933년 실업률 약 25%"]]
    pts = []
    for i in range(6):
        a = -math.pi / 2 + i * math.pi / 3
        pts.append((cx + rx * math.cos(a), cy + ry * math.sin(a)))
    for i, ((x, y), t) in enumerate(zip(pts, items)):
        box(s, x - w / 2, y - h / 2, w, h, t, fill=K15 if i == 0 else WHITE, size=12.5)
    def edge(xc, yc, dx, dy, pad=5):
        """상자 가운데에서 (dx, dy) 방향으로 나가 상자 테두리에 닿는 점."""
        t = min((w / 2) / abs(dx) if dx else 1e9, (h / 2) / abs(dy) if dy else 1e9)
        d = math.hypot(dx, dy)
        return xc + dx * t + dx / d * pad, yc + dy * t + dy / d * pad

    for i in range(6):
        (xa, ya), (xb, yb) = pts[i], pts[(i + 1) % 6]
        if i == 5:   # 마지막 칸은 둘째 칸(예금 인출)으로 돌아간다
            (xb, yb) = pts[1]
        dx, dy = xb - xa, yb - ya
        sx, sy = edge(xa, ya, dx, dy)
        ex, ey = edge(xb, yb, -dx, -dy)
        arrow_to(s, sx, sy, ex, ey, sw=1.4, dash="5 4" if i == 5 else None)
    s.text(cx, cy - 4, "한 칸의 충격이", 11.5, "normal", "middle", K70)
    s.text(cx, cy + 13, "다음 칸을 키움", 11.5, "normal", "middle", K70)
    s.save("ch07-depression-loop.svg")


# --------------------------------------------------------------------------------------------
# 4. 2008년 서브프라임 위기가 번진 길
# --------------------------------------------------------------------------------------------
def subprime_chain():
    H = 270
    s = mf.Svg(W, H, "서브프라임 위기가 번진 길",
               "위 줄: 집값 상승과 쉬운 대출, 대출을 묶은 증권, 세계 금융회사가 사들임. "
               "아래 줄(오른쪽에서 왼쪽): 금리 상승과 집값 하락으로 연체 증가, 증권값 폭락과 금융회사 손실, "
               "서로 못 믿어 돈줄이 마르고 대출이 끊겨 실업 증가")
    w, h = 182, 68
    xs = [18, 229, 440]
    y1, y2 = 26, 172
    r1 = [["① 집값 상승, 쉬운 대출", "신용이 낮은 사람에게도"], ["② 대출을 묶어 증권으로", "위험이 잘 보이지 않음"],
          ["③ 세계 금융회사가 삼", "빌린 돈으로 더 많이"]]
    r2 = [["⑥ 대출 끊김, 실업", "실물 경제의 침체"], ["⑤ 서로 못 믿음", "금융회사끼리 돈줄이 마름"],
          ["④ 집값 하락, 연체 증가", "증권값 폭락, 손실"]]
    for i, (x, t) in enumerate(zip(xs, r1)):
        box(s, x, y1, w, h, t)
        if i < 2:
            arrow_to(s, x + w + 4, y1 + h / 2, xs[i + 1] - 4, y1 + h / 2)
    for i, (x, t) in enumerate(zip(xs, r2)):
        box(s, x, y2, w, h, t, fill=K15 if i == 2 else WHITE)
        if i > 0:
            arrow_to(s, x - 4, y2 + h / 2, xs[i - 1] + w + 4, y2 + h / 2)
    arrow_to(s, xs[2] + w / 2, y1 + h + 4, xs[2] + w / 2, y2 - 4)
    s.text(xs[2] + w / 2 - 8, (y1 + h + y2) / 2 + 4, "2006년 집값 꺾임", 11.5, "normal", "end", K70)
    s.save("ch07-subprime-chain.svg")


# --------------------------------------------------------------------------------------------
# 5. 2003년 카드 대란의 고리
# --------------------------------------------------------------------------------------------
def card_loop():
    H = 320
    s = mf.Svg(W, H, "카드 대란의 고리",
               "1999년 규제 완화에서 출발해 카드 발급 급증, 현금서비스로 생활비, 다른 카드로 돌려막기, "
               "연체 증가와 한도 축소, 신용불량자 증가와 소비 감소로 이어지는 흐름")
    box(s, 14, 22, 180, 62, ["1999년 규제 완화", "현금서비스 한도 폐지 등"], dash="5 4")
    w, h = 180, 62
    pos = [(230, 22), (446, 22), (446, 130), (446, 238), (230, 238), (14, 238)]
    texts = [["카드 발급 급증", "소득 확인 없이도"], ["현금서비스로 생활비", "카드가 대출 수단이 됨"],
             ["다른 카드로 돌려막기", "빚으로 빚을 갚음"], ["연체 늘고 한도 축소", "2002년부터 규제 강화"],
             ["돌려막기 끊김", "한 장이 막히면 모두 막힘"], ["신용불량자 급증", "2003년 말 372만 명"]]
    for i, ((x, y), t) in enumerate(zip(pos, texts)):
        box(s, x, y, w, h, t, fill=K15 if i == 5 else WHITE)
    arrow_to(s, 194 + 4, 53, 230 - 4, 53)
    arrow_to(s, 410 + 4, 53, 446 - 4, 53)
    arrow_to(s, 536, 84 + 4, 536, 130 - 4)
    arrow_to(s, 536, 192 + 4, 536, 238 - 4)
    arrow_to(s, 446 - 4, 269, 410 + 4, 269)
    arrow_to(s, 230 - 4, 269, 194 + 4, 269)
    box(s, 14, 130, 180, 62, ["소비 감소", "2003~2004년 민간소비 감소"], dash="5 4")
    arrow_to(s, 104, 238 - 4, 104, 192 + 4)
    s.save("ch07-card-loop.svg")


# --------------------------------------------------------------------------------------------
# 6. 2008년 미국발 위기가 한국에 온 세 길
# --------------------------------------------------------------------------------------------
def korea_2008_paths():
    H = 300
    s = mf.Svg(W, H, "미국발 위기가 한국에 온 길",
               "왼쪽 미국 금융위기에서 세 길이 나옴. 외국인 주식 매도로 주가 하락, 달러 빌리기 어려워져 환율 급등, "
               "세계 수요 감소로 수출과 일자리 감소. 오른쪽 점선 상자는 각 길을 막은 장치: "
               "기준금리 인하, 한미 통화스와프, 정부 지출 확대")
    box(s, 10, 110, 128, 80, ["미국 금융위기", "2008년 9월"], fill=K15, size=13)
    rows = [(26, ["외국인이 주식을 팖", "안전한 달러로"], ["코스피 하락", "2008년 10월 900선"]),
            (118, ["달러 빌리기 어려움", "해외 빚 만기 연장 어려움"], ["환율 급등", "1,500원대"]),
            (210, ["세계 수요 감소", "수출 주문이 줄어듦"], ["생산, 일자리 감소", "2009년 초 역성장"])]
    w1, w2, h = 168, 132, 62
    for y, a, b in rows:
        box(s, 172, y, w1, h, a)
        box(s, 372, y, w2, h, b)
        arrow_to(s, 138 + 4, 150, 172 - 4, y + h / 2, sw=1.3)
        arrow_to(s, 172 + w1 + 4, y + h / 2, 372 - 4, y + h / 2)
    fixes = ["기준금리 인하", "한미 통화스와프", "정부 지출 확대"]
    for (y, _, _), f in zip(rows, fixes):
        s.rect(528, y + 12, 104, 38, fill=WHITE, stroke=K100, sw=1, rx=6, dash="5 4")
        s.text(580, y + 36, f, 11.5, "bold", "middle")
        s.line(504 + 4, y + h / 2, 528 - 2, y + h / 2, stroke=K40, sw=1, dash="3 3")
    s.text(580, 18, "막은 장치", 11.5, "normal", "middle", K70)
    s.save("ch07-korea-2008.svg")


def main():
    timeline()
    bubble_stages()
    depression_loop()
    subprime_chain()
    card_loop()
    korea_2008_paths()


if __name__ == "__main__":
    main()
