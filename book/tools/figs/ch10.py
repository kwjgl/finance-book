#!/usr/bin/env python3
"""10장 "집, 그리고 우리 집 계획" 통계 그래프. 실행: python3 book/tools/make_charts.py 10

받아 둔 자료(book/data/, 모두 2026-12-04에 받음):
  ecos_901Y062_P63AC_M.csv    주택매매가격지수(KB) 아파트, 전국 (2026.01=100, 한국은행 ECOS 4.4.1.1)
  ecos_901Y062_P63ACA_M.csv   주택매매가격지수(KB) 아파트(서울)
  ecos_901Y063_P64AC_M.csv    주택전세가격지수(KB) 아파트, 전국 (ECOS 4.4.1.2)
  ecos_901Y063_P64ACA_M.csv   주택전세가격지수(KB) 아파트(서울)
  ecos_901Y105_ALL_M.csv      주택건설인허가실적 전국(호). 그해 1월부터의 누계이므로 12월 값이 한 해 합계
  ecos_121Y006_BECBLA0302_M.csv   예금은행 주택담보대출 금리(신규취급액), 2장에서 받은 자료
  ecos_121Y006_BECBLA03041_M.csv  예금은행 전세자금대출 금리(신규취급액), 2장에서 받은 자료
  ecos_901Y009_0_M.csv        소비자물가지수 총지수(실질 집값 계산용)
  fred_LFWA64TTKRM647S.csv    한국 생산가능인구(15~64세, OECD 자료, FRED)
전세가율(매매가격 대비 전세가격 비율) 원자료는 KB와 한국부동산원 누리집에 있으나 이 환경에서 접속할 수 없어,
전세가격지수 ÷ 매매가격지수(2026년 1월 = 100)로 '비율이 오르내린 방향'만 그린다(ch10-jeonse-ratio).
월 주거비 비교 막대(ch10-monthly-cost)는 가상의 숫자로 계산한 값이다.
"""
import datetime as dt

from charts import *  # noqa: F401,F403
from charts import K100, K70, K40, K15, WHITE, STYLES, load, new, date_axis, label_end, unit, save, shade

ECOS = "한국은행 ECOS"
SALE = "ecos_901Y062_P63AC_M.csv"
SALE_SEOUL = "ecos_901Y062_P63ACA_M.csv"
JEONSE = "ecos_901Y063_P64AC_M.csv"
JEONSE_SEOUL = "ecos_901Y063_P64ACA_M.csv"


def yoy_series(name, start):
    xs, ys = load(name)
    ox, oy = [], []
    for i in range(12, len(xs)):
        if xs[i].isoformat() >= start:
            ox.append(xs[i])
            oy.append((ys[i] / ys[i - 12] - 1) * 100)
    return ox, oy


def rebase(xs, ys, base):
    b = dict(zip(xs, ys))[dt.date.fromisoformat(base)]
    return [y / b * 100 for y in ys]


# 1. 아파트값 상승률과 주택담보대출 금리
def price_rate():
    fig, (a1, a2) = new(3.7, nrows=2, sharex=True, gridspec_kw=dict(height_ratios=[1.4, 1]))
    px, py = yoy_series(SALE, "2001-09-01")
    a1.bar(px, py, width=31, color=[K70 if v >= 0 else K40 for v in py], lw=0)
    a1.axhline(0, color=K100, lw=0.6)
    a1.set_ylim(-14, 28)
    unit(a1, "(%) 전국 아파트 매매가격지수, 1년 전 대비")
    rx, ry = load("ecos_121Y006_BECBLA0302_M.csv")
    a2.plot(rx, ry, **STYLES[0])
    label_end(a2, rx[-1], ry[-1], "주택담보대출 금리")
    a2.set_ylim(0, 8)
    unit(a2, "(연 %, 예금은행 신규취급액)")
    a2.set_xlim(dt.date(2001, 9, 1), dt.date(2030, 6, 1))
    date_axis(a2, 5)
    save(fig, "ch10-price-rate", ECOS + "(주택매매가격지수(KB) 아파트, 예금은행 대출금리)")


# 2. 주택 인허가 실적(연간)
def permits():
    fig, ax = new(2.7)
    xs, ys = load("ecos_901Y105_ALL_M.csv")
    years, vals = [], []
    for x, y in zip(xs, ys):
        if x.month == 12:
            years.append(x.year)
            vals.append(y / 10000)
    bars = ax.bar(years, vals, color=K40, edgecolor=K100, lw=0.5, width=0.7)
    for b, yr, v in zip(bars, years, vals):
        if yr in (2008, 2015, 2025):
            ax.text(yr, v + 1.5, f"{v:.1f}", ha="center", va="bottom", fontsize=7.5)
    ax.set_xticks([2007, 2010, 2013, 2016, 2019, 2022, 2025])
    ax.set_ylim(0, 92)
    unit(ax, "(만 호, 한 해 동안 인허가를 받은 주택 수)")
    save(fig, "ch10-permits", ECOS + "(주택건설인허가실적, 전국)")


# 3. 생산가능인구(15~64세)
def working_age():
    fig, ax = new(2.6)
    xs, ys = load("fred_LFWA64TTKRM647S.csv")
    ys = [y / 1e6 for y in ys]
    ax.plot(xs, ys, **STYLES[0])
    i = ys.index(max(ys))
    ax.plot([xs[i]], [ys[i]], "o", color=K100, ms=3.5)
    ax.annotate(f"{xs[i].year}년 {xs[i].month}월 {ys[i]:,.1f}백만 명", (xs[i], ys[i]), xytext=(0, 8),
                textcoords="offset points", ha="center", fontsize=7.5)
    label_end(ax, xs[-1], ys[-1], f"{ys[-1]:,.1f}")
    ax.set_ylim(31, 38.5)
    ax.set_xlim(dt.date(1999, 1, 1), dt.date(2028, 6, 1))
    date_axis(ax, 5)
    unit(ax, "(백만 명)")
    save(fig, "ch10-working-age", "FRED(OECD 자료, 한국 15~64세 인구)")


# 4. 서울과 전국 아파트값(2000년 1월 = 100)
def seoul_national():
    fig, ax = new(2.9)
    for f, name, st, dy in ((SALE_SEOUL, "서울 아파트", STYLES[0], 0), (SALE, "전국 아파트", STYLES[1], 0)):
        xs, ys = load(f, start="2000-01-01")
        ys = rebase(xs, ys, "2000-01-01")
        ax.plot(xs, ys, **st)
        label_end(ax, xs[-1], ys[-1], name, dy=dy)
    ax.set_ylim(0, 550)
    ax.set_xlim(dt.date(2000, 1, 1), dt.date(2030, 6, 1))
    date_axis(ax, 5)
    unit(ax, "(2000년 1월 = 100, 매매가격지수(KB))")
    save(fig, "ch10-seoul-national", ECOS + "(주택매매가격지수(KB) 아파트, 전국과 서울)")


# 5. 아파트 매매가격지수와 전세가격지수
def jeonse_sale():
    fig, ax = new(2.9)
    for f, name, st, dy in ((SALE, "매매", STYLES[0], -5), (JEONSE, "전세", STYLES[1], 5)):
        xs, ys = load(f)
        ax.plot(xs, ys, **st)
        label_end(ax, xs[-1], ys[-1], name, dy=dy)
    ax.set_ylim(0, 120)
    ax.set_xlim(dt.date(1986, 1, 1), dt.date(2030, 6, 1))
    date_axis(ax, 5)
    unit(ax, "(2026년 1월 = 100, 전국 아파트)")
    save(fig, "ch10-jeonse-sale", ECOS + "(주택매매가격지수(KB), 주택전세가격지수(KB))")


# 6. 전세가격지수 ÷ 매매가격지수(전세가율의 방향)
def jeonse_ratio():
    fig, ax = new(2.9)
    for (fs, fj, name, st, dy) in ((SALE, JEONSE, "전국 아파트", STYLES[0], 6),
                                   (SALE_SEOUL, JEONSE_SEOUL, "서울 아파트", STYLES[1], -6)):
        sx, sy = load(fs)
        jx, jy = load(fj)
        r = [j / s * 100 for s, j in zip(sy, jy)]
        ax.plot(sx, r, **st)
        label_end(ax, sx[-1], r[-1], name, dy=dy)
    ax.axhline(100, color=K40, lw=0.8, ls=(0, (1, 1.5)))
    ax.set_ylim(50, 150)
    ax.set_xlim(dt.date(1986, 1, 1), dt.date(2031, 6, 1))
    date_axis(ax, 5)
    unit(ax, "(전세가격지수 ÷ 매매가격지수 × 100, 2026년 1월 = 100)")
    save(fig, "ch10-jeonse-ratio", ECOS + "(주택매매가격지수(KB), 주택전세가격지수(KB))로 계산")


# 7. 전셋값 상승률과 전세자금대출 금리
def jeonse_rate():
    fig, (a1, a2) = new(3.6, nrows=2, sharex=True, gridspec_kw=dict(height_ratios=[1.4, 1]))
    px, py = yoy_series(JEONSE, "2015-01-01")
    a1.bar(px, py, width=25, color=[K70 if v >= 0 else K40 for v in py], lw=0)
    a1.axhline(0, color=K100, lw=0.6)
    a1.set_ylim(-15, 16)
    unit(a1, "(%) 전국 아파트 전세가격지수, 1년 전 대비")
    rx, ry = load("ecos_121Y006_BECBLA03041_M.csv")
    a2.plot(rx, ry, **STYLES[0])
    label_end(a2, rx[-1], ry[-1], "전세자금대출 금리")
    a2.set_ylim(0, 6.5)
    unit(a2, "(연 %, 예금은행 신규취급액)")
    a2.set_xlim(dt.date(2015, 1, 1), dt.date(2029, 9, 1))
    date_axis(a2, 2)
    save(fig, "ch10-jeonse-rate", ECOS + "(주택전세가격지수(KB) 아파트, 예금은행 대출금리)")


# 8. 실질 아파트값과 꼭대기(장기 주기설 노트)
def real_price():
    fig, ax = new(3.0)
    cx, cy = load("ecos_901Y009_0_M.csv")
    cpi = dict(zip(cx, cy))
    base = cpi[dt.date(2026, 1, 1)]
    for f, name, st, dy in ((SALE_SEOUL, "서울 아파트", STYLES[0], 4), (SALE, "전국 아파트", STYLES[1], -4)):
        xs, ys = load(f)
        r = [y / cpi[x] * base for x, y in zip(xs, ys)]
        ax.plot(xs, r, **st)
        label_end(ax, xs[-1], r[-1], name, dy=dy)
    peaks = [("1991-04-01", "1991.4"), ("2008-05-01", "2008.5"), ("2021-12-01", "2021.12")]
    for d, lab in peaks:
        x = dt.date.fromisoformat(d)
        ax.axvline(x, color=K40, lw=0.8, ls=(0, (3, 2)))
        ax.text(x, 139, lab, ha="center", va="bottom", fontsize=7, color=K70,
                bbox=dict(facecolor=WHITE, edgecolor="none", pad=0.5))
    ax.set_ylim(0, 150)
    ax.set_xlim(dt.date(1986, 1, 1), dt.date(2031, 6, 1))
    date_axis(ax, 5)
    unit(ax, "(물가를 뺀 매매가격지수, 2026년 1월 = 100)")
    save(fig, "ch10-real-price", ECOS + "(주택매매가격지수(KB) 아파트 ÷ 소비자물가지수)")


# 9. 세 가지 선택의 월 주거비(가상)
def monthly_cost():
    fig, ax = new(2.9)
    names = ["월세\n보증금 5천만 원\n월세 110만 원", "전세\n보증금 3억 원\n대출 1억 8천만 원", "매매\n집값 5억 원\n대출 3억 4천만 원"]
    pay = [110, 60, 127.5]        # 월세, 대출 이자
    opp = [12.5, 30, 40]          # 묶인 자기 돈의 예금 이자(연 3%)
    hold = [0, 0, 10]             # 세금, 수선비 등 보유 비용
    ax.bar(names, pay, color=K70, edgecolor=K100, lw=0.6, width=0.55)
    ax.bar(names, opp, bottom=pay, color=K15, edgecolor=K100, lw=0.6, width=0.55)
    ax.bar(names, hold, bottom=[p + o for p, o in zip(pay, opp)], color=WHITE, edgecolor=K100, lw=0.6,
           width=0.55, hatch="////")
    for i, (p, o, h) in enumerate(zip(pay, opp, hold)):
        ax.text(i, p / 2, f"{p:g}", ha="center", va="center", fontsize=7.5, color=WHITE)
        ax.text(i, p + o / 2, f"{o:g}", ha="center", va="center", fontsize=7.5)
        ax.text(i, p + o + h + 4, f"합계 {p + o + h:g}만 원", ha="center", va="bottom", fontsize=7.5, weight="bold")
    ax.text(-0.45, 238, "짙은 칸: 월세나 대출 이자\n옅은 칸: 묶인 자기 돈의 예금 이자(연 3%)\n빗금 칸: 세금과 수선비",
            ha="left", va="top", fontsize=7)
    ax.set_ylim(0, 240)
    ax.set_xlim(-0.5, 2.5)
    unit(ax, "(만 원, 한 달 기준)")
    save(fig, "ch10-monthly-cost", "가상의 숫자로 계산(대출 이자율 전세 연 4%, 매매 연 4.5%)")


def main():
    price_rate()
    permits()
    working_age()
    seoul_national()
    jeonse_sale()
    jeonse_ratio()
    jeonse_rate()
    real_price()
    monthly_cost()


if __name__ == "__main__":
    main()
