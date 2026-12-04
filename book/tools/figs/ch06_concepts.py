#!/usr/bin/env python3
"""6장 "사람의 마음이 만드는 파도" 개념도(SVG). 결과는 book/figures/ch06-*.svg.

실행(저장소 맨 위 폴더에서):  python3 book/tools/make_charts.py 06
make_figures.py의 Svg 클래스를 쓴다(make_figures.py는 고치지 않는다).
대각선 화살표와 여러 줄 상자가 필요해서 이 파일 안에 arrow_to(), box()를 따로 둔다(4장 개념도와 같은 모양).
코스톨라니의 달걀과 엘리어트 파동 도식은 원저자의 그림을 옮긴 것이 아니라 설명을 바탕으로 새로 그린 것이다.
"""
import math

import make_figures as mf
from make_figures import K100, K70, K40, K15, WHITE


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


def box(s, x, y, w, h, lines, fill=WHITE, dash=None, bold_first=True, size=13, sw=1.3):
    """둥근 상자 안에 여러 줄 글자를 가운데 맞춰 적는다."""
    s.rect(x, y, w, h, fill=fill, stroke=K100, sw=sw, rx=7, dash=dash)
    n = len(lines)
    lh = size + 5
    y0 = y + h / 2 - (n - 1) * lh / 2 + size * 0.36
    for i, t in enumerate(lines):
        weight = "bold" if (bold_first and i == 0) else "normal"
        color = K100 if i == 0 else K70
        s.text(x + w / 2, y0 + i * lh, t, size if i == 0 else size - 1.5, weight, "middle", color)


def polyline(s, pts, sw=2.0, stroke=K100, dash=None):
    d = "M " + " L ".join(f"{x:.1f} {y:.1f}" for x, y in pts)
    s.path(d, stroke=stroke, sw=sw, dash=dash)


# --------------------------------------------------------------------------------------------
# 1. 탐욕과 공포의 되먹임 고리
# --------------------------------------------------------------------------------------------
def loop():
    W, H = 640, 330
    s = mf.Svg(W, H, "탐욕과 공포의 되먹임 고리",
               "왼쪽 고리: 값이 오르면 오른 이야기가 퍼지고, 늦을까 봐 사는 사람이 늘어 값이 더 오릅니다. "
               "오른쪽 고리: 값이 내리면 손실 이야기가 퍼지고, 더 잃을까 봐 파는 사람이 늘어 값이 더 내립니다.")
    for cx, title, items, fill in (
            (160, "오를 때: 탐욕의 고리", [["값이 오른다"], ["오른 이야기가 퍼진다", "뉴스, 단톡방, 지인"],
                                     ["늦을까 봐 산다", "\"지금 안 사면 늦는다\""], ["사는 사람이 늘어", "값이 더 오른다"]], WHITE),
            (480, "내릴 때: 공포의 고리", [["값이 내린다"], ["손실 이야기가 퍼진다", "\"반 토막 났다\""],
                                     ["더 잃을까 봐 판다", "\"일단 빠지자\""], ["파는 사람이 늘어", "값이 더 내린다"]], K15)):
        s.text(cx, 24, title, 14, "bold", "middle")
        bw, bh = 150, 46
        pos = [(cx, 70), (cx + 78, 160), (cx, 250), (cx - 78, 160)]  # 위, 오른쪽, 아래, 왼쪽(상자 가운데)
        for (px, py), lines in zip(pos, items):
            box(s, px - bw / 2, py - bh / 2, bw, bh, lines, fill=fill if lines is items[0] else WHITE, size=12.5)
        # 시계 방향 화살표
        arrow_to(s, cx + 40, 93, cx + 62, 136)
        arrow_to(s, cx + 62, 184, cx + 40, 226)
        arrow_to(s, cx - 40, 226, cx - 62, 184)
        arrow_to(s, cx - 62, 136, cx - 40, 93)
    s.line(320, 40, 320, 300, stroke=K40, sw=0.8, dash="4 4")
    s.text(320, 320, "두 고리 모두 값의 움직임이 사람의 행동을 부르고, 그 행동이 다시 값을 움직입니다", 11.5, "normal", "middle", K70)
    s.save("ch06-loop.svg")


# --------------------------------------------------------------------------------------------
# 2. 코스톨라니의 달걀(새로 그림)
# --------------------------------------------------------------------------------------------
def egg():
    W, H = 640, 420
    s = mf.Svg(W, H, "코스톨라니의 달걀",
               "세로로 세운 달걀 모양 고리. 아래 끝이 저점, 위 끝이 고점입니다. 오른쪽 면을 따라 올라가며 "
               "A1 조정 단계, A2 동행 단계, A3 과장 단계, 왼쪽 면을 따라 내려오며 B1 조정 단계, B2 동행 단계, "
               "B3 과장 단계가 있습니다. 단계마다 거래량과 주식을 가진 사람 수가 적혀 있습니다.")
    cx, cy, rx, ry = 320, 210, 100, 148
    top, bot = cy - ry, cy + ry
    s.add(f'<ellipse cx="{cx}" cy="{cy}" rx="{rx}" ry="{ry}" fill="{WHITE}" stroke="{K100}" stroke-width="2.2"/>')
    s.text(cx, top - 26, "고점", 12.5, "bold", "middle")
    s.text(cx, top - 9, "주식이 고집 센 사람에게서 흔들리는 사람에게로", 11, "normal", "middle", K70)
    s.text(cx, bot + 20, "저점", 12.5, "bold", "middle")
    s.text(cx, bot + 37, "주식이 흔들리는 사람에게서 고집 센 사람에게로", 11, "normal", "middle", K70)

    def on_curve(py, side):
        t = (py - cy) / ry
        return cx + side * rx * math.sqrt(max(0.0, 1 - t * t))

    # 흐름 방향: 오른쪽 면은 위로, 왼쪽 면은 아래로(곡선 위의 작은 화살표)
    for side, ya, yb in ((1, cy + 75, cy + 55), (1, cy - 30, cy - 50), (-1, cy - 55, cy - 35), (-1, cy + 50, cy + 70)):
        arrow_to(s, on_curve(ya, side), ya, on_curve(yb, side), yb, sw=2.2, head=11)
    s.text(cx, cy - 8, "오른쪽 면: 오르는 길", 12, "normal", "middle", K70)
    s.text(cx, cy + 14, "왼쪽 면: 내리는 길", 12, "normal", "middle", K70)
    right = [  # (점 y, 이름, 설명)
        (cy + 105, "A1 조정 단계", "거래 적음, 가진 사람 적음"),
        (cy + 25, "A2 동행 단계", "거래 늘어남, 가진 사람 늘어남"),
        (cy - 95, "A3 과장 단계", "거래 아주 많음, 가진 사람 아주 많음"),
    ]
    left = [
        (cy - 95, "B1 조정 단계", "거래 적음, 가진 사람 많음"),
        (cy + 25, "B2 동행 단계", "거래 늘어남, 가진 사람 줄어듦"),
        (cy + 105, "B3 과장 단계", "거래 아주 많음, 가진 사람 아주 적음"),
    ]
    for py, name, desc in right:
        px = on_curve(py, 1)
        s.circle(px, py, 5, fill=K100)
        s.line(px + 8, py, 450, py, stroke=K40, sw=0.8)
        s.text(458, py - 3, name, 13, "bold")
        s.text(458, py + 14, desc, 11, "normal", "start", K70)
    for py, name, desc in left:
        px = on_curve(py, -1)
        s.circle(px, py, 5, fill=WHITE, stroke=K100, sw=1.6)
        s.line(190, py, px - 8, py, stroke=K40, sw=0.8)
        s.text(182, py - 3, name, 13, "bold", "end")
        s.text(182, py + 14, desc, 11, "normal", "end", K70)
    s.save("ch06-egg.svg")


# --------------------------------------------------------------------------------------------
# 3. 엘리어트 파동의 기본 구조, 4. 파동마다 사람들의 기분
# --------------------------------------------------------------------------------------------
WAVE = [(40, 270), (120, 190), (165, 228), (290, 92), (335, 140), (420, 50), (480, 130), (522, 100), (600, 210)]
NAMES = ["", "1", "2", "3", "4", "5", "A", "B", "C"]


def draw_wave(s, labels=True, dy=0):
    pts = [(x, y + dy) for x, y in WAVE]
    polyline(s, pts[:6], sw=2.2)
    polyline(s, pts[5:], sw=2.2, dash="7 4")
    for i, ((x, y), n) in enumerate(zip(pts, NAMES)):
        s.circle(x, y, 3.5, fill=K100)
        if labels and n:
            up = pts[i][1] < pts[i - 1][1]
            s.circle(x, y - 20 if up else y + 20, 11, fill=WHITE, stroke=K100, sw=1.2)
            s.text(x, (y - 20 if up else y + 20) + 4.5, n, 12.5, "bold", "middle")
    return pts


def elliott():
    W, H = 640, 330
    s = mf.Svg(W, H, "엘리어트 파동의 기본 구조",
               "실선으로 1, 2, 3, 4, 5의 다섯 파동이 계단처럼 오르고, 점선으로 A, B, C의 세 파동이 내려옵니다. "
               "아래 괄호에 상승 다섯 개(충격파)와 하락 세 개(조정파)라고 적혀 있습니다.")
    pts = draw_wave(s, dy=10)
    # 괄호
    y = 305
    s.path(f"M {pts[0][0]} {y - 8} L {pts[0][0]} {y} L {pts[5][0]} {y} L {pts[5][0]} {y - 8}", sw=1.2)
    s.text((pts[0][0] + pts[5][0]) / 2, y + 18, "상승 다섯 개: 충격파(1~5)", 12.5, "bold", "middle")
    s.path(f"M {pts[5][0] + 6} {y - 8} L {pts[5][0] + 6} {y} L {pts[8][0]} {y} L {pts[8][0]} {y - 8}", sw=1.2,
           dash="5 3")
    s.text((pts[5][0] + pts[8][0]) / 2 + 3, y + 18, "하락 세 개: 조정파(A~C)", 12.5, "bold", "middle")
    s.text(160, 70, "1, 3, 5: 큰 흐름과 같은 방향", 11.5, "normal", "middle", K70)
    s.text(160, 88, "2, 4: 큰 흐름을 거스르는 쉬어 가기", 11.5, "normal", "middle", K70)
    s.save("ch06-elliott.svg")


def moods():
    W, H = 640, 320
    s = mf.Svg(W, H, "파동마다 사람들의 기분",
               "위에 엘리어트 파동 도식을 작게 그리고, 각 구간의 가운데에서 내린 점선 아래에 그 구간의 기분을 적은 그림. "
               "1파 의심, 2파 다시 불안, 3파 확신, 4파 주춤, 5파 들뜸, A파 설마, B파 안도, C파 공포.")
    pts = [(x, 30 + (y - 50) * 0.7) for x, y in WAVE]
    polyline(s, pts[:6], sw=2.2)
    polyline(s, pts[5:], sw=2.2, dash="7 4")
    for i, ((x, y), n) in enumerate(zip(pts, NAMES)):
        s.circle(x, y, 3.2, fill=K100)
        if n:
            up = pts[i][1] < pts[i - 1][1]
            s.text(x, y - 9 if up else y + 19, n, 12.5, "bold", "middle")
    tags = [("의심", "\"곧 꺼지겠지\"", 0), ("다시 불안", "\"역시 안 되나\"", 1), ("확신", "\"좋은 뉴스뿐\"", 0),
            ("주춤", "\"잠깐 쉬어 가네\"", 1), ("들뜸", "\"지금 안 사면 늦는다\"", 0), ("설마", "\"잠깐 빠진 것\"", 1),
            ("안도", "\"다시 오른다\"", 0), ("공포", "\"다 팔고 나가자\"", 1)]
    shift = {4: -8, 6: 14}
    for i, (name, say, row) in enumerate(tags):
        (x1, y1), (x2, y2) = pts[i], pts[i + 1]
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2
        ty = 238 if row == 0 else 288
        tx = mx + shift.get(i, 0)
        s.line(mx, my + 4, mx, ty - 16, stroke=K40, sw=0.8, dash="2 3")
        s.text(tx, ty, name, 13, "bold", "middle")
        s.text(tx, ty + 16, say, 11, "normal", "middle", K70)
    s.save("ch06-moods.svg")


# --------------------------------------------------------------------------------------------
# 5. 파동 안의 파동(파동의 크기)
# --------------------------------------------------------------------------------------------
def degrees():
    W, H = 640, 300
    s = mf.Svg(W, H, "파동 안의 파동",
               "왼쪽: 작게 그린 큰 파동 1~5와 A~C. 1파를 점선 네모로 둘렀습니다. "
               "오른쪽: 그 1파를 크게 늘려 보면 그 안에 i, ii, iii, iv, v의 작은 다섯 파동이 있습니다.")
    # 왼쪽 작은 그림
    sc, ox, oy = 0.42, 10, 120
    small = [(ox + x * sc, oy + y * sc) for x, y in WAVE]
    polyline(s, small[:6], sw=1.6)
    polyline(s, small[5:], sw=1.6, dash="5 3")
    for i, ((x, y), n) in enumerate(zip(small, NAMES)):
        if n:
            up = small[i][1] < small[i - 1][1]
            s.text(x, y - 7 if up else y + 15, n, 11.5, "bold", "middle")
    x0, y0 = small[0]
    x1, y1 = small[1]
    s.rect(x0 - 6, y1 - 18, x1 - x0 + 14, y0 - y1 + 26, fill="none", stroke=K70, sw=1.0, dash="4 3")
    s.text(140, 270, "큰 파동(몇 년)", 12.5, "bold", "middle")
    # 확대 선
    arrow_to(s, x1 + 10, y0 + 8, 308, 250, sw=1.1, stroke=K70, dash="4 3")
    # 오른쪽 큰 그림: 1파 안의 다섯 파동
    sub = [(320, 250), (380, 180), (410, 210), (500, 90), (530, 120), (610, 40)]
    polyline(s, sub, sw=2.2)
    for i, ((x, y), n) in enumerate(zip(sub, ["", "i", "ii", "iii", "iv", "v"])):
        s.circle(x, y, 3.2, fill=K100)
        if n:
            up = sub[i][1] < sub[i - 1][1]
            s.text(x, y - 10 if up else y + 20, n, 12.5, "bold", "middle")
    s.text(470, 280, "그 1파 하나를 늘려 보면(몇 달)", 12.5, "bold", "middle")
    s.save("ch06-degrees.svg")


# --------------------------------------------------------------------------------------------
# 6. 피보나치 되돌림(노트)
# --------------------------------------------------------------------------------------------
def fib():
    W, H = 640, 280
    s = mf.Svg(W, H, "피보나치 비율로 그은 되돌림 선",
               "가상의 값이 100에서 200으로 오른 뒤 내려올 때, 오른 폭의 38.2%, 50%, 61.8%만큼 되돌린 "
               "161.8, 150, 138.2 높이에 점선을 그은 그림")
    def Y(v):
        return 250 - (v - 80) * 1.7
    pts = [(60, Y(100)), (300, Y(200)), (400, Y(150)), (450, Y(170))]
    polyline(s, pts[:2], sw=2.2)
    polyline(s, pts[1:], sw=2.2, dash="7 4")
    for v, lab in ((200, "200: 오른 꼭대기"), (100, "100: 출발점")):
        s.line(40, Y(v), 600, Y(v), stroke=K40, sw=0.8)
        s.text(605, Y(v) + 4, "", 11)
        s.text(470, Y(v) - 6, lab, 11.5, "normal", "start", K70)
    for v, lab in ((161.8, "38.2% 되돌림: 161.8"), (150, "50% 되돌림: 150"), (138.2, "61.8% 되돌림: 138.2")):
        s.line(300, Y(v), 600, Y(v), stroke=K70, sw=1.0, dash="4 3")
        s.text(470, Y(v) - 5, lab, 12, "bold", "start")
    s.circle(60, Y(100), 3.5)
    s.circle(300, Y(200), 3.5)
    s.text(150, Y(150) - 10, "오른 폭 100", 12, "normal", "middle", K70)
    s.text(320, 270, "숫자는 가상입니다", 11, "normal", "middle", K70)
    s.save("ch06-fib.svg")


# --------------------------------------------------------------------------------------------
# 7. 오늘 이 자리에서 보이는 세 갈래
# --------------------------------------------------------------------------------------------
def forks():
    W, H = 640, 300
    s = mf.Svg(W, H, "오늘 서 있는 자리에서 본 파동",
               "왼쪽 실선은 지금까지 지나온 길이고, 오늘이라고 적힌 세로선 오른쪽으로 점선 세 갈래가 뻗습니다. "
               "위로: 5파가 이어진다는 해석, 옆으로: 4파가 진행 중이라는 해석, 아래로: 이미 A파가 시작되었다는 해석.")
    past = [(30, 250), (90, 200), (120, 222), (220, 110), (250, 135), (300, 95), (340, 140)]
    polyline(s, past, sw=2.2)
    s.line(340, 30, 340, 270, stroke=K70, sw=1.0)
    s.text(340, 22, "오늘", 13, "bold", "middle")
    s.text(185, 285, "지나온 길(이미 아는 것)", 12, "normal", "middle", K70)
    s.text(490, 285, "앞으로의 길(아무도 모르는 것)", 12, "normal", "middle", K70)
    forks_ = [
        ([(340, 140), (380, 120), (400, 130), (470, 55)], "해석 1: 5파가 남았다", 60),
        ([(340, 140), (380, 160), (410, 130), (450, 160), (480, 145)], "해석 2: 4파가 진행 중", 150),
        ([(340, 140), (390, 200), (420, 180), (470, 250)], "해석 3: A파가 시작됨", 240),
    ]
    for pts, lab, ty in forks_:
        polyline(s, pts, sw=1.6, dash="6 4", stroke=K70)
        s.text(490, ty + 4, lab, 12.5, "bold")
    s.circle(340, 140, 5, fill=K100)
    s.save("ch06-forks.svg")


# --------------------------------------------------------------------------------------------
# 8. 단톡방 메시지를 받았을 때 우리 집 원칙
# --------------------------------------------------------------------------------------------
def rules():
    W, H = 640, 330
    s = mf.Svg(W, H, "분위기에 흔들리지 않는 우리 집 원칙",
               "맨 위 점선 상자: 단톡방 메시지 '지금 안 사면 늦는다'. 그 아래 하루 기다리기 상자를 거쳐, "
               "세 질문 상자(미리 정한 규칙 안의 일인가, 비상금을 건드리지 않는가, 나눠 담는가)로 이어지고, "
               "맨 아래 상자에 셋 다 예일 때만 정해 둔 만큼 한다고 적혀 있습니다.")
    box(s, 170, 12, 300, 46, ["단톡방: \"지금 안 사면 늦는다\"", "마음이 급해지는 순간"], dash="6 4", size=13)
    arrow_to(s, 320, 58, 320, 84)
    box(s, 200, 86, 240, 40, ["하루 기다리고, 둘이 함께 봅니다"], fill=K15, size=13)
    xs = [20, 225, 430]
    qs = [["① 미리 정한 규칙", "안에 있는 일인가?", "(무엇을, 얼마나, 언제)"],
          ["② 비상금은", "그대로 남는가?", "(생활비 몇 달 치)"],
          ["③ 한 번에가 아니라", "나눠 담는가?", "(시기와 종류를 나눔)"]]
    for x, q in zip(xs, qs):
        arrow_to(s, 320, 126, x + 95, 160, sw=1.2)
        s.rect(x, 162, 190, 76, fill=WHITE, stroke=K100, sw=1.3, rx=7)
        s.text(x + 95, 186, q[0], 13, "bold", "middle")
        s.text(x + 95, 204, q[1], 13, "bold", "middle")
        s.text(x + 95, 224, q[2], 11, "normal", "middle", K70)
        arrow_to(s, x + 95, 238, 320, 268, sw=1.2)
    box(s, 130, 270, 380, 48, ["셋 다 \"예\"일 때만, 정해 둔 만큼", "하나라도 \"아니요\"이면 이번에는 넘깁니다"], size=13, sw=2.0)
    s.save("ch06-rules.svg")


def main():
    loop()
    egg()
    elliott()
    moods()
    degrees()
    fib()
    forks()
    rules()


if __name__ == "__main__":
    main()
