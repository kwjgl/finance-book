#!/usr/bin/env python3
"""5장 "경기의 리듬" 개념도. 실행: python3 book/tools/make_charts.py 05
make_figures.py 의 Svg 클래스를 쓴다(make_figures.py 는 고치지 않는다). 결과는 book/figures/ch05-*.svg.
숫자가 들어간 그림(평균의 함정)은 가상의 예이다.
"""
import math

import make_figures as mf
from make_figures import K100, K70, K40, K15, WHITE

W = 640


def arrow_to(s, x1, y1, x2, y2, sw=1.4, stroke=K100, dash=None):
    """임의 방향 화살표(x2, y2가 끝)."""
    ang = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - 8 * math.cos(ang), y2 - 8 * math.sin(ang)
    s.line(x1, y1, bx, by, stroke=stroke, sw=sw, dash=dash)
    p1 = (x2 - 10 * math.cos(ang) + 5 * math.sin(ang), y2 - 10 * math.sin(ang) - 5 * math.cos(ang))
    p2 = (x2 - 10 * math.cos(ang) - 5 * math.sin(ang), y2 - 10 * math.sin(ang) + 5 * math.cos(ang))
    s.add(f'<polygon points="{x2:.1f},{y2:.1f} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}" fill="{stroke}"/>')


def box(s, x, y, w, h, title, sub=None, fill=WHITE, dash=None, sw=1.4, size=13.5):
    s.rect(x, y, w, h, fill=fill, stroke=K100, sw=sw, rx=8, dash=dash)
    if sub:
        lines = sub.split("\n")
        top = y + h / 2 - 7 * len(lines)
        s.text(x + w / 2, top + 4, title, size, "bold", "middle")
        for i, line in enumerate(lines):
            s.text(x + w / 2, top + 22 + i * 15, line, 11.5, "normal", "middle", K70)
    else:
        s.text(x + w / 2, y + h / 2 + 5, title, size, "bold", "middle")


# 1. 확장과 수축: 추세선 위아래를 오가는 경기
def cycle():
    s = mf.Svg(W, 320, "확장과 수축",
               "오른쪽 위로 올라가는 점선 추세선을 따라 실선의 경기가 오르내립니다. 저점에서 정점까지 오르는 구간이 확장, "
               "정점에서 다음 저점까지 내려가는 구간이 수축이고, 저점에서 다음 저점까지가 한 번의 순환입니다.")
    x0, x1 = 40, 610
    base, slope, amp = 215, -0.11, 45

    def f(x):
        t = (x - x0) / (x1 - x0)
        return base + slope * (x - x0) - amp * math.sin(2 * math.pi * 1.8 * t - 2.7)

    pts = [(x, f(x)) for x in range(x0, x1 + 1, 3)]
    s.path("M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts), stroke=K100, sw=2.2)
    s.line(x0, base, x1, base + slope * (x1 - x0), stroke=K40, sw=1.2, dash="6 5")
    s.text(x1, base + slope * (x1 - x0) + 22, "추세", 11.5, "normal", "end", K70)
    # 정점과 저점 찾기
    marks = []
    for i in range(1, len(pts) - 1):
        if pts[i][1] < pts[i - 1][1] and pts[i][1] <= pts[i + 1][1]:
            marks.append(("정점", pts[i]))
        if pts[i][1] > pts[i - 1][1] and pts[i][1] >= pts[i + 1][1]:
            marks.append(("저점", pts[i]))
    for name, (x, y) in marks:
        s.circle(x, y, 4.5, fill=K100 if name == "정점" else WHITE, stroke=K100, sw=1.4)
        s.text(x, y - 12 if name == "정점" else y + 22, name, 12.5, "bold", "middle")
    tr = [p for n, p in marks if n == "저점"]
    pk = [p for n, p in marks if n == "정점"]
    # 확장과 수축 구간 표시(첫 저점에서 다음 저점까지)
    t1, p1, t2 = tr[0], [p for p in pk if p[0] > tr[0][0]][0], tr[1]
    yb = 305
    for a, b, lab, fill in ((t1[0], p1[0], "확장", K15), (p1[0], t2[0], "수축", WHITE)):
        s.rect(a, yb - 13, b - a, 18, fill=fill, stroke=K100, sw=1.0)
        s.text((a + b) / 2, yb + 1, lab, 12, "bold", "middle")
    for x in (t1[0], p1[0], t2[0]):
        s.line(x, yb - 13, x, yb - 40, stroke=K40, sw=0.8, dash="3 3")
    s.line(t1[0], 34, t2[0], 34, stroke=K70, sw=1.0)
    s.line(t1[0], 28, t1[0], 40, stroke=K70, sw=1.0)
    s.line(t2[0], 28, t2[0], 40, stroke=K70, sw=1.0)
    s.text((t1[0] + t2[0]) / 2, 26, "한 번의 순환(저점에서 다음 저점까지)", 11.5, "normal", "middle", K70)
    s.save("ch05-cycle.svg")


# 2. 통계청 경기순환시계의 두 축과 네 칸
def clock():
    s = mf.Svg(W, 370, "경기순환시계 읽는 법",
               "가로축은 순환변동치가 전달보다 늘었는지 줄었는지, 세로축은 순환변동치가 추세보다 위인지 아래인지를 나타냅니다. "
               "오른쪽 위는 상승, 왼쪽 위는 둔화, 왼쪽 아래는 하강, 오른쪽 아래는 회복입니다. 지표는 대개 시곗바늘과 반대 방향으로 돕니다.")
    cx, cy, r = 320, 165, 125
    s.rect(cx - r, cy - r, 2 * r, 2 * r, fill=WHITE, stroke=K70, sw=1.0)
    s.rect(cx, cy - r, r, r, fill=K15, stroke=None)
    s.line(cx - r - 10, cy, cx + r + 10, cy, stroke=K100, sw=1.2)
    s.line(cx, cy + r + 10, cx, cy - r - 10, stroke=K100, sw=1.2)
    s.rect(cx - r, cy - r, 2 * r, 2 * r, fill="none", stroke=K70, sw=1.0)
    quad = [(cx + r / 2, cy - r / 2, "상승", "추세 위, 늘어남"),
            (cx - r / 2, cy - r / 2, "둔화", "추세 위, 줄어듦"),
            (cx - r / 2, cy + r / 2, "하강", "추세 아래, 줄어듦"),
            (cx + r / 2, cy + r / 2, "회복", "추세 아래, 늘어남")]
    for x, y, t, sub in quad:
        s.text(x, y - 2, t, 15, "bold", "middle")
        s.text(x, y + 17, sub, 11, "normal", "middle", K70)
    # 도는 방향(반시계)
    rr = 117
    for a0, a1 in ((62, 118), (152, 208), (242, 298), (332, 388)):
        pts = [(cx + rr * math.cos(math.radians(a)), cy - rr * math.sin(math.radians(a))) for a in range(a0, a1 + 1, 5)]
        s.path("M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts[:-1]), stroke=K70, sw=1.2, dash="4 3")
        arrow_to(s, pts[-2][0], pts[-2][1], pts[-1][0], pts[-1][1], sw=1.2, stroke=K70)
    # 축 이름
    s.text(cx + r + 14, cy + 4, "늘어남", 11.5, "normal", "start", K70)
    s.text(cx - r - 14, cy + 4, "줄어듦", 11.5, "normal", "end", K70)
    s.text(cx, cy - r - 16, "추세보다 위", 11.5, "normal", "middle", K70)
    s.text(cx, cy + r + 26, "추세보다 아래", 11.5, "normal", "middle", K70)
    s.text(20, 340, "가로축: 순환변동치의 전월 대비 증감", 11.5, "normal", "start", K70)
    s.text(20, 358, "세로축: 순환변동치의 수준(추세에서 벗어난 정도)", 11.5, "normal", "start", K70)
    s.text(620, 358, "칸 이름은 통계청의 정의", 11, "normal", "end", K70)
    s.save("ch05-clock.svg")


# 3. 평균의 함정(가상의 다섯 집)
def average():
    s = mf.Svg(W, 270, "평균과 중앙값",
               "가상의 다섯 집 월 소득 200, 250, 300, 350, 1,400만 원. 평균은 500만 원으로 다섯 집 가운데 네 집보다 높고, "
               "가운데 집의 소득인 중앙값은 300만 원입니다.")
    vals = [200, 250, 300, 350, 1400]
    names = ["가", "나", "다", "라", "마"]
    base, top, unit = 225, 40, (225 - 40) / 1400
    bw, gap, x0 = 64, 30, 160
    for i, (v, n) in enumerate(zip(vals, names)):
        x = x0 + i * (bw + gap)
        fill = K70 if i == 2 else K15
        s.rect(x, base - v * unit, bw, v * unit, fill=fill, stroke=K100, sw=1.0)
        s.text(x + bw / 2, base - v * unit - 7, f"{v:,}", 12.5, "bold", "middle")
        s.text(x + bw / 2, base + 18, f"{n} 집", 12, "normal", "middle")
    s.line(150, base, 620, base, stroke=K100, sw=1.2)
    ya = base - 500 * unit
    s.line(155, ya, 620, ya, stroke=K100, sw=1.3, dash="7 4")
    s.text(150, ya + 5, "평균 500", 12.5, "bold", "end")
    ym = base - 300 * unit
    s.line(155, ym, 620, ym, stroke=K70, sw=1.0, dash="2 3")
    s.text(150, ym + 5, "중앙값 300", 12, "normal", "end", K70)
    s.text(620, 258, "월 소득, 만 원(가상의 예)", 11, "normal", "end", K70)
    s.save("ch05-average.svg")


# 4. 재고가 만드는 짧은 순환(키친 파동의 설명)
def kitchin_loop():
    s = mf.Svg(W, 230, "재고가 만드는 짧은 순환",
               "주문이 늘면 기업은 생산을 늘리고 재고를 넉넉히 쌓습니다. 팔리는 속도가 느려지면 재고가 쌓이고, "
               "기업은 생산을 줄여 재고를 줄입니다. 재고가 바닥나면 다시 생산을 늘립니다.")
    w, h, gap, y = 132, 92, 24, 40
    items = [("주문이 늘어남", "창고가 빠르게\n비어 감", WHITE),
             ("생산을 늘림", "재고를 넉넉히\n쌓아 둠", K15),
             ("판매가 주춤함", "쌓인 재고가\n남아돎", WHITE),
             ("생산을 줄임", "재고를 덜어\n내는 동안", K15)]
    x0 = (W - (4 * w + 3 * gap)) / 2
    for i, (t, sub, fill) in enumerate(items):
        x = x0 + i * (w + gap)
        box(s, x, y, w, h, t, sub, fill=fill)
        if i < 3:
            s.arrow(x + w + 3, y + h / 2, x + w + gap - 3)
    xa, xb, yb = x0 + 3.5 * w + 3 * gap, x0 + w / 2, y + h
    s.path(f"M {xa} {yb + 4} L {xa} {yb + 45} L {xb} {yb + 45} L {xb} {yb + 14}", stroke=K70, sw=1.3, dash="6 4")
    s.add(f'<polygon points="{xb},{yb + 4} {xb - 5},{yb + 14} {xb + 5},{yb + 14}" fill="{K70}"/>')
    s.text(W / 2, yb + 39, "재고가 바닥나면 다시 처음으로(한 바퀴에 보통 3~4년)", 11.5, "normal", "middle", K70)
    s.save("ch05-kitchin-loop.svg")


# 5. 기술 혁명의 다섯 물결(카를로타 페레스의 구분)
def long_waves():
    s = mf.Svg(W, 330, "기술 혁명의 다섯 물결",
               "카를로타 페레스(2002)는 1771년 산업혁명, 1829년 증기와 철도, 1875년 철강과 전기와 중공업, "
               "1908년 석유와 자동차와 대량생산, 1971년 정보통신을 다섯 번의 기술 혁명이 시작된 해로 꼽습니다.")
    xa, xb, ya, yb = 40, 610, 1760, 2030
    sx = lambda yr: xa + (yr - ya) / (yb - ya) * (xb - xa)  # noqa: E731
    waves = [(1771, "산업혁명", "기계 방적, 운하"), (1829, "증기와 철도", "증기기관, 철도"),
             (1875, "철강과 전기", "철강, 전기, 중화학"), (1908, "석유와 자동차", "자동차, 대량생산"),
             (1971, "정보통신", "반도체, 컴퓨터, 인터넷")]
    base = 260
    for i, (yr, t, sub) in enumerate(waves):
        nxt = waves[i + 1][0] if i + 1 < len(waves) else 2030
        x1, x2 = sx(yr), sx(min(nxt + 25, 2030))
        pts = []
        for k in range(41):
            xx = x1 + (x2 - x1) * k / 40
            pts.append((xx, base - 95 * math.sin(math.pi * k / 40) ** 1.5))
        s.path("M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts), stroke=K100 if i % 2 == 0 else K70, sw=1.8,
               dash=None if i % 2 == 0 else "6 4")
        s.circle(x1, base, 4, fill=K100)
        ty = 45 if i % 2 == 0 else 100
        s.text(x1 + 6, ty, f"{yr}년", 12, "bold", "start")
        s.text(x1 + 6, ty + 16, t, 12.5, "bold", "start")
        s.text(x1 + 6, ty + 31, sub, 11, "normal", "start", K70)
    s.line(xa, base, xb, base, stroke=K100, sw=1.2)
    for yr in range(1775, 2030, 25):
        x = sx(yr)
        s.line(x, base, x, base + 5, stroke=K70, sw=0.8)
        if yr % 50 == 0:
            s.text(x, base + 20, f"{yr}", 11, "normal", "middle", K70)
    s.text(xb, 320, "점은 페레스가 꼽은 시작 해, 곡선의 모양은 개념 표시", 11, "normal", "end", K70)
    s.save("ch05-long-waves.svg")


def main():
    cycle()
    clock()
    average()
    kitchin_loop()
    long_waves()


if __name__ == "__main__":
    main()
