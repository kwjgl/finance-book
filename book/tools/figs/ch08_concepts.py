#!/usr/bin/env python3
"""8장 "자산의 지도" 개념도. 실행: python3 book/tools/make_charts.py 08
make_figures.py 의 Svg 클래스를 쓴다(make_figures.py 는 고치지 않는다). 결과는 book/figures/ch08-*.svg.
바구니 그림(rebalance)의 비율은 설명을 위한 가상의 예이고, 2008년 수익률은 ch08.py 로 계산한 값(소수 첫째 자리)이다.
"""
import make_figures as mf
from make_figures import K100, K70, K40, K15, WHITE

W = 640


def box(s, x, y, w, h, title, sub=None, fill=WHITE, dash=None, sw=1.4, size=13.5, tc=K100, sc=K70):
    s.rect(x, y, w, h, fill=fill, stroke=K100, sw=sw, rx=8, dash=dash)
    if sub:
        lines = sub.split("\n")
        top = y + h / 2 - 7.5 * len(lines)
        s.text(x + w / 2, top + 3, title, size, "bold", "middle", tc)
        for i, line in enumerate(lines):
            s.text(x + w / 2, top + 22 + i * 15, line, 11.5, "normal", "middle", sc)
    else:
        s.text(x + w / 2, y + h / 2 + 5, title, size, "bold", "middle", tc)


# 1. 다섯 가지 자산: 무엇을 갖고, 돈이 어디서 오고, 값은 무엇에 흔들리나
def five_assets():
    s = mf.Svg(W, 280, "다섯 가지 자산의 성격",
               "예금, 채권, 주식, 부동산, 금과 달러 다섯 칸을 가로로 놓고, 위에서부터 내가 갖는 것, 들어오는 돈, "
               "값을 흔드는 것을 적은 그림. 예금만 값이 거의 흔들리지 않고, 나머지 네 칸은 값을 흔드는 것이 음영 칸에 적혀 있습니다.")
    cols = [("예금", "은행에 빌려준 돈", "약속한 이자", "거의 없음\n(금리는 바뀜)", WHITE),
            ("채권", "나라나 회사에\n빌려준 돈", "약속한 이자", "시장금리\n(오르면 값이 내림)", K15),
            ("주식", "회사의 몫\n(지분)", "배당", "회사의 이익,\n경기, 사람들의 기대", K15),
            ("부동산", "땅과 건물", "임대료\n(또는 내가 사는 값)", "금리, 공급, 인구,\n정책", K15),
            ("금과 달러", "실물 금,\n다른 나라의 돈", "없음(금)\n달러 예금 이자", "세계의 불안,\n환율, 달러 금리", K15)]
    x0, y0, cw, gap = 96, 30, 100, 8
    rows = [("내가 갖는 것", 62), ("들어오는 돈", 128), ("값을 흔드는 것", 200)]
    for label, ry in rows:
        s.text(8, ry + 30, label, 11.5, "bold", "start", K70)
    for i, (name, own, inc, risk, fill) in enumerate(cols):
        x = x0 + i * (cw + gap)
        s.rect(x, y0, cw, 30, fill=K70, stroke=K100, sw=1.2, rx=6)
        s.text(x + cw / 2, y0 + 20, name, 13, "bold", "middle", WHITE)
        for (label, ry), txt, f in zip(rows, (own, inc, risk), (WHITE, WHITE, fill)):
            h = 58 if ry < 190 else 66
            s.rect(x, ry, cw, h, fill=f, stroke=K100, sw=1.0, rx=6)
            lines = txt.split("\n")
            top = ry + h / 2 - 7.5 * (len(lines) - 1) + 4
            for j, line in enumerate(lines):
                s.text(x + cw / 2, top + j * 15, line, 11, "normal", "middle")
    s.save("ch08-five-assets.svg")


# 2. 수익률을 이루는 조각
def return_parts():
    s = mf.Svg(W, 210, "수익률을 이루는 세 조각",
               "수익률은 들어오는 돈(이자, 배당, 임대료)과 값의 변화를 더한 것이고, 해외 자산은 여기에 환율 변화가 더해집니다(정확히는 곱해집니다). "
               "이 장의 수익률 표는 예금과 채권의 이자는 넣었지만, 주식의 배당과 아파트의 임대료는 넣지 않았습니다(점선 칸).")
    y, h = 40, 92
    box(s, 10, y, 150, h, "들어오는 돈", "이자\n배당, 임대료")
    s.text(178, y + h / 2 + 8, "+", 26, "bold", "middle")
    box(s, 196, y, 150, h, "값의 변화", "산 값과\n판(잴) 때 값의 차이", fill=K15)
    s.text(364, y + h / 2 + 8, "+", 26, "bold", "middle")
    box(s, 382, y, 120, h, "환율 변화", "해외 자산만", dash="6 4")
    s.text(520, y + h / 2 + 8, "=", 26, "bold", "middle")
    box(s, 538, y, 92, h, "수익률", None, fill=K70, tc=WHITE)
    s.text(W / 2, 168, "이 장의 표: 예금과 국채는 이자를 넣었고, 코스피와 미국 주식은 배당을,", 11.5, "normal", "middle", K70)
    s.text(W / 2, 186, "아파트는 임대료(또는 사는 값)를 넣지 않고 값의 변화만 계산했습니다.", 11.5, "normal", "middle", K70)
    s.save("ch08-return-parts.svg")


# 3. 수익률 표를 만드는 네 단계
def table_steps():
    s = mf.Svg(W, 190, "수익률 표를 만드는 네 단계",
               "첫째, 자산마다 12월 값을 모읍니다. 둘째, 1년 전보다 몇 % 변했는지 계산합니다. 셋째, 그해의 수익률을 큰 것부터 "
               "줄 세웁니다. 넷째, 한 해를 한 열로 삼아 해마다 옆으로 붙입니다.")
    steps = [("1. 값 모으기", "자산마다\n12월 값(금리)"), ("2. 변화율", "1년 전 12월보다\n몇 % 변했나"),
             ("3. 줄 세우기", "그해 수익률이\n큰 것부터 1~7위"), ("4. 옆으로 붙이기", "한 해가 한 열,\n20년이면 20열")]
    w, h, gap, y = 132, 96, 30, 30
    x0 = (W - (4 * w + 3 * gap)) / 2
    for i, (t, sub) in enumerate(steps):
        x = x0 + i * (w + gap)
        box(s, x, y, w, h, t, sub, fill=K15 if i == 3 else WHITE, size=13)
        if i < 3:
            s.arrow(x + w + 4, y + h / 2, x + w + gap - 4)
    s.text(W / 2, 160, "예: 2008년 코스피 = 2008년 12월 평균 ÷ 2007년 12월 평균 - 1 = -41.4%", 11.5, "normal", "middle", K70)
    s.save("ch08-table-steps.svg")


# 4. 나눠 담은 바구니가 흐트러지고 다시 맞추는 모습(가상의 비율, 2008년 실제 수익률)
def rebalance():
    s = mf.Svg(W, 330, "흐트러진 바구니를 다시 맞추기",
               "가상의 바구니 2,000만 원(예금 30, 국채 20, 코스피 20, 미국 주식 20, 금 10%)이 2008년 한 해 뒤 1,939.6만 원이 되면서 "
               "비율이 흐트러지고, 처음 비율로 다시 맞추면 금과 예금을 덜고 코스피와 미국 주식을 채웁니다.")
    names = ["예금", "국채", "코스피", "미국 주식", "금"]
    fills = [WHITE, K15, K40, K70, K100]
    tcs = [K100, K100, K100, WHITE, WHITE]
    start = [600, 400, 400, 400, 200]
    rets = [5.7, 9.5, -41.4, -16.8, 50.1]
    after = [round(v * (1 + r / 100), 1) for v, r in zip(start, rets)]
    tot = round(sum(after), 1)
    target = [round(tot * w, 1) for w in (0.3, 0.2, 0.2, 0.2, 0.1)]
    bars = [("처음", start, "2,000만 원"), ("2008년 말", after, f"{tot:,.1f}만 원"), ("다시 맞춘 뒤", target, f"{tot:,.1f}만 원")]
    x0, bw, gap, base, scale = 120, 120, 70, 290, 0.115
    for i, (lab, vals, tl) in enumerate(bars):
        x = x0 + i * (bw + gap)
        y = base
        total = sum(vals)
        for v, f, tc, nm in zip(vals, fills, tcs, names):
            hgt = v * scale
            y -= hgt
            s.rect(x, y, bw, hgt, fill=f, stroke=K100, sw=0.8)
            s.text(x + bw / 2, y + hgt / 2 + 4.5, f"{v / total * 100:.1f}%", 11, "normal", "middle", tc)
        s.text(x + bw / 2, base + 22, lab, 12.5, "bold", "middle")
        s.text(x + bw / 2, y - 8, tl, 11.5, "normal", "middle", K70)
        if i < 2:
            s.arrow(x + bw + 8, base - 110, x + bw + gap - 8)
    # 이름표(왼쪽)
    y = base
    for v, nm in zip(start, names):
        hgt = v * scale
        y -= hgt
        s.text(x0 - 10, y + hgt / 2 + 4, nm, 11.5, "normal", "end", K70)
    s.text(x0 + bw + gap / 2, base - 120, "1년", 11, "normal", "middle", K70)
    s.text(x0 + 2 * bw + 1.5 * gap, base - 120, "다시", 11, "normal", "middle", K70)
    s.text(x0 + 2 * bw + 1.5 * gap, base - 92, "맞춤", 11, "normal", "middle", K70)
    s.save("ch08-rebalance.svg")
    return after, tot, target


# 5. 원화로 본 해외 자산 수익률: 네 가지 경우(노트)
def fx_cases():
    s = mf.Svg(W, 270, "주가와 환율의 네 가지 조합",
               "가로는 원/달러 환율이 10% 오르는지 내리는지, 세로는 달러로 잰 미국 주가가 10% 오르는지 내리는지입니다. "
               "네 칸에 원화로 본 수익률 +21%, -1%, -1%, -19%가 적혀 있습니다.")
    cx, cy, cw, ch = 210, 52, 200, 86
    s.text(cx + cw / 2, cy - 14, "원/달러 10% 오름(원화 약세)", 11.5, "bold", "middle")
    s.text(cx + cw * 1.5, cy - 14, "원/달러 10% 내림(원화 강세)", 11.5, "bold", "middle")
    s.text(cx - 12, cy + ch / 2 + 4, "달러로 잰 주가 10% 오름", 11.5, "bold", "end")
    s.text(cx - 12, cy + ch * 1.5 + 4, "달러로 잰 주가 10% 내림", 11.5, "bold", "end")
    cells = [(0, 0, "+21%", "1.1 × 1.1 - 1", K40), (1, 0, "-1%", "1.1 × 0.9 - 1", K15),
             (0, 1, "-1%", "0.9 × 1.1 - 1", K15), (1, 1, "-19%", "0.9 × 0.9 - 1", WHITE)]
    for c, r, big, small, f in cells:
        x, y = cx + c * cw, cy + r * ch
        s.rect(x, y, cw, ch, fill=f, stroke=K100, sw=1.2)
        s.text(x + cw / 2, y + 42, big, 20, "bold", "middle")
        s.text(x + cw / 2, y + 66, small, 11.5, "normal", "middle", K70, mono=True)
    s.text(W / 2, cy + 2 * ch + 34, "원화로 본 수익률 = (1 + 달러로 잰 수익률) × (1 + 원/달러 변화율) - 1", 12, "normal",
           "middle")
    s.save("ch08-fx-cases.svg")


def main():
    five_assets()
    return_parts()
    table_steps()
    rebalance()
    fx_cases()


if __name__ == "__main__":
    main()
