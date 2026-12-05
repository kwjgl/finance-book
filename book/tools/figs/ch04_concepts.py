#!/usr/bin/env python3
"""4장 "미국 달러와 환율" 개념도(SVG). 결과는 book/figures/ch04-*.svg.

실행(저장소 맨 위 폴더에서):  python3 book/tools/make_charts.py 04
make_figures.py의 Svg 클래스를 쓴다(make_figures.py는 고치지 않는다).
대각선, 세로 화살표가 필요해서 이 파일 안에 arrow_to()를 따로 둔다.
"""
import math

import make_figures as mf
from make_figures import K100, K70, K40, K15, K5, WHITE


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


# --------------------------------------------------------------------------------------------
# 1. 달러 역사 연표(1944~현재)
# --------------------------------------------------------------------------------------------
def timeline():
    W, H = 640, 300
    s = mf.Svg(W, H, "달러 역사 연표",
               "1944년 브레턴우즈 협정부터 1971년 닉슨 쇼크, 1973년 변동환율제, 1974년 무렵 오일 달러, "
               "1985년 플라자 합의, 1997년 아시아 외환위기, 1999년 유로 출범, 2008년 금융위기, "
               "2020년 코로나 충격, 2022년 연준의 급한 금리 인상까지를 가로 연표로 정리한 그림")
    x0, x1, y = 30, 610, 170
    def X(year):
        return x0 + (year - 1940) * (x1 - x0) / (2030 - 1940)
    # 시대 구분 띠
    s.rect(X(1944), y - 9, X(1971) - X(1944), 18, fill=K15, stroke=None)
    s.rect(X(1973), y - 9, X(2030) - X(1973), 18, fill=WHITE, stroke=K40, sw=0.8)
    s.text((X(1944) + X(1971)) / 2, y + 4.5, "금에 묶인 달러(고정환율)", 11.5, "bold", "middle")
    s.text((X(1990) + X(2026)) / 2, y + 4.5, "금에서 풀린 달러(변동환율)", 11.5, "bold", "middle")
    s.line(x0, y + 9, x1, y + 9, stroke=K100, sw=1.2)
    for yr in range(1940, 2031, 10):
        s.line(X(yr), y + 9, X(yr), y + 15, stroke=K100, sw=1)
        s.text(X(yr), y + 29, str(yr), 11, "normal", "middle", K70)
    events = [  # (연도, 위/아래, 높이 단계, 제목, 둘째 줄)
        (1944, "up", 2, "1944 브레턴우즈 협정", "금 1온스 = 35달러"),
        (1971, "up", 1, "1971 닉슨 쇼크", "달러와 금 교환 중지"),
        (1973, "down", 1, "1973 변동환율제", "환율을 시장이 정함"),
        (1974, "down", 1, "1974 무렵 오일 달러", "석유 대금은 달러로"),
        (1985, "up", 3, "1985 플라자 합의", "달러 강세 되돌리기"),
        (1997, "down", 2, "1997 아시아 외환위기", "한국 자유변동환율제"),
        (1999, "up", 1, "1999 유로 출범", ""),
        (2008, "down", 1, "2008 세계 금융위기", "한미 통화스와프"),
        (2020, "up", 2, "2020 코로나 충격", "통화스와프 다시"),
        (2022, "down", 2, "2022 연준 급한 인상", "달러 초강세"),
    ]
    for yr, side, lvl, t1, t2 in events:
        x = X(yr)
        if side == "up":
            ty = y - 9 - 32 * lvl
            s.line(x, y - 9, x, ty + 6, stroke=K70, sw=0.9)
            s.circle(x, y - 9, 3.2, fill=K100)
            anchor = "middle"
            tx = min(max(x, 70), W - 70)
            s.text(tx, ty - 12, t1, 11.5, "bold", anchor)
            if t2:
                s.text(tx, ty + 2, t2, 11, "normal", anchor, K70)
        else:
            ty = y + 40 + 30 * lvl
            # 1973과 1974는 붙어 있어서 글자를 선의 왼쪽, 오른쪽으로 나눈다
            anchor, tx = "middle", min(max(x, 70), W - 70)
            if yr == 1973:
                anchor, tx = "end", x - 6
            elif yr == 1974:
                anchor, tx = "start", x + 6
            s.line(x, y + 15, x, ty + (16 if anchor != "middle" else -14), stroke=K70, sw=0.9)
            s.text(tx, ty, t1, 11.5, "bold", anchor)
            if t2:
                s.text(tx, ty + 14, t2, 11, "normal", anchor, K70)
    s.save("ch04-timeline.svg")


# --------------------------------------------------------------------------------------------
# 2. 브레턴우즈 체제와 변동환율제 비교
# --------------------------------------------------------------------------------------------
def bretton_woods():
    W, H = 640, 300
    s = mf.Svg(W, H, "브레턴우즈 체제와 변동환율제",
               "왼쪽: 금에 달러가 고정되고 다른 통화가 달러에 고정된 브레턴우즈 체제. "
               "오른쪽: 금과 달러의 연결이 끊기고 달러와 다른 통화의 교환 비율이 시장에서 매일 바뀌는 변동환율제")
    # 왼쪽
    s.text(160, 24, "브레턴우즈 체제(1944~1971)", 13.5, "bold", "middle")
    box(s, 105, 40, 110, 42, ["금"], fill=K15)
    arrow_to(s, 160, 82, 160, 122)
    s.text(170, 107, "1온스 = 35달러로 고정", 11.5, "normal", "start", K70)
    box(s, 95, 124, 130, 44, ["미국 달러"], sw=2.2)
    xs = [22, 99, 176, 253]
    names = ["파운드", "마르크", "프랑", "엔"]
    for x, n in zip(xs, names):
        box(s, x, 226, 66, 36, [n], size=12.5)
        arrow_to(s, 160, 168, x + 33, 224, sw=1.1)
    s.text(160, 285, "다른 통화는 달러에 고정(예: 1달러 = 360엔)", 11.5, "normal", "middle", K70)
    s.line(320, 18, 320, 290, stroke=K40, sw=0.8, dash="4 4")
    # 오른쪽
    s.text(480, 24, "변동환율제(1973~)", 13.5, "bold", "middle")
    box(s, 425, 40, 110, 42, ["금"], fill=WHITE, dash="5 4")
    s.line(480, 84, 480, 120, stroke=K40, sw=1.2, dash="3 4")
    s.text(470, 102, "×", 16, "bold", "end", K70)
    s.text(490, 107, "연결 끊김", 11.5, "normal", "start", K70)
    box(s, 415, 124, 130, 44, ["미국 달러"], sw=2.2)
    xs = [342, 419, 496, 573]
    names = ["유로", "엔", "위안", "원"]
    for x, n in zip(xs, names):
        box(s, x, 226, 66, 36, [n], size=12.5)
        # 고정되지 않은 연결은 점선
        s.line(480, 170, x + 33, 224, stroke=K100, sw=1.1, dash="4 3")
    s.text(480, 285, "교환 비율은 시장에서 매일 바뀜", 11.5, "normal", "middle", K70)
    s.save("ch04-bretton-woods.svg")


# --------------------------------------------------------------------------------------------
# 3. 환율이 오른다는 말: 같은 1달러, 다른 원화 값
# --------------------------------------------------------------------------------------------
def quote():
    W, H = 640, 270
    s = mf.Svg(W, H, "환율 상승의 두 얼굴",
               "왼쪽: 1달러를 사는 데 드는 원화가 1,300원에서 1,450원으로 늘어남. "
               "오른쪽: 10만 원으로 살 수 있는 달러가 76.9달러에서 69.0달러로 줄어듦")
    base = 215
    def bars(cx, title, a, b, la, lb, scale):
        s.text(cx, 24, title, 13.5, "bold", "middle")
        for i, (v, lab, fill, cap) in enumerate([(a, la, WHITE, "전"), (b, lb, K15, "후")]):
            x = cx - 85 + i * 100
            h = v * scale
            s.rect(x, base - h, 70, h, fill=fill, stroke=K100, sw=1.3)
            s.text(x + 35, base - h - 8, lab, 12.5, "bold", "middle")
            s.text(x + 35, base + 18, cap, 12, "normal", "middle", K70)
        s.line(cx - 105, base, cx + 105, base, stroke=K100, sw=1)
    bars(160, "1달러를 사려면 내야 하는 원", 1300, 1450, "1,300원", "1,450원", 0.11)
    bars(480, "10만 원으로 살 수 있는 달러", 76.9, 69.0, "76.9달러", "69.0달러", 1.9)
    s.text(160, 258, "환율 상승 = 달러 값이 오름", 12, "normal", "middle", K70)
    s.text(480, 258, "= 원화 값이 내림(원화 약세)", 12, "normal", "middle", K70)
    s.save("ch04-quote.svg")


# --------------------------------------------------------------------------------------------
# 4. 연준 금리 인상이 원/달러 환율로 오는 길
# --------------------------------------------------------------------------------------------
def fed_channel():
    W, H = 640, 250
    s = mf.Svg(W, H, "연준 금리가 우리 환율로 오는 길",
               "연준 금리 인상, 미국 예금과 채권 금리 상승, 세계의 돈이 달러 자산으로 이동, "
               "달러를 사려는 수요 증가, 원/달러 환율 상승, 한국의 수입물가와 금리 고민으로 이어지는 흐름")
    w, h = 176, 66
    xs = [16, 232, 448]
    r1 = [["연준 기준금리 인상", "미국의 돈값이 오름"],
          ["미국 예금과 채권 금리 상승", "달러로 맡기면 이자가 더 큼"],
          ["세계의 돈이 달러 자산으로", "한국 주식, 채권도 팔림"]]
    r2 = [["한국은행의 고민", "금리차, 물가, 경기 사이"],
          ["수입물가와 장바구니", "원화로 낸 값이 오름"],
          ["원/달러 환율 상승", "달러를 사려는 사람이 많음"]]
    y1, y2 = 30, 158
    for i, (x, t) in enumerate(zip(xs, r1)):
        box(s, x, y1, w, h, t, fill=K15 if i == 0 else WHITE, size=12.5)
        if i < 2:
            arrow_to(s, x + w + 4, y1 + h / 2, xs[i + 1] - 4, y1 + h / 2)
    for i, (x, t) in enumerate(zip(xs, r2)):
        box(s, x, y2, w, h, t, fill=K15 if i == 2 else WHITE, size=12.5, dash="5 4" if i == 0 else None)
        if i > 0:
            arrow_to(s, x - 4, y2 + h / 2, xs[i - 1] + w + 4, y2 + h / 2)
    arrow_to(s, xs[2] + w / 2, y1 + h + 4, xs[2] + w / 2, y2 - 4)
    s.text(xs[2] + w / 2 + 8, (y1 + h + y2) / 2 + 4, "달러 수요", 11.5, "normal", "start", K70)
    s.save("ch04-fed-channel.svg")


# --------------------------------------------------------------------------------------------
# 5. 달러가 강해질 때 신흥국의 되먹임 고리
# --------------------------------------------------------------------------------------------
def em_loop():
    W, H = 640, 300
    s = mf.Svg(W, H, "신흥국의 되먹임 고리",
               "달러 강세, 신흥국의 달러 빚 부담 증가, 외국 자금 유출, 신흥국 통화 약세가 다시 달러 강세의 "
               "부담을 키우는 고리. 가운데에 외환보유액과 통화스와프가 고리를 끊는 장치로 적혀 있음")
    cx, cy = 320, 150
    w, h = 200, 60
    pos = [(cx - w / 2, 14), (W - w - 20, cy - h / 2), (cx - w / 2, H - h - 14), (20, cy - h / 2)]
    texts = [["달러 강세", "미국 금리 상승, 위기 때 쏠림"],
             ["달러 빚 부담 증가", "같은 빚도 자국 돈으로는 커짐"],
             ["외국 자금 빠져나감", "주식, 채권 팔고 달러로"],
             ["신흥국 통화 약세", "수입물가 오르고 빚 더 커짐"]]
    for i, ((x, y), t) in enumerate(zip(pos, texts)):
        box(s, x, y, w, h, t, fill=K15 if i == 0 else WHITE, size=12.5)
    # 시계 방향 화살표
    arrow_to(s, pos[0][0] + w + 4, 44, pos[1][0] + w / 2, pos[1][1] - 4)
    arrow_to(s, pos[1][0] + w / 2, pos[1][1] + h + 4, pos[2][0] + w + 4, H - 44)
    arrow_to(s, pos[2][0] - 4, H - 44, pos[3][0] + w / 2, pos[3][1] + h + 4)
    arrow_to(s, pos[3][0] + w / 2, pos[3][1] - 4, pos[0][0] - 4, 44)
    s.rect(cx - 88, cy - 30, 176, 60, fill=WHITE, stroke=K100, sw=1, rx=7, dash="5 4")
    s.text(cx, cy - 6, "고리를 끊는 장치", 12, "bold", "middle")
    s.text(cx, cy + 13, "외환보유액, 통화스와프", 11.5, "normal", "middle", K70)
    s.save("ch04-em-loop.svg")


# --------------------------------------------------------------------------------------------
# 6. 달러 스마일(개념은 Stephen Jen, 그림은 새로 그림)
# --------------------------------------------------------------------------------------------
def smile():
    W, H = 640, 320
    s = mf.Svg(W, H, "달러 스마일",
               "가로축은 세계 경제 상황, 세로축은 달러 가치. 세계가 위기일 때와 미국 경제가 홀로 강할 때 "
               "달러 가치가 높고, 미국 경기가 미지근하고 세계가 고르게 성장할 때 달러 가치가 낮은 U자 곡선")
    ax0, ay0, ax1, ay1 = 70, 250, 610, 30
    arrow_to(s, ax0, ay0, ax0, ay1, sw=1.2)
    arrow_to(s, ax0, ay0, ax1, ay0, sw=1.2)
    s.text(ax0 - 10, ay1 + 8, "달러", 12, "bold", "end")
    s.text(ax0 - 10, ay1 + 24, "가치", 12, "bold", "end")
    s.text(ax0 - 10, ay0 - 4, "낮음", 11, "normal", "end", K70)
    # 곡선
    s.path(f"M 95 60 C 190 250, 470 250, 585 60", stroke=K100, sw=2.6)
    # 세 구간
    pts = [(115, 92, "왼쪽 끝", ["세계가 불안할 때", "위기, 공포", "안전한 달러로 몰림"]),
           (340, 205, "가운데", ["미국 경기가 미지근할 때", "세계가 고르게 성장", "달러 밖으로 돈이 나감"]),
           (565, 92, "오른쪽 끝", ["미국 경제가 홀로 강할 때", "미국 성장, 높은 금리", "미국에 투자하려 몰림"])]
    for x, y, _, lines in pts:
        s.circle(x, y, 5, fill=K100)
    # 글 상자
    s.text(150, 70, pts[0][3][0], 12.5, "bold", "start")
    s.text(150, 87, pts[0][3][1], 11.5, "normal", "start", K70)
    s.text(150, 102, pts[0][3][2], 11.5, "normal", "start", K70)
    s.text(530, 70, pts[2][3][0], 12.5, "bold", "end")
    s.text(530, 87, pts[2][3][1], 11.5, "normal", "end", K70)
    s.text(530, 102, pts[2][3][2], 11.5, "normal", "end", K70)
    s.text(340, 150, pts[1][3][0], 12.5, "bold", "middle")
    s.text(340, 167, pts[1][3][1], 11.5, "normal", "middle", K70)
    s.text(340, 182, pts[1][3][2], 11.5, "normal", "middle", K70)
    s.text(115, 274, "세계 위기", 11.5, "normal", "middle", K70)
    s.text(340, 274, "고른 성장", 11.5, "normal", "middle", K70)
    s.text(565, 274, "미국 홀로 강함", 11.5, "normal", "middle", K70)
    s.text(340, 300, "세계 경제의 상황", 12, "bold", "middle")
    s.save("ch04-smile.svg")


# --------------------------------------------------------------------------------------------
# 7. 환율이 장바구니, 여행, 유학으로 오는 길
# --------------------------------------------------------------------------------------------
def basket():
    W, H = 640, 360
    s = mf.Svg(W, H, "환율이 우리 집으로 오는 길",
               "원/달러 환율 상승이 해외 직구와 여행, 유학 비용에는 바로, 수입 식품과 곡물을 거쳐 장바구니에는 "
               "몇 달에 걸쳐, 원유와 원자재를 거쳐 전기와 가스, 공산품 값에는 더 오래 걸려 닿는 경로와, "
               "수출 기업의 원화 매출이 늘어 월급과 일자리로 가는 반대 방향의 경로")
    box(s, 14, 140, 128, 76, ["원/달러", "환율 상승"], fill=K15, size=14, bold_first=True)
    # 둘째 줄도 굵게 보이도록 덧칠 대신 한 줄 더 쓰지 않음
    mid = [(180, 22, ["달러로 사는 것", "직구, 여행, 유학"]),
           (180, 108, ["수입 식품과 곡물", "밀, 콩, 커피, 과일"]),
           (180, 194, ["원유와 원자재", "수입물가 상승"]),
           (180, 280, ["수출 기업", "원화 매출 증가"])]
    end = [(445, 22, ["결제 금액이 바로 늘어남", "카드 청구서"], "바로"),
           (445, 108, ["장바구니 물가", "가공식품, 외식"], "몇 달"),
           (445, 194, ["전기, 가스, 공산품 값", "생산비를 거쳐 소비자물가로"], "더 오래"),
           (445, 280, ["회사 이익, 월급, 일자리", "업종마다 다름"], "반대로")]
    w1, w2, h = 162, 181, 58
    for i, ((x, y, t), (x2, y2, t2, lag)) in enumerate(zip(mid, end)):
        dash = "5 4" if i == 3 else None
        box(s, x, y, w1, h, t, size=12.5, dash=dash)
        box(s, x2, y2, w2, h, t2, size=12.5, dash=dash)
        arrow_to(s, 142 + 4, 178, x - 4, y + h / 2, sw=1.2, dash="4 3" if i == 3 else None)
        arrow_to(s, x + w1 + 4, y + h / 2, x2 - 4, y2 + h / 2, sw=1.2, dash="4 3" if i == 3 else None)
        s.text((x + w1 + x2) / 2, y + h / 2 - 7, lag, 11, "normal", "middle", K70)
    s.save("ch04-basket.svg")


def main():
    timeline()
    bretton_woods()
    quote()
    fed_channel()
    em_loop()
    smile()
    basket()


if __name__ == "__main__":
    main()
