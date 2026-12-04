"""1장 개념도(SVG). 실행: python3 book/tools/make_charts.py 01  (ch01.py와 함께 실행됨)

make_figures.py 의 Svg 클래스를 쓴다. 비스듬한 화살표가 필요해 arrow2() 를 이 파일 안에 따로 둔다.
"""
import math

import make_figures as mf
from make_figures import K100, K70, K40, K15, WHITE


def arrow2(s, x1, y1, x2, y2, sw=1.4, stroke=K100, dash=None):
    """(x1, y1)에서 (x2, y2)로 가는 화살표. 끝에 삼각형 머리."""
    a = math.atan2(y2 - y1, x2 - x1)
    bx, by = x2 - 8 * math.cos(a), y2 - 8 * math.sin(a)
    s.line(x1, y1, bx, by, stroke=stroke, sw=sw, dash=dash)
    p1 = (x2 - 10 * math.cos(a) + 5 * math.sin(a), y2 - 10 * math.sin(a) - 5 * math.cos(a))
    p2 = (x2 - 10 * math.cos(a) - 5 * math.sin(a), y2 - 10 * math.sin(a) + 5 * math.cos(a))
    s.add(f'<polygon points="{x2:.1f},{y2:.1f} {p1[0]:.1f},{p1[1]:.1f} {p2[0]:.1f},{p2[1]:.1f}" fill="{stroke}"/>')


def pair(s, a, b, off, la, lb, la_pos, lb_pos):
    """a, b 두 점 사이에 반대 방향 화살표 두 개(off만큼 옆으로 띄움)와 이름."""
    (x1, y1), (x2, y2) = a, b
    ang = math.atan2(y2 - y1, x2 - x1)
    nx, ny = -math.sin(ang) * off, math.cos(ang) * off
    arrow2(s, x1 + nx, y1 + ny, x2 + nx, y2 + ny)
    arrow2(s, x2 - nx, y2 - ny, x1 - nx, y1 - ny, stroke=K70, dash="5 3")
    s.text(*la_pos, la, 12.5, "normal", "middle")
    s.text(*lb_pos, lb, 12.5, "normal", "middle", K70)


def circular_flow():
    s = mf.Svg(640, 430, "네 주체 사이 돈의 흐름",
               "가계, 기업, 정부, 해외 네 주체가 소비, 임금, 세금, 복지, 수출과 수입 대금으로 돈을 주고받는 그림")
    boxes = {"정부": (255, 25), "가계": (25, 185), "기업": (485, 185), "해외": (255, 345)}
    subs = {"정부": "세금을 거두고 나라 살림", "가계": "일하고 쓰고 모으는 집",
            "기업": "만들고 팔고 고용", "해외": "다른 나라의 집과 회사"}
    w, h = 130, 60
    for k, (x, y) in boxes.items():
        fill = K15 if k == "가계" else WHITE
        s.rect(x, y, w, h, fill=fill, stroke=K100, sw=1.6, rx=8)
        s.text(x + w / 2, y + 27, k, 16, "bold", "middle")
        s.text(x + w / 2, y + 47, subs[k], 11.5, "normal", "middle", K70)
    # 가계 <-> 기업 (가로)
    arrow2(s, 160, 203, 480, 203)
    s.text(320, 195, "소비 지출(물건값, 서비스값)", 12.5, "normal", "middle")
    arrow2(s, 480, 230, 160, 230, stroke=K70, dash="5 3")
    s.text(320, 250, "임금, 이자, 배당", 12.5, "normal", "middle", K70)
    # 가계 <-> 정부
    pair(s, (115, 180), (250, 75), 9, "세금", "복지, 지원금", (222, 152), (145, 110))
    # 기업 <-> 정부
    pair(s, (525, 180), (390, 75), -9, "세금", "정부 구매", (418, 152), (495, 110))
    # 기업 <-> 해외
    pair(s, (525, 250), (390, 355), 9, "수입 대금", "수출 대금", (412, 290), (540, 322))
    # 가계 <-> 해외
    arrow2(s, 115, 250, 250, 355)
    s.text(118, 312, "해외 직구, 여행", 12.5, "normal", "middle")
    s.text(320, 425, "실선: 가계나 기업이 내는 돈     점선: 가계나 기업이 받는 돈", 11, "normal", "middle", K70)
    s.save("ch01-circular-flow.svg")


def paycheck():
    s = mf.Svg(640, 400, "현우의 월급이 가는 곳",
               "세전 월급 405만 원에서 세금과 4대 보험 65만 원이 빠지고 실수령 340만 원이 생활비, 대출 이자, 저축, 기타로 나뉘는 그림")
    k = 0.75
    top = 45
    s.text(65, 30, "회사에서", 12.5, "bold", "middle")
    s.text(225, 30, "공제 뒤", 12.5, "bold", "middle")
    s.text(385, 30, "쓰는 곳", 12.5, "bold", "middle")
    # 1열
    h1 = 405 * k
    s.rect(30, top, 70, h1, fill=K40, stroke=K100, sw=1.2)
    s.text(65, top + h1 / 2 - 8, "세전", 13, "bold", "middle", WHITE)
    s.text(65, top + h1 / 2 + 12, "405", 13, "bold", "middle", WHITE)
    # 2열
    ht, hn = 65 * k, 340 * k
    y_tax, y_net = top, top + ht + 8
    s.rect(190, y_tax, 70, ht, fill=WHITE, stroke=K100, sw=1.2, dash="4 3")
    s.text(225, y_tax + ht / 2 + 5, "공제 65", 12, "normal", "middle")
    s.rect(190, y_net, 70, hn, fill=K15, stroke=K100, sw=1.2)
    s.text(225, y_net + hn / 2 - 8, "실수령", 13, "bold", "middle")
    s.text(225, y_net + hn / 2 + 12, "340", 13, "bold", "middle")
    # 1열 -> 2열 띠
    s.path(f"M100,{top} L190,{y_tax} L190,{y_tax + ht} L100,{top + ht} Z", stroke=None, fill=K15)
    s.path(f"M100,{top + ht} L190,{y_net} L190,{y_net + hn} L100,{top + h1} Z", stroke=None, fill=K15)
    s.text(270, y_tax + ht / 2 + 5, "세금과 4대 보험 → 정부", 12.5, "normal", "start")
    # 3열
    items = [("생활비 150", "→ 기업(가게, 식당, 회사)"), ("대출 이자 30", "→ 은행"),
             ("저축 120", "→ 은행 → 돈이 필요한 기업과 가계"), ("기타 40", "→ 통신, 보험, 경조사")]
    vals = [150, 30, 120, 40]
    y, src = y_net, y_net
    for (name, dest), v in zip(items, vals):
        hh = v * k
        s.path(f"M260,{src} L350,{y} L350,{y + hh} L260,{src + hh} Z", stroke=None, fill=K15)
        s.rect(350, y, 70, hh, fill=WHITE, stroke=K100, sw=1.2)
        if hh >= 30:
            s.text(430, y + hh / 2 - 3, name, 12.5, "bold", "start")
            s.text(430, y + hh / 2 + 14, dest, 11.5, "normal", "start", K70)
        else:
            s.text(430, y + hh / 2 + 4, f"{name}  {dest}", 12, "normal", "start")
        y += hh + 4
        src += hh
    s.text(30, 392, "단위: 만 원, 한 달. 모두 가상의 숫자", 11, "normal", "start", K70)
    s.save("ch01-paycheck.svg")


def three_ways():
    s = mf.Svg(640, 250, "같은 지수에서 나오는 세 숫자",
               "2025년 11월 117.20, 2026년 10월 120.73, 2026년 11월 120.40 세 칸과 전월 대비, 전년 동월 대비 화살표")
    w, h, y = 150, 66, 110
    cols = [(40, "2025년 11월", "117.20", WHITE), (290, "2026년 10월", "120.73", WHITE),
            (450, "2026년 11월", "120.40", K15)]
    for x, m, v, fill in cols:
        s.rect(x, y, w, h, fill=fill, stroke=K100, sw=1.5, rx=8)
        s.text(x + w / 2, y + 26, m, 13, "normal", "middle", K70)
        s.text(x + w / 2, y + 52, v, 19, "bold", "middle")
    s.text(240, y + 40, "⋯ 열한 달 ⋯", 12, "normal", "middle", K70)
    # 전월 대비
    s.path(f"M365,{y + h + 4} Q365,{y + h + 22} 400,{y + h + 22} L447,{y + h + 22}", sw=1.4)
    s.add(f'<polygon points="455,{y + h + 22} 446,{y + h + 17} 446,{y + h + 27}" fill="{K100}"/>')
    s.text(380, y + h + 46, "전월 대비 −0.3%", 13, "bold", "middle")
    # 전년 동월 대비 (위쪽 호)
    s.path(f"M115,{y - 4} Q115,40 320,40 Q525,40 525,{y - 12}", sw=1.4, dash="6 4")
    s.add(f'<polygon points="525,{y - 3} 520,{y - 14} 530,{y - 14}" fill="{K100}"/>')
    s.text(320, 32, "전년 동월 대비 +2.7%", 13, "bold", "middle")
    s.text(525, y + h + 46, "수준 120.40", 13, "bold", "middle")
    s.text(320, 244, "소비자물가지수, 2020년=100", 11, "normal", "middle", K70)
    s.save("ch01-three-ways.svg")


def anatomy():
    s = mf.Svg(640, 330, "그래프에서 먼저 볼 다섯 곳",
               "그래프의 제목, 단위, 세로축 시작점, 가로축 기간, 자료 줄에 번호를 붙인 그림")
    # 가짜 그래프 틀
    x0, y0, x1, y1 = 95, 70, 390, 260
    s.text(40, 32, "원/달러 환율", 15, "bold", "start")
    s.text(40, 56, "(원, 월평균)", 11.5, "normal", "start", K70)
    s.line(x0, y0, x0, y1, stroke=K70, sw=1)
    s.line(x0, y1, x1, y1, stroke=K70, sw=1)
    for i, lab in enumerate(["1,500", "1,400", "1,300"]):
        yy = y0 + 20 + i * 80
        s.line(x0, yy, x1, yy, stroke=K15, sw=0.8)
        s.text(x0 - 6, yy + 4, lab, 11, "normal", "end", K70)
    for i, lab in enumerate(["2025.7", "2026.1", "2026.7"]):
        xx = x0 + 10 + i * 140
        s.text(xx, y1 + 18, lab, 11, "normal", "middle", K70)
    pts = [(100, 210), (110, 200), (140, 185), (170, 160), (200, 150), (230, 152), (260, 130), (290, 110),
           (320, 125), (345, 190), (370, 225)]
    s.path("M" + " L".join(f"{a},{b}" for a, b in pts), sw=2)
    s.text(40, y1 + 46, "자료: 한국은행 ECOS", 11, "normal", "start", K70)
    # 번호 동그라미
    marks = [(22, 27, "1"), (130, 52, "2"), (32, y1 + 4, "3"), (x1 + 2, y1 + 34, "4"), (180, y1 + 42, "5")]
    for cx, cy, n in marks:
        s.circle(cx, cy, 10, fill=K100)
        s.text(cx, cy + 4.5, n, 12, "bold", "middle", WHITE)
    notes = [("1", "제목: 무엇을 쟀나"), ("2", "단위: %, 원, 지수, %p 중 무엇인가"),
             ("3", "세로축: 0에서 시작하나, 잘렸나"), ("4", "가로축: 기간과 주기(월, 분기)"),
             ("5", "자료 줄: 누가 만든 숫자인가")]
    for i, (n, t) in enumerate(notes):
        yy = 70 + i * 44
        s.circle(430, yy, 10, fill=K100)
        s.text(430, yy + 4.5, n, 12, "bold", "middle", WHITE)
        s.text(448, yy + 5, t, 12.5, "normal", "start")
    s.save("ch01-anatomy.svg")


def main():
    circular_flow()
    paycheck()
    three_ways()
    anatomy()
