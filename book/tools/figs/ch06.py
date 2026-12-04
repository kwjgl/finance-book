#!/usr/bin/env python3
"""6장 "사람의 마음이 만드는 파도" 통계 그래프. 실행: python3 book/tools/make_charts.py 06

받아 둔 자료(book/data/):
  fred_SPASTT01KRM661N.csv        OECD 한국 주가지수(전체 주식, 2015=100, 월). FRED에서 받음
  ecos_901Y014_1070000_M.csv      KOSPI 월말 종가(한국은행 ECOS 1.5.1.2 주식시장)
  ecos_901Y014_1060000_M.csv      KOSPI 월 거래대금(천 원)
  ecos_901Y056_S23A_M.csv         투자자 예탁금(원, 월말. ECOS 1.5.1.4 증시주변자금동향)
  ecos_511Y002_FME_99988_M.csv    소비자심리지수(ECOS 6.2.1 소비자동향조사)
  ecos_200Y102_10111_Q.csv        실질 GDP 성장률(계절조정, 전기 대비, 분기)
파동 이름표(1~5, A~C)는 지나고 나서 저자가 그어 본 해석의 예이며 지수 자료에 들어 있는 정보가 아니다.
"""
import datetime as dt

import matplotlib.ticker as mticker

from charts import *  # noqa: F401,F403
from charts import K100, K70, K40, K15, WHITE, STYLES, load, new, date_axis, label_end, unit, save

ECOS = "한국은행 ECOS"
KOSPI = "ecos_901Y014_1070000_M.csv"


def D(s):
    return dt.date.fromisoformat(s + "-01")


def log_axis(ax, ticks):
    ax.set_yscale("log")
    ax.yaxis.set_major_locator(mticker.FixedLocator(ticks))
    ax.yaxis.set_minor_locator(mticker.NullLocator())
    ax.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: f"{v:,.0f}" if v >= 10 else f"{v:g}"))


def note(ax, date, value, text, dy=8, ha="center", va=None, dx=0):
    """점 하나에 짧은 글자를 단다."""
    x = D(date)
    ax.plot([x], [value], marker="o", ms=3.2, color=K100, zorder=5)
    ax.annotate(text, (x, value), xytext=(dx, dy), textcoords="offset points", ha=ha,
                va=va or ("bottom" if dy > 0 else "top"), fontsize=7, color=K100)


# 1. 40여 년의 한국 주가지수(로그 눈금)
def kr_long():
    xs, ys = load("fred_SPASTT01KRM661N.csv")
    fig, ax = new(3.0)
    ax.plot(xs, ys, color=K100, lw=1.1)
    log_axis(ax, [5, 10, 20, 40, 80, 160, 320])
    ax.set_ylim(4, 700)
    pts = [("1989-03", 48.0, 8), ("1998-09", 15.5, -8), ("1999-12", 49.0, 8), ("2007-10", 99.7, 8),
           ("2008-11", 53.4, -8), ("2021-06", 162.0, 8), ("2026-06", 421.8, 8)]
    vals = dict((x.isoformat()[:7], y) for x, y in zip(xs, ys))
    for d, _, dy in pts:
        v = vals[d]
        note(ax, d, v, f"{d[:4]}.{d[5:]}\n{v:.1f}", dy=dy)
    ax.set_xlim(dt.date(1980, 6, 1), dt.date(2028, 6, 1))
    date_axis(ax, 5)
    unit(ax, "(2015년=100, 로그 눈금)")
    save(fig, "ch06-kr-long", "OECD 주가지수(한국, 전체 주식, 월). 미국 세인트루이스 연준 FRED에서 받음")


# 2. 주가와 경제의 흔들림 크기
def swing():
    kx, ky = load(KOSPI)
    kd = dict(zip(kx, ky))
    yx, yy = [], []
    for x in kx:
        prev = dt.date(x.year - 1, x.month, 1)
        if prev in kd:
            yx.append(x)
            yy.append((kd[x] / kd[prev] - 1) * 100)
    gx, gy = load("ecos_200Y102_10111_Q.csv")
    ax4, ay4 = [], []
    for i in range(3, len(gx)):
        p = 1.0
        for j in range(i - 3, i + 1):
            p *= 1 + gy[j] / 100
        ax4.append(gx[i] + dt.timedelta(days=75))
        ay4.append((p - 1) * 100)
    fig, ax = new(3.0)
    ax.axhline(0, color=K70, lw=0.6)
    ax.plot(yx, yy, color=K40, lw=1.1)
    ax.plot(ax4, ay4, color=K100, lw=1.6)
    label_end(ax, yx[-1], yy[-1], "KOSPI 1년 변화율", dy=6)
    label_end(ax, ax4[-1], ay4[-1], "실질 GDP 성장률", dy=-7)
    ax.set_ylim(-60, 230)
    ax.set_xlim(dt.date(2000, 6, 1), dt.date(2030, 6, 1))
    date_axis(ax, 5)
    unit(ax, "(%)")
    save(fig, "ch06-swing", ECOS + "(주식시장 KOSPI 월말 종가, 실질 GDP 계절조정 전기비를 4분기 누적)")


# 3. 사람들의 기분과 주가
def mood():
    cx, cy = load("ecos_511Y002_FME_99988_M.csv")
    kx, ky = load(KOSPI, start="2008-07-01")
    fig, (a1, a2) = new(3.6, nrows=2, sharex=True, gridspec_kw=dict(height_ratios=[1, 1]))
    a1.plot(kx, ky, color=K100, lw=1.2)
    log_axis(a1, [1000, 2000, 4000, 8000])
    a1.set_ylim(900, 10000)
    unit(a1, "KOSPI(월말, 로그 눈금)")
    a2.axhline(100, color=K70, lw=0.7, ls=(0, (3, 2)))
    a2.plot(cx, cy, color=K100, lw=1.2)
    a2.set_ylim(55, 140)
    unit(a2, "소비자심리지수(100 = 장기 평균)")
    cd = dict((x.isoformat()[:7], y) for x, y in zip(cx, cy))
    for d, dx, dy, ha in (("2008-12", 6, -2, "left"), ("2020-04", 0, -6, "center"), ("2022-07", 0, -6, "center"),
                          ("2009-10", 6, 2, "left")):
        note(a2, d, cd[d], f"{d[:4]}.{d[5:]} {cd[d]:g}", dx=dx, dy=dy, ha=ha)
    a2.set_xlim(dt.date(2008, 1, 1), dt.date(2027, 6, 1))
    date_axis(a2, 2)
    save(fig, "ch06-mood", ECOS + "(소비자동향조사, 주식시장)")


# 4. 사람과 돈이 몰리는 모습: 지수, 투자자 예탁금, 거래대금
def crowd_money():
    kx, ky = load(KOSPI, start="2005-01-01")
    dx, dy_ = load("ecos_901Y056_S23A_M.csv", start="2005-01-01", scale=1e-12)
    tx, ty = load("ecos_901Y014_1060000_M.csv", start="2005-01-01", scale=1e-9)
    fig, (a1, a2, a3) = new(4.4, nrows=3, sharex=True)
    a1.plot(kx, ky, color=K100, lw=1.2)
    log_axis(a1, [1000, 2000, 4000, 8000])
    a1.set_ylim(800, 10000)
    unit(a1, "KOSPI(월말, 로그 눈금)")
    a2.plot(dx, dy_, color=K100, lw=1.2)
    a2.set_ylim(0, 150)
    unit(a2, "투자자 예탁금(월말, 조 원)")
    a3.bar(tx, ty, width=28, color=K70, lw=0)
    a3.set_ylim(0, 1150)
    unit(a3, "KOSPI 거래대금(월 합계, 조 원)")
    a3.set_xlim(dt.date(2004, 10, 1), dt.date(2027, 3, 1))
    date_axis(a3, 2)
    save(fig, "ch06-crowd-money", ECOS + "(주식시장, 증시주변자금동향)")


# 5, 6. 지나고 나서 그어 본 엘리어트 파동: KOSPI 2002년 12월~2009년 6월
COUNT_A = [("2003-03", ""), ("2004-02", "1"), ("2004-07", "2"), ("2006-01", "3"), ("2006-06", "4"),
           ("2007-10", "5"), ("2008-01", "A"), ("2008-05", "B"), ("2009-02", "C")]
COUNT_B = [("2003-03", ""), ("2006-01", "1"), ("2006-06", "2"), ("2007-10", "3"), ("2009-02", "4")]
COUNT_C = [("2003-03", ""), ("2004-02", "1"), ("2004-07", "2"), ("2006-01", "3"), ("2006-06", "4"),
           ("2007-10", "5"), ("2008-01", "1"), ("2008-05", "2"), ("2008-11", "3"), ("2009-01", "4"),
           ("2009-02", "5")]


def draw_count(ax, count, title, label_dy=7):
    kx, ky = load(KOSPI, start="2002-12-01", end="2009-06-01")
    kd = dict((x.isoformat()[:7], y) for x, y in zip(kx, ky))
    ax.plot(kx, ky, color=K40, lw=1.0)
    px = [D(d) for d, _ in count]
    py = [kd[d] for d, _ in count]
    ax.plot(px, py, color=K100, lw=1.3)
    for i, (d, lab) in enumerate(count):
        if not lab:
            continue
        higher = py[i] > py[i - 1]
        ax.plot([px[i]], [py[i]], marker="o", ms=3, color=K100)
        ax.annotate(lab, (px[i], py[i]), xytext=(0, label_dy if higher else -label_dy),
                    textcoords="offset points", ha="center", va="bottom" if higher else "top",
                    fontsize=8, fontweight="bold")
    ax.set_ylim(400, 2400)
    ax.set_xlim(dt.date(2002, 10, 1), dt.date(2009, 8, 1))
    ax.set_title(title, loc="left", fontsize=8, pad=12)
    date_axis(ax, 1)


def count_a():
    fig, ax = new(2.9)
    draw_count(ax, COUNT_A, "해석 (가): 다섯 번 오르고 세 번 내림")
    kd = dict((x.isoformat()[:7], y) for x, y in zip(*load(KOSPI, start="2002-12-01")))
    ax.annotate(f"2003.03 {kd['2003-03']:,.0f}", (D("2003-03"), kd["2003-03"]), xytext=(4, -4),
                textcoords="offset points", ha="left", va="top", fontsize=7, color=K70)
    for d, dy in (("2007-10", 20), ("2009-02", -20)):
        ax.annotate(f"{d[:4]}.{d[5:]} {kd[d]:,.0f}", (D(d), kd[d]), xytext=(0, dy),
                    textcoords="offset points", ha="center", va="bottom" if dy > 0 else "top",
                    fontsize=7, color=K70)
    unit(ax, "KOSPI(월말)")
    save(fig, "ch06-count-a", ECOS + "(주식시장 KOSPI 월말 종가). 파동 이름표는 지나고 나서 그어 본 예")


def count_b():
    fig, (a1, a2) = new(4.4, nrows=2, sharex=True)
    draw_count(a1, COUNT_B, "해석 (나): 더 큰 상승의 1, 2, 3파와 4파")
    draw_count(a2, COUNT_C, "해석 (다): 하락도 다섯 개의 파동")
    unit(a1, "KOSPI(월말)")
    save(fig, "ch06-count-b", ECOS + "(주식시장 KOSPI 월말 종가). 파동 이름표는 지나고 나서 그어 본 예")


def main():
    kr_long()
    swing()
    mood()
    crowd_money()
    count_a()
    count_b()


if __name__ == "__main__":
    main()
