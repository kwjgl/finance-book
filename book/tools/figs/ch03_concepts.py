"""3장 물가: 개념도(SVG). 실행: python3 book/tools/make_charts.py 03

make_figures.py의 Svg 클래스를 씁니다(make_figures.py 자체는 고치지 않습니다).
흑백 규칙: 검정 100/70/40/15 %와 흰색만 쓰고, 글자는 검정이나 검정 70 %로만 씁니다. 글자 크기는 11 이상입니다.
"""
import os
import sys

sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import make_figures as mf  # noqa: E402

K100, K70, K40, K15, WHITE = mf.K100, mf.K70, mf.K40, mf.K15, mf.WHITE


def box(s, x, y, w, h, title, sub=None, fill=WHITE, dash=None, sw=1.4, tsize=14, ssize=12):
    s.rect(x, y, w, h, fill=fill, stroke=K100, sw=sw, rx=8, dash=dash)
    if sub:
        s.text(x + w / 2, y + h / 2 - 4, title, tsize, "bold", "middle")
        if isinstance(sub, str):
            sub = [sub]
        for i, line in enumerate(sub):
            s.text(x + w / 2, y + h / 2 + 16 + i * 16, line, ssize, "normal", "middle", K70)
    else:
        s.text(x + w / 2, y + h / 2 + 5, title, tsize, "bold", "middle")


def down_arrow(s, x, y1, y2, sw=1.6):
    s.line(x, y1, x, y2 - 7, sw=sw)
    s.add(f'<polygon points="{x},{y2} {x - 5},{y2 - 9} {x + 5},{y2 - 9}" fill="{K100}"/>')


# 1. 소비자물가지수를 만드는 네 단계
def cpi_steps():
    s = mf.Svg(640, 150, "소비자물가지수를 만드는 네 단계",
               "대표품목을 고르고, 매달 가격을 조사하고, 지출 비중으로 가중치를 곱한 뒤, 기준연도를 100으로 놓고 비교합니다")
    steps = [("① 품목 고르기", ["가계가 많이 사는", "대표품목 458개"]),
             ("② 가격 조사", ["매달 같은 품목을", "전국에서 조사"]),
             ("③ 가중치 곱하기", ["많이 쓰는 품목에", "큰 무게"]),
             ("④ 기준과 비교", ["기준연도 평균을", "100으로 놓기"])]
    w, h, gap, y = 128, 104, 30, 22
    x0 = (640 - (4 * w + 3 * gap)) / 2
    for i, (t, sub) in enumerate(steps):
        x = x0 + i * (w + gap)
        box(s, x, y, w, h, t, sub, fill=K15 if i == 2 else WHITE, tsize=13.5, ssize=12)
        if i < 3:
            s.arrow(x + w + 4, y + h / 2, x + w + gap - 4)
    s.save("ch03-cpi-steps.svg")


# 2. 국제유가와 곡물값이 장바구니에 오는 길
def oil_path():
    s = mf.Svg(640, 290, "국제 원자재 가격이 장바구니에 오는 길",
               "국제 원유와 곡물 가격에 환율이 곱해져 수입 가격이 되고, 세금과 가공, 유통을 거쳐 소비자 가격이 됩니다")
    # 윗줄: 원유
    s.text(20, 26, "원유", 13, "bold")
    top = [("국제 유가", "달러 가격"), ("× 환율", "원화로 바뀜"), ("정유, 유통", "공급 가격"), ("+ 세금", "유류세 등"),
           ("주유소 값", "휘발유, 경유")]
    w, h, gap, y = 104, 62, 18, 38
    x0 = 20
    for i, (t, sub) in enumerate(top):
        x = x0 + i * (w + gap)
        box(s, x, y, w, h, t, sub, fill=K15 if i == 4 else WHITE, tsize=13, ssize=11.5)
        if i < 4:
            s.arrow(x + w + 2, y + h / 2, x + w + gap - 2)
    s.text(x0 + 4 * (w + gap) + w / 2, y + h + 18, "보통 한두 달 안에", 11.5, "normal", "middle", K70)
    # 아랫줄: 곡물
    s.text(20, 176, "곡물", 13, "bold")
    bot = [("국제 곡물값", "밀, 옥수수, 콩"), ("× 환율", "원화로 바뀜"), ("재고 소진", "새로 사는 원료"),
           ("가공, 유통", "밀가루, 사료"), ("가공식품 값", "빵, 라면, 고기")]
    y2 = 188
    for i, (t, sub) in enumerate(bot):
        x = x0 + i * (w + gap)
        box(s, x, y2, w, h, t, sub, fill=K15 if i == 4 else WHITE, tsize=13, ssize=11.5)
        if i < 4:
            s.arrow(x + w + 2, y2 + h / 2, x + w + gap - 2)
    s.text(x0 + 4 * (w + gap) + w / 2, y2 + h + 18, "반년에서 1년 뒤", 11.5, "normal", "middle", K70)
    # 옆길: 물류비
    xm = x0 + 2 * (w + gap) + w / 2
    xt = x0 + 3 * (w + gap) + w / 2
    s.path(f"M{xm},{y + h} L{xm},{(y + h + y2) / 2} L{xt},{(y + h + y2) / 2} L{xt},{y2 - 9}", sw=1.2, dash="5 4")
    s.add(f'<polygon points="{xt},{y2 - 1} {xt - 5},{y2 - 10} {xt + 5},{y2 - 10}" fill="{K100}"/>')
    s.text(xm + 8, (y + h + y2) / 2 - 6, "운송비, 포장재값", 11.5, "normal", "start", K70)
    s.save("ch03-oil-path.svg")


# 3. 인플레이션, 디플레이션, 스태그플레이션
def three_flations():
    s = mf.Svg(640, 250, "물가와 경기의 세 가지 조합",
               "인플레이션은 물가가 오르는 것, 디플레이션은 물가가 계속 내리는 것, 스태그플레이션은 경기가 나쁜데 물가가 오르는 것입니다")
    panels = [("인플레이션", "물가가 꾸준히 오름", "M10,110 C60,100 110,70 170,40", "M10,90 C60,85 110,80 170,72"),
              ("디플레이션", "물가가 계속 내림", "M10,60 C60,70 110,95 170,115", "M10,70 C60,80 110,95 170,105"),
              ("스태그플레이션", "경기는 나쁜데 물가는 오름", "M10,110 C60,95 110,60 170,35", "M10,50 C60,62 110,90 170,112")]
    pw, gap, top = 190, 15, 26
    x0 = (640 - (3 * pw + 2 * gap)) / 2
    for i, (name, sub, price, econ) in enumerate(panels):
        x = x0 + i * (pw + gap)
        s.rect(x, top, pw, 160, fill=WHITE, stroke=K40, sw=1.0, rx=8)
        s.text(x + pw / 2, top + 22, name, 14, "bold", "middle")
        g = f'<g transform="translate({x + 10},{top + 30})">'
        s.add(g)
        s.line(10, 125, 172, 125, stroke=K70, sw=0.8)
        s.path(price, stroke=K100, sw=2.2)
        s.path(econ, stroke=K70, sw=1.6, dash="6 4")
        s.add("</g>")
        s.text(x + pw / 2, top + 186, sub, 12, "normal", "middle", K100)
    # 아래 이름표
    ly = 236
    s.line(170, ly - 4, 200, ly - 4, stroke=K100, sw=2.2)
    s.text(206, ly, "물가", 12, "normal", "start")
    s.line(270, ly - 4, 300, ly - 4, stroke=K70, sw=1.6, dash="6 4")
    s.text(306, ly, "경기(생산과 일자리)", 12, "normal", "start")
    s.save("ch03-three-flations.svg")


# 4. 기준금리가 물가를 누르는 길
def rate_path():
    s = mf.Svg(640, 300, "금리 인상이 물가를 누르는 길",
               "기준금리를 올리면 대출 이자와 예금 이자가 오르고, 쓰는 돈이 줄어 수요가 줄고, 물가 오름세가 느려집니다")
    box(s, 225, 14, 190, 52, "기준금리 인상", None, fill=K15, tsize=14)
    left = [("대출 이자 오름", "갚을 돈이 늘어남"), ("예금 이자 오름", "쓰기보다 모으기"), ("원화 가치 버팀", "수입 물가 덜 오름")]
    w, h, gap, y = 180, 62, 25, 104
    x0 = (640 - (3 * w + 2 * gap)) / 2
    for i, (t, sub) in enumerate(left):
        x = x0 + i * (w + gap)
        box(s, x, y, w, h, t, sub, tsize=13, ssize=11.5, dash="6 4" if i == 2 else None)
        s.path(f"M320,66 L{x + w / 2},{y - 8}", stroke=K100, sw=1.3)
        s.add(f'<circle cx="{x + w / 2}" cy="{y - 4}" r="3.5" fill="{K100}"/>')
    box(s, 160, 196, 320, 44, "물건과 서비스를 사려는 돈이 줄어듦", None, tsize=13)
    for i in range(3):
        x = x0 + i * (w + gap) + w / 2
        s.line(x, y + h, x, 186, stroke=K70, sw=1.0)
    s.line(x0 + w / 2, 186, x0 + 2 * (w + gap) + w / 2, 186, stroke=K70, sw=1.0)
    down_arrow(s, 320, 186, 195)
    down_arrow(s, 320, 240, 262)
    s.text(320, 284, "물가 오름세가 느려짐 (효과가 나타나기까지 시간이 걸림)", 13, "bold", "middle")
    s.save("ch03-rate-path.svg")


def main():
    cpi_steps()
    oil_path()
    three_flations()
    rate_path()


if __name__ == "__main__":
    main()
