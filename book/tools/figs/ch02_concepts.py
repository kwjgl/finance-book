#!/usr/bin/env python3
"""2장 "금리: 돈의 가격" 개념도. 실행: python3 book/tools/make_charts.py 02
make_figures.py 의 Svg 클래스를 쓴다(make_figures.py 는 고치지 않는다). 결과는 book/figures/ch02-*.svg.
"""
import make_figures as mf
from make_figures import K100, K70, K40, K15, WHITE

W = 640


def down_arrow(s, x, y1, y2, sw=1.6, stroke=K100):
    s.line(x, y1, x, y2 - 7, stroke=stroke, sw=sw)
    s.add(f'<polygon points="{x},{y2} {x - 5},{y2 - 9} {x + 5},{y2 - 9}" fill="{stroke}"/>')


def left_arrow(s, x1, y, x2, sw=1.6, stroke=K100):
    """오른쪽에서 왼쪽으로(x1이 시작, x2가 끝, x2 < x1)."""
    s.line(x1, y, x2 + 7, y, stroke=stroke, sw=sw)
    s.add(f'<polygon points="{x2},{y} {x2 + 9},{y - 5} {x2 + 9},{y + 5}" fill="{stroke}"/>')


def box(s, x, y, w, h, title, sub=None, fill=WHITE, dash=None, sw=1.4, size=14):
    s.rect(x, y, w, h, fill=fill, stroke=K100, sw=sw, rx=8, dash=dash)
    if sub:
        s.text(x + w / 2, y + h / 2 - 4, title, size, "bold", "middle")
        for i, line in enumerate(sub.split("\n")):
            s.text(x + w / 2, y + h / 2 + 15 + i * 15, line, 11.5, "normal", "middle", K70)
    else:
        s.text(x + w / 2, y + h / 2 + 5, title, size, "bold", "middle")


# 1. 돈의 가격의 두 얼굴: 기다리는 값과 빌리는 값
def two_faces():
    s = mf.Svg(W, 230, "기다리는 값과 빌리는 값",
               "맡기는 사람은 지금 쓰지 않고 기다린 대가로 예금 이자를 받고, 빌리는 사람은 지금 쓰는 대가로 대출 이자를 냅니다. "
               "은행은 가운데서 두 금리의 차이를 남깁니다.")
    box(s, 20, 60, 170, 92, "맡기는 사람", "지금 100만 원을 쓰지 않고\n1년을 기다림")
    box(s, 235, 60, 170, 92, "은행", "두 금리의 차이로\n비용과 이익을 충당", fill=K15)
    box(s, 450, 60, 170, 92, "빌리는 사람", "지금 100만 원을 쓰고\n1년 뒤에 갚음")
    s.arrow(194, 88, 231)
    s.arrow(409, 88, 446)
    s.text(212, 80, "돈", 11.5, "normal", "middle", K70)
    s.text(427, 80, "돈", 11.5, "normal", "middle", K70)
    left_arrow(s, 446, 128, 409, stroke=K70)
    left_arrow(s, 231, 128, 194, stroke=K70)
    s.text(105, 185, "1년 뒤 103만 원을 받음", 13, "bold", "middle")
    s.text(105, 205, "기다리는 값: 예금 금리 연 3%", 12, "normal", "middle", K70)
    s.text(535, 185, "1년 뒤 105만 원을 갚음", 13, "bold", "middle")
    s.text(535, 205, "빌리는 값: 대출 금리 연 5%", 12, "normal", "middle", K70)
    s.text(320, 185, "차이 2%p", 13, "bold", "middle")
    s.text(320, 205, "예대금리차", 12, "normal", "middle", K70)
    s.text(320, 34, "같은 100만 원, 같은 1년 (숫자는 가상의 예)", 12, "normal", "middle", K70)
    s.save("ch02-two-faces.svg")


# 2. 기준금리가 살림까지 오는 길(통화정책 전달 경로)
def transmission():
    s = mf.Svg(W, 275, "기준금리가 살림까지 오는 길",
               "금융통화위원회가 기준금리를 정하면 하루짜리 콜금리와 CD 같은 단기 시장금리가 먼저 따라 움직이고, "
               "국고채 같은 장기 금리와 은행의 자금조달비용을 거쳐 예금금리와 대출금리가 바뀝니다. "
               "그 뒤 소비, 투자, 집값을 거쳐 몇 분기에 걸쳐 물가에 닿습니다.")
    w, h = 180, 70
    xs = [20, 230, 440]
    row1 = [("기준금리 결정", "금융통화위원회\n연 8회 회의", K15),
            ("단기 시장금리", "콜금리, CD 91일\n며칠 안에 따라감", WHITE),
            ("장기 시장금리", "국고채, 은행채\n앞날 예상이 먼저 반영", WHITE)]
    row2 = [("물가", "몇 분기에서\n1~2년에 걸쳐", WHITE),
            ("소비, 투자, 집값", "이자 부담과\n저축 유인이 바뀜", WHITE),
            ("예금, 대출 금리", "지표금리(COFIX 등)\n+ 가산금리", WHITE)]
    for (t, sub, f), x in zip(row1, xs):
        box(s, x, 40, w, h, t, sub, fill=f)
    for (t, sub, f), x in zip(row2, xs):
        box(s, x, 190, w, h, t, sub, fill=f, dash="6 4" if t == "물가" else None)
    s.arrow(xs[0] + w + 4, 75, xs[1] - 4)
    s.arrow(xs[1] + w + 4, 75, xs[2] - 4)
    down_arrow(s, xs[2] + w / 2, 114, 186)
    left_arrow(s, xs[2] - 4, 225, xs[1] + w + 4)
    left_arrow(s, xs[1] - 4, 225, xs[0] + w + 4)
    s.text(xs[2] + w / 2 - 10, 155, "은행이 돈을 구하는 비용에 반영", 11.5, "normal", "end", K70)
    s.save("ch02-transmission.svg")


# 3. 금리의 세 층(계단)
def three_layers():
    s = mf.Svg(W, 280, "금리의 세 층",
               "맨 아래 1층은 한국은행이 정하는 기준금리, 2층은 금융시장에서 매일 정해지는 시장금리(CD, 국고채, 은행채)와 "
               "이를 모은 COFIX, 3층은 은행이 지표금리에 가산금리를 더하고 우대금리를 빼서 정하는 내 대출금리입니다.")
    base_y = 250
    steps = [
        (30, 190, 60, "1층  기준금리", "한국은행 금융통화위원회가 정함", K15),
        (220, 190, 120, "2층  시장금리", "CD, 국고채, 은행채, COFIX\n시장에서 매일 정해짐", WHITE),
        (410, 200, 180, "3층  내 대출금리", "지표금리 + 가산금리\n- 우대금리\n은행이 사람마다 정함", WHITE),
    ]
    for x, w, h, title, sub, fill in steps:
        y = base_y - h
        s.rect(x, y, w, h, fill=fill, stroke=K100, sw=1.4, rx=4)
        s.text(x + 12, y + 22, title, 14, "bold")
        for i, line in enumerate(sub.split("\n")):
            s.text(x + 12, y + 42 + i * 16, line, 11.5, "normal", "start", K70)
    s.line(20, base_y, 620, base_y, stroke=K100, sw=1.2)
    s.path("M 120 175 Q 200 120 290 118", stroke=K70, sw=1.2, dash="5 4")
    s.add(f'<polygon points="296,118 286,113 286,123" fill="{K70}"/>')
    s.path("M 330 105 Q 400 50 480 58", stroke=K70, sw=1.2, dash="5 4")
    s.add(f'<polygon points="486,58 476,53 476,63" fill="{K70}"/>')
    s.text(150, 120, "영향을 줌", 11.5, "normal", "middle", K70)
    s.text(370, 48, "더하고 뺌", 11.5, "normal", "middle", K70)
    s.save("ch02-three-layers.svg")


# 4. 내 대출금리의 구성(가상의 예)
def loan_build():
    s = mf.Svg(W, 280, "내 대출금리의 구성",
               "가상의 예: 지표금리 3.0%에 가산금리 2.0%를 더하고 우대금리 0.5%를 빼면 최종 대출금리 4.5%가 됩니다.")
    unit = 34   # 1%p 당 높이
    base = 245
    x1, x2, x3, x4, bw = 50, 190, 330, 470, 110

    def bar(x, lo, hi, fill, dash=None):
        s.rect(x, base - hi * unit, bw, (hi - lo) * unit, fill=fill, stroke=K100, sw=1.2, dash=dash)

    bar(x1, 0, 3.0, K15)
    s.text(x1 + bw / 2, base - 1.5 * unit + 5, "3.0%", 14, "bold", "middle")
    bar(x2, 3.0, 5.0, K40)
    s.text(x2 + bw / 2, base - 4.0 * unit + 5, "+2.0%p", 14, "bold", "middle")
    bar(x3, 4.5, 5.0, WHITE, dash="5 4")
    s.text(x3 + bw / 2, base - 4.75 * unit + 5, "-0.5%p", 13, "bold", "middle")
    bar(x4, 0, 4.5, K70)
    s.text(x4 + bw / 2, base - 2.25 * unit + 5, "4.5%", 15, "bold", "middle", WHITE)
    for xa, xb, lv in ((x1, x2, 3.0), (x2, x3, 5.0), (x3, x4, 4.5)):
        s.line(xa + bw, base - lv * unit, xb, base - lv * unit, stroke=K40, sw=0.8, dash="3 3")
    s.line(30, base, 610, base, stroke=K100, sw=1.2)
    labels = [(x1, "지표금리", "COFIX, 금융채 등"), (x2, "가산금리", "위험, 비용, 이익"),
              (x3, "우대금리", "급여이체 등 조건"), (x4, "최종 대출금리", "내가 내는 금리")]
    for x, t, sub in labels:
        s.text(x + bw / 2, 22, t, 13, "bold", "middle")
        s.text(x + bw / 2, 39, sub, 11, "normal", "middle", K70)
    s.text(610, 270, "숫자는 가상의 예", 11, "normal", "end", K70)
    s.save("ch02-loan-build.svg")


# 5. 채권값과 금리의 시소
def seesaw():
    s = mf.Svg(W, 270, "채권값과 금리의 시소",
               "시장금리가 오르면 이미 나와 있는 낮은 이자의 채권은 인기가 떨어져 값이 내려가고, "
               "시장금리가 내리면 값이 올라갑니다. 시소의 받침점은 채권에 정해진 이자입니다.")
    cx, cy = 320, 150
    s.text(cx, 24, "만기 3년, 해마다 300원(연 3%) 이자를 주는 액면 1만 원 채권", 12, "normal", "middle", K70)
    s.add('<g transform="translate(0,30)">')
    # 받침
    s.add(f'<polygon points="{cx},{cy} {cx - 30},{cy + 55} {cx + 30},{cy + 55}" fill="{K15}" stroke="{K100}" stroke-width="1.4"/>')
    s.line(150, cy + 55, 490, cy + 55, stroke=K100, sw=1.2)
    # 기울어진 판: 왼쪽(금리)이 올라가고 오른쪽(채권값)이 내려감
    lx, ly, rx, ry = 110, 95, 530, 205
    s.line(lx, ly, rx, ry, stroke=K100, sw=4)
    # 왼쪽 무게: 금리
    s.rect(lx - 5, ly - 62, 120, 50, fill=WHITE, stroke=K100, sw=1.4, rx=6)
    s.text(lx + 55, ly - 42, "시장금리", 14, "bold", "middle")
    s.text(lx + 55, ly - 23, "연 3% → 4%", 12, "normal", "middle", K70)
    s.add(f'<polygon points="{lx + 140},{ly - 55} {lx + 132},{ly - 40} {lx + 148},{ly - 40}" fill="{K100}"/>')
    s.line(lx + 140, ly - 40, lx + 140, ly - 18, stroke=K100, sw=1.6)
    # 오른쪽 무게: 채권값
    s.rect(rx - 120, ry - 75, 125, 50, fill=K15, stroke=K100, sw=1.4, rx=6)
    s.text(rx - 57, ry - 55, "채권값", 14, "bold", "middle")
    s.text(rx - 57, ry - 36, "1만 원 → 9,722원", 12, "normal", "middle", K70)
    s.line(rx + 22, ry - 72, rx + 22, ry - 45, stroke=K100, sw=1.6)
    s.add(f'<polygon points="{rx + 22},{ry - 37} {rx + 14},{ry - 52} {rx + 30},{ry - 52}" fill="{K100}"/>')
    s.add("</g>")
    s.save("ch02-seesaw.svg")


def main():
    two_faces()
    transmission()
    three_layers()
    loan_build()
    seesaw()


if __name__ == "__main__":
    main()
