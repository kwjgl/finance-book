#!/usr/bin/env python3
"""부록 C "주간 보고서 양식과 지시문" 개념도. 결과는 book/figures/appc-*.svg.

make_charts.py 는 figs/ch*.py 만 찾으므로 이 파일은 저장소 맨 위 폴더에서 직접 실행한다.
    python3 -c "import sys; sys.path.insert(0, 'book/tools'); sys.path.insert(0, 'book/tools/figs'); import appc_concepts; appc_concepts.main()"
make_figures.py 의 Svg 클래스를 쓴다(make_figures.py 는 고치지 않는다).
보고서 쪽 배치(issue_map)와 걸리는 시간(make_steps)은 가상의 예이다.
지시문 그림(prompt_blocks)의 숫자 표는 11장의 숫자 표(기준일 2026년 12월 4일, ECOS)를 그대로 옮겼다.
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


def sign(s, x, y, kind, size=4):
    """방향 기호: up(검은 위 삼각형), down(흰 아래 삼각형), flat(가로 막대). 11장과 같은 모양."""
    if kind == "up":
        s.add(f'<polygon points="{x},{y - size} {x - size},{y + size * 0.7} {x + size},{y + size * 0.7}" fill="{K100}"/>')
    elif kind == "down":
        s.add(f'<polygon points="{x},{y + size} {x - size},{y - size * 0.7} {x + size},{y - size * 0.7}" '
              f'fill="{WHITE}" stroke="{K100}" stroke-width="1"/>')
    else:
        s.rect(x - size, y - 1.5, 2 * size, 3, fill=K70, stroke=None)


def mini_dial(s, cx, cy, r, pos):
    """작은 반원 계기판(세 칸). pos 칸에 음영과 바늘."""
    for i in range(3):
        a0, a1 = math.pi - i * math.pi / 3, math.pi - (i + 1) * math.pi / 3
        x0, y0 = cx + r * math.cos(a0), cy - r * math.sin(a0)
        x1, y1 = cx + r * math.cos(a1), cy - r * math.sin(a1)
        s.path(f"M {cx} {cy} L {x0:.1f} {y0:.1f} A {r} {r} 0 0 1 {x1:.1f} {y1:.1f} Z", stroke=K100, sw=0.7,
               fill=K15 if i == pos else WHITE)
    am = math.pi - (pos + 0.5) * math.pi / 3
    s.line(cx, cy, cx + (r - 2) * math.cos(am), cy - (r - 2) * math.sin(am), stroke=K100, sw=1.4)


# 1. 보고서 한 호의 쪽 배치(가상의 예)
def issue_map():
    s = mf.Svg(W, 576, "보고서 한 호의 쪽 배치",
               "보고서 한 호의 여덟 쪽을 작게 줄여 두 줄로 놓았습니다. 1쪽 첫 장(경제 날씨 다섯 줄, 계기판, 맨 아래 흐름 읽기 세 줄 칸), 2쪽부터 6쪽까지 금리, 물가, "
               "환율, 경기와 일자리, 집 꼭지, 7쪽 점선 테두리의 우리 집 점검, 8쪽 판정표입니다. 쪽 아래에는 쪽 이름과 보는 숫자가 있고, "
               "맨 아래 띠는 토요일 아침 30분을 첫 장 5분, 여섯 꼭지 18분, 판정표 2분, 의심 문장 표시 5분으로 나눕니다.")
    pw, ph, gx = 128, 168, 28
    x0 = (W - (4 * pw + 3 * gx)) / 2
    rows_y = [16, 262]
    pages = [("1쪽 첫 장", "날씨, 계기판, 흐름 칸", "front"),
             ("2쪽 금리", "기준금리, 국고채 3년", "금리"),
             ("3쪽 물가", "소비자물가, 근원물가", "물가"),
             ("4쪽 환율", "원/달러 매매기준율", "환율"),
             ("5쪽 경기와 일자리", "순환변동치, 실업률", "경기와 일자리"),
             ("6쪽 집", "전세대출 금리, 전셋값", "집"),
             ("7쪽 우리 집 점검", "이자, 저축, 비상금", "home"),
             ("8쪽 판정표", "지난주와 바뀐 칸", "verdict")]
    for i, (name, nums, kind) in enumerate(pages):
        x, y = x0 + (i % 4) * (pw + gx), rows_y[i // 4]
        home = kind == "home"
        s.rect(x, y, pw, ph, fill=WHITE, stroke=K100, sw=1.6 if home else 1.2, rx=3, dash="6 4" if home else None)
        ix, iw = x + 10, pw - 20
        if kind == "front":
            s.rect(x, y, pw, 22, fill=K15, stroke=K100, sw=1.2, rx=3)
            s.text(x + pw / 2, y + 15, "첫 장", 11, "bold", "middle")
            for j, k in enumerate(["up", "flat", "down", "flat", "up"]):
                yy = y + 32 + j * 10
                sign(s, ix + 4, yy, k, 3.5)
                s.rect(ix + 14, yy - 1.5, iw - 18 - (j % 3) * 12, 3, fill=K40, stroke=None)
            for j, pos in enumerate([2, 2, 0, None, 1, 2]):
                cx, cy = ix + 18 + (j % 3) * 36, y + 100 + (j // 3) * 26
                if pos is None:  # 경기순환시계 네 칸(11장 첫 장과 같은 자리)
                    for q in range(4):
                        s.rect(cx - 14 + (q % 2) * 14, cy - 14 + (q // 2) * 8, 14, 8, fill=WHITE, stroke=K100, sw=0.7)
                    s.circle(cx + 7, cy - 10, 2.2, fill=K100)
                else:
                    mini_dial(s, cx, cy, 12, pos)
            # 흐름 읽기 세 줄 칸(11장): 계기판 아래, 한 달에 한 번 고쳐 씀
            s.rect(ix - 4, y + 134, iw + 8, 28, fill=K5, stroke=K100, sw=0.8, rx=2)
            s.text(ix + 1, y + 152, "흐름 세 줄", 11, "bold")
            for j in range(3):
                s.rect(ix + 64, y + 140 + j * 7.5, iw - 68 - (j == 1) * 10, 3, fill=K40, stroke=None)
        elif kind == "verdict":
            s.text(x + pw / 2, y + 18, "판정표", 11, "bold", "middle")
            cw, rh, gx0, gy0 = 22, 20, ix + 14, y + 30
            grid = [["flat", "up", "up", "flat"], ["flat", "flat", "flat", "down"], ["up", "down", "flat", "down"],
                    ["flat", "flat", "flat", "flat"], ["up", "up", "up", "up"], ["flat", "flat", "down", "down"]]
            for r, row in enumerate(grid):
                s.rect(ix, gy0 + r * rh + 4, 10, rh - 8, fill=K40, stroke=None)
                for c, k in enumerate(row):
                    changed = c > 0 and row[c] != row[c - 1]
                    s.rect(gx0 + c * cw, gy0 + r * rh, cw, rh, fill=K15 if changed else WHITE, stroke=K40, sw=0.6)
                    sign(s, gx0 + c * cw + cw / 2, gy0 + r * rh + rh / 2, k, 3.5)
        elif home:
            s.text(x + pw / 2, y + 18, "우리 집 점검", 11, "bold", "middle")
            for j, lab in enumerate(["이자", "저축", "비상금"]):
                yy = y + 44 + j * 26
                s.rect(ix, yy - 10, 11, 11, fill=WHITE, stroke=K100, sw=1.0, rx=1)
                s.text(ix + 18, yy, lab, 11, "normal")
                s.line(ix + 62, yy, ix + iw, yy, stroke=K40, sw=0.8, dash="2 2")
            s.rect(ix, y + 126, iw, 24, fill=K15, stroke=None, rx=2)
            s.text(x + pw / 2, y + 142, "우리 집 한 줄", 11, "normal", "middle")
        else:
            s.text(x + pw / 2, y + 18, kind, 11, "bold", "middle")
            for j in range(3):  # 숫자 세 개
                s.rect(ix + j * (iw / 3) + 1, y + 28, iw / 3 - 4, 14, fill=K5, stroke=K40, sw=0.6)
            s.rect(ix, y + 48, iw, 46, fill=WHITE, stroke=K40, sw=0.6)  # 그래프
            seed = i * 1.7
            pts = " ".join(f"{ix + 4 + t * (iw - 8) / 9:.1f},{y + 80 - 22 * (0.5 + 0.45 * math.sin(t * 0.7 + seed)):.1f}"
                           for t in range(10))
            s.add(f'<polyline points="{pts}" fill="none" stroke="{K100}" stroke-width="1.2"/>')
            for j in range(3):  # 해설 세 문장
                s.rect(ix, y + 102 + j * 9, iw - (j == 2) * 26, 4, fill=K40, stroke=None)
            s.rect(ix, y + 132, iw, 12, fill=K15, stroke=None, rx=2)  # 우리 집에 주는 뜻
            s.line(ix, y + 154, ix + iw, y + 154, stroke=K40, sw=0.6)  # 주석과 출처
            s.rect(ix, y + 158, iw * 0.6, 3, fill=K40, stroke=None)
        s.text(x + pw / 2, y + ph + 20, name, 11.5, "bold", "middle")
        s.text(x + pw / 2, y + ph + 37, nums, 11, "normal", "middle", K70)
    # 꼭지 여섯 개 묶음 표시
    yb = rows_y[0] + ph + 52
    s.line(x0 + pw + gx - 6, yb, x0 + 4 * pw + 3 * gx, yb, stroke=K40, sw=1.0)
    yb2 = rows_y[1] + ph + 54
    s.line(x0, yb2, x0 + 3 * pw + 2 * gx + 6, yb2, stroke=K40, sw=1.0)
    s.text(x0 + 3 * pw + 2 * gx + 14, yb2 + 4, "꼭지 여섯 개", 11, "normal", "start", K70)
    # 토요일 아침 30분 띠
    by, bh, bx0, bx1 = 528, 22, 30, 610
    per = (bx1 - bx0) / 30
    segs = [("5분", "첫 장", 5, K15), ("18분", "여섯 꼭지(한 꼭지 3분)", 18, WHITE), ("2분", "판정표", 2, K15),
            ("5분", "의심 문장 표시", 5, WHITE)]
    s.text(bx0, by - 8, "읽는 시간: 토요일 아침 30분", 11.5, "bold")
    x = bx0
    for mins, lab, m, fill in segs:
        w = m * per
        s.rect(x, by, w, bh, fill=fill, stroke=K100, sw=1.0)
        s.text(x + w / 2, by + 15.5, mins, 11, "bold", "middle")
        s.text(x + w / 2, by + bh + 16, lab, 11, "normal", "middle", K70)
        x += w
    s.save("appc-issue-map.svg")


# 2. 지시문 양식: 다섯 블록
def prompt_blocks():
    s = mf.Svg(W, 612, "지시문 양식",
               "지시문은 위에서부터 역할, 자료, 할 일, 지킬 것, 형식의 다섯 블록으로 쌓입니다. 블록마다 핵심 문장의 예가 있고, 자료 블록 안의 "
               "점선 칸에는 프로그램이 만든 숫자 표를 붙입니다. 오른쪽 표시는 역할과 자료, 지킬 것과 형식은 모든 꼭지에 같고, 음영과 굵은 "
               "테두리의 할 일 블록만 금리, 물가, 환율, 경기와 일자리, 집 꼭지마다 바뀐다는 것을 보여 줍니다.")
    bx, bw = 24, 440
    blocks = [
        ("[역할]", 74, WHITE, 1.2, ["당신은 우리 집 경제 주간 보고서의 해설을 쓰는 도우미입니다.", "독자는 경제를 따로 배우지 않은 맞벌이 부부입니다."]),
        ("[자료]", 150, WHITE, 1.2, ["아래 숫자 표만 사용합니다. 인터넷 검색은 하지 않습니다."]),
        ("[할 일]", 120, K15, 2.4, ["'금리' 꼭지의 해설을 세 문장으로 씁니다.", "1. 이번 주에 무엇이 바뀌었는지",
                                   "2. 지난주, 4주 전과 견주어 얼마나 바뀌었는지", "3. 숫자 표 안에서 함께 움직인 숫자"]),
        ("[지킬 것]", 120, WHITE, 1.2, ["숫자 표에 없는 숫자, 기관, 사람, 발언을 쓰지 않습니다.",
                                     "앞으로의 방향을 예상하지 않습니다.", "사거나 팔라는 말을 쓰지 않습니다.",
                                     "%p 단위, 원인 단정 금지, \"자료에 없음\" (모두 여섯 줄)"]),
        ("[형식]", 74, WHITE, 1.2, ["질문형 제목 후보 두 개, 어려운 낱말은 [[ ]]로 감싸기,", "문장마다 끝에 숫자의 날짜를 괄호로"]),
    ]
    y, gap = 14, 12
    ys = []
    for tag, h, fill, sw, lines in blocks:
        ys.append((y, h))
        s.rect(bx, y, bw, h, fill=fill, stroke=K100, sw=sw, rx=6)
        s.text(bx + 14, y + 22, tag, 13, "bold")
        for j, ln in enumerate(lines):
            bullet = tag == "[지킬 것]"
            tx = bx + 14 + (12 if bullet else 0)
            if bullet:
                s.text(bx + 16, y + 44 + j * 19, "-", 12, "normal")
            s.text(tx, y + 44 + j * 19, ln, 11.5, "bold" if (tag == "[할 일]" and j == 0) else "normal",
                   "start", K100 if j < 3 or not bullet else K70)
        if tag == "[자료]":
            tx, ty, tw, th = bx + 14, y + 56, bw - 28, 82
            s.rect(tx, ty, tw, th, fill=K5, stroke=K100, sw=1.0, rx=4, dash="5 4")
            rows = [("[숫자 표] 기준일 2026년 12월 4일", "", "", ""),
                    ("지표", "이번 주", "지난주", "4주 전"),
                    ("기준금리(%)", "3.25", "3.25", "3.00"),
                    ("국고채 3년(%)", "3.766", "3.685", "3.613")]
            for r, row in enumerate(rows):
                yy = ty + 18 + r * 18
                s.text(tx + 12, yy, row[0], 11, "bold" if r < 2 else "normal", "start", K100, mono=True)
                for c in range(1, 4):
                    s.text(tx + 250 + (c - 1) * 70, yy, row[c], 11, "bold" if r == 1 else "normal", "end",
                           K100, mono=True)
        y += h + gap
    # 오른쪽 표시
    rx = bx + bw + 14

    def bracket(y0, y1, lines, bold=False):
        s.path(f"M {rx} {y0 + 2} L {rx + 8} {y0 + 2} L {rx + 8} {y1 - 2} L {rx} {y1 - 2}", stroke=K100,
               sw=2.0 if bold else 1.2)
        for j, ln in enumerate(lines):
            s.text(rx + 18, (y0 + y1) / 2 - 8 * (len(lines) - 1) + j * 17 + 4, ln, 11.5 if j == 0 else 11,
                   "bold" if j == 0 else "normal", "start", K100 if j == 0 else K70)

    bracket(ys[0][0], ys[1][0] + ys[1][1], ["공통 앞부분", "모든 꼭지에 같음", "", "점선 칸만 매주", "프로그램이 붙임"])
    # 할 일: 꼭지 칩
    y0, h = ys[2]
    s.path(f"M {rx} {y0 + 2} L {rx + 8} {y0 + 2} L {rx + 8} {y0 + h - 2} L {rx} {y0 + h - 2}", stroke=K100, sw=2.4)
    s.text(rx + 18, y0 + 12, "꼭지마다 바뀌는 곳", 11.5, "bold")
    chips = [("금리", 0, 0, 54), ("물가", 62, 0, 54), ("환율", 0, 1, 54), ("집", 62, 1, 54), ("경기와 일자리", 0, 2, 116)]
    for j, (lab, dx, row, cw) in enumerate(chips):
        cx, cy = rx + 18 + dx, y0 + 24 + row * 25
        s.rect(cx, cy, cw, 19, fill=K15 if j == 0 else WHITE, stroke=K100, sw=1.0, rx=9.5)
        s.text(cx + cw / 2, cy + 14, lab, 11, "bold" if j == 0 else "normal", "middle")
    s.text(rx + 18, y0 + 112, "우리 집 점검은 사람이 씀", 11, "normal", "start", K70)
    bracket(ys[3][0], ys[4][0] + ys[4][1], ["공통 뒷부분", "모든 꼭지에 같음", "", "보고서의 품질을", "정하는 부분"])
    s.save("appc-prompt-blocks.svg")


# 3. 한 호를 만드는 순서(시각과 시간은 가상의 예)
def make_steps():
    s = mf.Svg(W, 450, "한 호를 만드는 순서",
               "여섯 단계가 위에서 아래로 이어집니다. 자료 받기(프로그램, 약 2분)와 숫자 표와 그래프(프로그램, 약 1분)는 금요일 밤 23시, "
               "AI 해설 초안(대화형 AI, 약 5분)은 토요일 7시에 예약해 둡니다. 토요일 9시부터 사람이 점검표로 확인하며 읽기(27분)와 "
               "우리 집 점검 한 줄(3분)을 합해 30분을 쓰고, 마지막으로 프로그램이 PDF로 묶습니다(약 1분). 사람 단계는 음영 띠 안에 굵은 테두리로 있습니다.")
    cols = {"time": 24, "box": 104, "who": 468, "min": 616}
    bw, bh, gap, y0 = 344, 50, 18, 46
    s.text(cols["time"], 26, "시각(예)", 11.5, "bold", "start", K70)
    s.text(cols["box"], 26, "단계", 11.5, "bold", "start", K70)
    s.text(cols["who"] + 50, 26, "누가", 11.5, "bold", "middle", K70)
    s.text(cols["min"], 26, "걸리는 시간", 11.5, "bold", "end", K70)
    s.line(20, 34, 620, 34, stroke=K100, sw=1.0)
    steps = [("금 23:00", "자료 받기", "ECOS, KOSIS, FRED에서 꼭지별 숫자 내려받기", "프로그램", "약 2분"),
             ("", "숫자 표와 그래프", "변화량 계산, 판정, 매주 같은 양식의 그래프", "프로그램", "약 1분"),
             ("토 07:00", "AI 해설 초안", "지시문 + 숫자 표, 꼭지마다 세 문장", "대화형 AI", "약 5분"),
             ("토 09:00", "사람 확인", "점검표로 숫자, 출처, 지어낸 사실, 선을 넘는 말", "사람", "27분"),
             ("", "우리 집 점검 한 줄", "가계부와 대출 서류의 숫자로 직접 쓰기", "사람", "3분"),
             ("", "PDF로 묶기", "고친 해설을 넣어 첫 장, 꼭지, 판정표 순서로", "프로그램", "약 1분")]
    # 사람 단계 띠
    hy = y0 + 3 * (bh + gap) - gap / 2
    s.rect(20, hy, 600, 2 * (bh + gap), fill=K5, stroke=None)
    for i, (t, name, desc, who, mins) in enumerate(steps):
        y = y0 + i * (bh + gap)
        person = who == "사람"
        fill = K15 if who == "대화형 AI" else WHITE
        s.rect(cols["box"], y, bw, bh, fill=fill, stroke=K100, sw=2.2 if person else 1.2, rx=8)
        s.text(cols["box"] + 14, y + 21, name, 13, "bold")
        s.text(cols["box"] + 14, y + 40, desc, 11.5, "normal", "start", K70)
        if t:
            s.text(cols["time"], y + bh / 2 + 5, t, 12, "bold", "start")
        s.rect(cols["who"], y + bh / 2 - 12, 100, 24, fill=K15 if who == "대화형 AI" else WHITE, stroke=K100,
               sw=1.8 if person else 1.0, rx=12)
        s.text(cols["who"] + 50, y + bh / 2 + 4.5, who, 11.5, "bold" if person else "normal", "middle")
        s.text(cols["min"], y + bh / 2 + 5, mins, 12.5, "bold" if person else "normal", "end")
        if i < len(steps) - 1:
            arrow_to(s, cols["box"] + 40, y + bh + 1, cols["box"] + 40, y + bh + gap - 1, sw=1.2)
    # 사람 30분 표시
    ya, yb2 = hy + 6, hy + 2 * (bh + gap) - 6
    s.text(cols["time"], yb2 - 22, "사람이 쓰는", 11, "normal", "start", K70)
    s.text(cols["time"], yb2 - 6, "시간 30분", 11, "bold", "start")
    # 다시 쓰기 점선
    y3 = y0 + 3 * (bh + gap) + bh / 2
    y2 = y0 + 2 * (bh + gap) + bh / 2
    xr = cols["box"] + bw
    s.path(f"M {xr} {y3} L {xr + 12} {y3} L {xr + 12} {y2} L {xr + 9} {y2}", stroke=K70, sw=1.1, dash="3 3")
    arrow_to(s, xr + 9, y2, xr + 1, y2, sw=1.1, stroke=K70)
    s.save("appc-make-steps.svg")


def main():
    issue_map()
    prompt_blocks()
    make_steps()


if __name__ == "__main__":
    main()
