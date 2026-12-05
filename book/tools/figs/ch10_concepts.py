#!/usr/bin/env python3
"""10장 "집, 그리고 우리 집 계획" 개념도. 실행: python3 book/tools/make_charts.py 10
make_figures.py 의 Svg 클래스를 쓴다(make_figures.py 는 고치지 않는다). 결과는 book/figures/ch10-*.svg.
그림 속 살림 숫자는 모두 가상이다(WRITING_GUIDE.md 등장인물 설정).
"""
import make_figures as mf
from make_figures import K100, K70, K40, K15, WHITE

W = 640


def down_arrow(s, x, y1, y2, sw=1.6, stroke=K100):
    s.line(x, y1, x, y2 - 7, stroke=stroke, sw=sw)
    s.add(f'<polygon points="{x},{y2} {x - 5},{y2 - 9} {x + 5},{y2 - 9}" fill="{stroke}"/>')


def up_arrow(s, x, y1, y2, sw=1.6, stroke=K100):
    """아래(y1)에서 위(y2)로."""
    s.line(x, y1, x, y2 + 7, stroke=stroke, sw=sw)
    s.add(f'<polygon points="{x},{y2} {x - 5},{y2 + 9} {x + 5},{y2 + 9}" fill="{stroke}"/>')


def left_arrow(s, x1, y, x2, sw=1.6, stroke=K100):
    s.line(x1, y, x2 + 7, y, stroke=stroke, sw=sw)
    s.add(f'<polygon points="{x2},{y} {x2 + 9},{y - 5} {x2 + 9},{y + 5}" fill="{stroke}"/>')


def box(s, x, y, w, h, title, sub=None, fill=WHITE, dash=None, sw=1.4, size=14, sub_size=11.5):
    s.rect(x, y, w, h, fill=fill, stroke=K100, sw=sw, rx=8, dash=dash)
    if sub:
        lines = sub.split("\n")
        top = y + h / 2 - (len(lines) * 15) / 2 - 2
        s.text(x + w / 2, top + 4, title, size, "bold", "middle")
        for i, line in enumerate(lines):
            s.text(x + w / 2, top + 22 + i * 15, line, sub_size, "normal", "middle", K70)
    else:
        s.text(x + w / 2, y + h / 2 + 5, title, size, "bold", "middle")


# 1. 집값을 움직이는 네 가지 힘
def four_forces():
    s = mf.Svg(W, 330, "집값을 움직이는 네 가지 힘",
               "가운데 집값 칸을 금리, 공급, 인구, 정책 네 칸이 둘러싸고 화살표로 이어집니다. "
               "금리는 빌리는 값, 공급은 인허가에서 입주까지 몇 년의 시차, 인구는 사람 수와 가구 수, "
               "정책은 대출 규제와 세금과 공급 계획입니다. 아래 점선 칸은 네 힘을 크게 만들거나 작게 만드는 기대와 심리입니다.")
    cw, ch = 170, 70
    cx, cy = (W - cw) / 2, 115
    box(s, cx, cy, cw, ch, "집값", "사고팔리는 값\n(전셋값과 함께 움직임)", fill=K15, size=16)
    bw, bh = 185, 78
    items = [
        (20, 20, "금리", "빌리는 값(2장)\n오르면 같은 월급으로\n빌릴 수 있는 돈이 줄어듦"),
        (435, 20, "공급", "새로 짓는 집의 양\n인허가에서 입주까지\n몇 년이 걸림"),
        (20, 200, "인구", "집을 찾는 사람 수\n가구 수, 일하는 나이의\n인구, 지역 이동"),
        (435, 200, "정책", "정부가 바꾸는 규칙\n대출 규제, 세금,\n공급 계획"),
    ]
    for x, y, t, sub in items:
        box(s, x, y, bw, bh, t, sub)
    # 네 칸에서 가운데로
    s.line(20 + bw, 20 + bh / 2, cx - 4, cy + 18, stroke=K100, sw=1.4)
    s.add(f'<polygon points="{cx},{cy + 20} {cx - 11},{cy + 11} {cx - 8},{cy + 22}" fill="{K100}"/>')
    s.line(435, 20 + bh / 2, cx + cw + 4, cy + 18, stroke=K100, sw=1.4)
    s.add(f'<polygon points="{cx + cw},{cy + 20} {cx + cw + 11},{cy + 11} {cx + cw + 8},{cy + 22}" fill="{K100}"/>')
    s.line(20 + bw, 200 + bh / 2, cx - 4, cy + ch - 18, stroke=K100, sw=1.4)
    s.add(f'<polygon points="{cx},{cy + ch - 20} {cx - 11},{cy + ch - 11} {cx - 8},{cy + ch - 22}" fill="{K100}"/>')
    s.line(435, 200 + bh / 2, cx + cw + 4, cy + ch - 18, stroke=K100, sw=1.4)
    s.add(f'<polygon points="{cx + cw},{cy + ch - 20} {cx + cw + 11},{cy + ch - 11} {cx + cw + 8},{cy + ch - 22}" fill="{K100}"/>')
    # 기대와 심리
    box(s, cx - 15, 228, cw + 30, 50, "기대와 심리(6장)", "네 힘을 키우거나 줄임", dash="6 4", size=13)
    up_arrow(s, cx + cw / 2, 228, cy + ch + 4, stroke=K70, sw=1.2)
    s.text(W / 2, 315, "화살표 굵기는 같지만, 시기마다 어느 힘이 더 컸는지는 달랐습니다", 11.5, "normal", "middle", K70)
    s.save("ch10-four-forces.svg")


# 2. 우리 집 재무상태표(가상의 숫자)
def balance_sheet():
    s = mf.Svg(W, 400, "우리 집 재무상태표",
               "현우와 수아의 재무상태표(가상). 왼쪽 자산은 전세보증금 3억 원, 예금과 적금 4천만 원, 축의금 2천만 원, "
               "퇴직연금 3,300만 원, 입출금 통장 300만 원으로 합계 3억 9,600만 원입니다. "
               "오른쪽 부채는 전세자금대출 1억 8천만 원과 다음 달 카드 대금 150만 원으로 합계 1억 8,150만 원이고, "
               "그 아래 순자산은 2억 1,450만 원입니다. 높이는 금액에 대략 비례합니다.")
    top, bottom = 58, 360
    total = 39600
    scale = (bottom - top) / total
    lx, rx, bw = 40, 340, 260
    s.text(lx + bw / 2, 30, "자산: 가진 것", 15, "bold", "middle")
    s.text(rx + bw / 2, 30, "부채와 순자산: 갚을 것과 내 몫", 15, "bold", "middle")
    s.text(lx + bw / 2, 48, "3억 9,600만 원", 12, "normal", "middle", K70)
    s.text(rx + bw / 2, 48, "3억 9,600만 원", 12, "normal", "middle", K70)
    assets = [("전세보증금", 30000, "3억 원", WHITE), ("예금과 적금", 4000, "4,000만 원", WHITE),
              ("퇴직연금", 3300, "3,300만 원(바로 못 꺼냄)", WHITE), ("축의금", 2000, "2,000만 원", WHITE),
              ("입출금 통장", 300, "300만 원", WHITE)]
    def heights(vals, big):
        """작은 칸은 26 이상으로 넓히고, 넓힌 만큼 가장 큰 칸(big)에서 뺀다."""
        hs = [max(v * scale, 26) for v in vals]
        hs[big] -= sum(hs) - (bottom - top)
        return hs

    y = top
    for (name, v, lab, fill), h in zip(assets, heights([a[1] for a in assets], 0)):
        s.rect(lx, y, bw, h, fill=fill, stroke=K100, sw=1.2)
        s.text(lx + 12, y + h / 2 + 5, name, 13, "bold")
        s.text(lx + bw - 12, y + h / 2 + 5, lab, 12, "normal", "end", K70)
        y += h
    liab = [("전세자금대출", 18000, "1억 8,000만 원", WHITE), ("카드 대금", 150, "150만 원", WHITE),
            ("순자산", 21450, "2억 1,450만 원", K15)]
    y = top
    for (name, v, lab, fill), h in zip(liab, heights([a[1] for a in liab], 0)):
        s.rect(rx, y, bw, h, fill=fill, stroke=K100, sw=1.2 if name != "순자산" else 1.8)
        s.text(rx + 12, y + h / 2 + 5, name, 13, "bold")
        s.text(rx + bw - 12, y + h / 2 + 5, lab, 12, "normal", "end", K70)
        y += h
    s.text(lx + 12, bottom + 22, "높이는 금액에 대략 비례(작은 칸은 넓혀 그림)", 11.5, "normal", "start", K70)
    s.text(rx + 12, bottom + 22, "순자산 = 자산 - 부채", 11.5, "bold", "start")
    s.text(W - 20, 392, "숫자는 가상의 예", 11, "normal", "end", K70)
    s.save("ch10-balance-sheet.svg")


# 3. 통장 세 개: 생활비, 비상금, 모으는 돈
def three_accounts():
    s = mf.Svg(W, 270, "통장 세 개",
               "두 사람의 월급 660만 원이 생활비 통장으로 들어가 한 달 지출 330만 원을 쓰고, 남는 330만 원은 비상금 통장을 먼저 채운 뒤 "
               "모으는 돈 통장으로 갑니다. 비상금 목표는 필수 지출 220만 원의 6개월 치인 1,320만 원입니다(가상의 숫자).")
    box(s, 20, 105, 130, 70, "월급", "둘이 합쳐\n월 660만 원", fill=K15)
    box(s, 190, 105, 130, 70, "생활비 통장", "한 달 지출\n330만 원")
    box(s, 360, 30, 260, 92, "① 비상금 통장", "필수 지출 220만 원 × 6개월\n= 1,320만 원을 채울 때까지\n언제든 꺼낼 수 있는 곳에", fill=WHITE, sw=2.0)
    box(s, 360, 160, 260, 92, "② 모으는 돈", "비상금이 다 차면 이쪽으로\n전세 보증금, 집, 노후처럼\n쓸 때가 정해진 돈", dash="6 4")
    s.arrow(154, 140, 186)
    s.path("M 324 128 L 340 128 L 340 76 L 352 76", sw=1.6)
    s.add(f'<polygon points="358,76 349,71 349,81" fill="{K100}"/>')
    s.path("M 340 128 L 340 206 L 352 206", sw=1.6, dash="5 4")
    s.add(f'<polygon points="358,206 349,201 349,211" fill="{K100}"/>')
    s.text(255, 200, "남는 돈 330만 원은 오른쪽으로", 11.5, "normal", "middle", K70)
    s.text(490, 145, "먼저 ①을 채우고, 그다음 ②", 11.5, "normal", "middle", K70)
    s.save("ch10-three-accounts.svg")


# 4. '만약에' 시나리오 네 칸
def what_if():
    s = mf.Svg(W, 470, "'만약에' 시나리오 네 가지",
               "네 칸 표. 금리 급등: 전세자금대출 금리가 연 4%에서 6%로 오르면 월 이자 60만 원이 90만 원으로 늘어납니다. "
               "실직: 한 사람의 소득이 끊기면 월 소득 660만 원이 340만 원 또는 320만 원으로 줄고, 필수 지출 220만 원은 낼 수 있습니다. "
               "물가 급등: 물가를 따라 움직이는 지출 250만 원이 1년에 6% 오르면 월 15만 원이 늘어납니다. "
               "환율 급등: 원/달러 환율이 1,200원에서 1,400원으로 오르면 달러로 사는 물건값이 약 17% 오릅니다. "
               "칸마다 아래에 미리 해 둘 일을 적었습니다.")
    cw, chh = 300, 205
    cells = [
        (15, 15, "금리 급등", "전세자금대출 연 4% → 6%",
         ["월 이자 60만 원 → 90만 원", "한 달 30만 원 더 냄"],
         ["금리 +2%p를 견디는 상환액인지", "미리 계산해 두기"]),
        (325, 15, "실직", "한 사람의 소득이 끊김",
         ["월 소득 660만 원 → 340만 원(또는 320만 원)", "필수 지출 220만 원은 낼 수 있음"],
         ["비상금 6개월 치 채우기", "고용보험과 실업급여 조건 알아 두기"]),
        (15, 245, "물가 급등", "물가상승률 연 6%",
         ["물가 따라 움직이는 지출 250만 원", "1년 뒤 한 달 15만 원 더 듦"],
         ["선택 지출 목록을 미리 정하기", "고정비(통신, 보험) 다시 보기"]),
        (325, 245, "환율 급등", "원/달러 1,200원 → 1,400원",
         ["달러로 사는 물건값 약 17% 오름", "직구, 해외여행, 수입 물가로 번짐"],
         ["달러로 낼 큰돈은 일정을 미리 보기", "물가 칸과 함께 대비"]),
    ]
    for x, y, title, shock, effect, prep in cells:
        s.rect(x, y, cw, chh, fill=WHITE, stroke=K100, sw=1.4, rx=8)
        s.rect(x, y, cw, 54, fill=K15, stroke=K100, sw=1.4, rx=8)
        s.rect(x + 1, y + 40, cw - 2, 14, fill=K15, stroke=None)
        s.line(x, y + 54, x + cw, y + 54, stroke=K100, sw=1.4)
        s.text(x + 14, y + 25, title, 15, "bold")
        s.text(x + 14, y + 44, shock, 11.5, "normal", "start", K70)
        s.text(x + 14, y + 78, "우리 집에 오는 일", 12, "bold")
        for i, line in enumerate(effect):
            s.text(x + 14, y + 98 + i * 17, line, 12)
        s.line(x + 14, y + 135, x + cw - 14, y + 135, stroke=K40, sw=0.8, dash="3 3")
        s.text(x + 14, y + 157, "미리 할 일", 12, "bold")
        for i, line in enumerate(prep):
            s.text(x + 14, y + 177 + i * 17, line, 12, "normal", "start", K70)
    s.text(W - 15, 466, "숫자는 가상의 예", 11, "normal", "end", K70)
    s.save("ch10-what-if.svg")


# 5. 매달 볼 지표 세 개와 11장 주간 보고서
def three_indicators():
    s = mf.Svg(W, 250, "매달 볼 지표 세 개",
               "세 칸: 첫째 우리 대출에 붙는 금리(전세자금대출 금리, COFIX), 둘째 우리 동네 전셋값과 집값의 1년 전 대비 변화, "
               "셋째 우리 집 비상금이 몇 달 치인지. 세 칸에서 나온 화살표가 아래 11장 주간 보고서의 집 꼭지와 우리 집 점검 꼭지로 모입니다.")
    cw, chh, y = 190, 118, 20
    cards = [
        (20, "① 우리 대출의 금리", "전세자금대출 금리, COFIX\nECOS, 은행연합회\n지난달보다 올랐나?"),
        (225, "② 전셋값과 집값", "전세가격지수, 매매가격지수\n1년 전 대비 몇 %인가?\n둘의 차이는 커졌나?"),
        (430, "③ 비상금 개월 수", "비상금 ÷ 한 달 필수 지출\n우리 집 가계부\n6개월 치를 넘나?"),
    ]
    for x, title, sub in cards:
        fill = K15 if x == 430 else WHITE
        box(s, x, y, cw, chh, title, sub, fill=fill, size=14)
        down_arrow(s, x + cw / 2, y + chh + 4, 182)
    s.rect(20, 186, 600, 52, fill=WHITE, stroke=K100, sw=1.8, rx=8, dash="6 4")
    s.text(320, 208, "11장 주간 보고서", 14, "bold", "middle")
    s.text(320, 227, "'집' 꼭지와 '우리 집 점검' 꼭지에 같은 세 숫자를 매번 같은 자리에 적음", 11.5, "normal", "middle", K70)
    s.save("ch10-three-indicators.svg")


def main():
    four_forces()
    balance_sheet()
    three_accounts()
    what_if()
    three_indicators()


if __name__ == "__main__":
    main()
