#!/usr/bin/env python3
"""9장 "투자를 시작하기 전에" 통계 그래프. 실행: python3 book/tools/make_charts.py 09

받아 둔 자료(book/data/, 한국은행 ECOS):
  ecos_802Y001_0001000_D.csv   KOSPI지수(일별 종가). 1995년 1월부터. 월말 값과 연말 값으로 바꾸어 쓴다.
                               2026년 12월은 달이 끝나지 않았으므로 월말 계산에서 뺀다.
  ecos_121Y002_BEABAA211_M.csv 예금은행 정기예금 금리(신규취급액, 월별, 2000년부터)
코스피는 배당을 뺀 가격 지수이고, 세금과 수수료도 빼지 않았다.
복리, 수수료 그림 세 개는 가상의 수익률로 계산한 값이다(실제 상품이나 지수의 수익률이 아니다).
"""
import csv
import datetime as dt
import os

from charts import *  # noqa: F401,F403
from charts import K100, K70, K40, K15, WHITE, DATA, new, label_end, unit, save

ECOS = "한국은행 ECOS"


def _read(name):
    out = []
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        for r in csv.DictReader(f):
            try:
                out.append((dt.date.fromisoformat(r["date"]), float(r["value"])))
            except ValueError:
                pass
    return out


def kospi_month_end():
    """(연, 월) 순서의 월말 코스피 목록. 끝나지 않은 2026년 12월은 뺀다."""
    me = {}
    for d, v in _read("ecos_802Y001_0001000_D.csv"):
        me[(d.year, d.month)] = v
    me.pop((2026, 12), None)
    keys = sorted(me)
    return keys, [me[k] for k in keys]


def kospi_year_end():
    ye = {}
    for d, v in _read("ecos_802Y001_0001000_D.csv"):
        ye[d.year] = v
    return ye


def deposit_rate():
    return {(d.year, d.month): v for d, v in _read("ecos_121Y002_BEABAA211_M.csv")}


# 1. 코스피 연간 변화율과 정기예금 금리
def kospi_years():
    ye = kospi_year_end()
    years = list(range(1996, 2026))
    ch = [(ye[y] / ye[y - 1] - 1) * 100 for y in years]
    dep = deposit_rate()
    dy = list(range(2000, 2026))
    dv = [sum(dep[(y, m)] for m in range(1, 13)) / 12 for y in dy]
    fig, ax = new(3.2)
    ax.bar(years, ch, width=0.7, color=[K70 if c >= 0 else WHITE for c in ch], edgecolor=K100, lw=0.6)
    ax.plot(dy, dv, color=K100, lw=1.6, marker="o", ms=2.5)
    ax.axhline(0, color=K100, lw=0.6)
    for y, c in zip(years, ch):
        if y in (1997, 1999, 2000, 2008, 2025):
            ax.annotate(f"{c:+.1f}%", (y, c), xytext=(0, 4 if c > 0 else -4), textcoords="offset points",
                        ha="center", va="bottom" if c > 0 else "top", fontsize=7, color=K100)
    label_end(ax, 2025.3, dv[-1], "정기예금 금리(연평균)", dy=-8)
    ax.set_ylim(-65, 95)
    ax.set_xlim(1995, 2030)
    ax.set_xticks([1996, 2000, 2005, 2010, 2015, 2020, 2025])
    unit(ax, "(%)")
    save(fig, "ch09-kospi-years", ECOS + "(KOSPI지수 일별 종가의 연말 값, 정기예금 금리 신규취급액)")


# 2. 보유 기간별 코스피 연평균 변화율의 범위
def holding_range():
    keys, vals = kospi_month_end()
    periods = [1, 5, 10, 20]
    stats = []
    for yrs in periods:
        n = yrs * 12
        rs = [((vals[i + n] / vals[i]) ** (1 / yrs) - 1) * 100 for i in range(len(vals) - n)]
        stats.append((min(rs), max(rs), sum(r < 0 for r in rs) / len(rs) * 100, len(rs)))
    fig, ax = new(3.0)
    xs = list(range(len(periods)))
    top = 80
    for x, (lo, hi, neg, n) in zip(xs, stats):
        shown = min(hi, top)
        ax.add_patch(matplotlib_rect(x - 0.2, lo, 0.4, shown - lo))
        if hi > top:
            ax.plot([x - 0.2, x - 0.07, x + 0.07, x + 0.2], [top - 4, top, top - 8, top - 4], color=WHITE, lw=3)
            ax.text(x, top + 3, f"최고 {hi:+.1f}%(위쪽 생략)", fontsize=7, ha="center", va="bottom")
        else:
            ax.text(x, hi + 3, f"최고 {hi:+.1f}%", fontsize=7, ha="center", va="bottom")
        ax.text(x, lo - 3, f"최저 {lo:+.1f}%", fontsize=7, ha="center", va="top")
        ax.text(x, -86, f"손실 구간 {neg:.0f}%", fontsize=7, ha="center", color=K70)
    ax.axhline(0, color=K100, lw=0.6)
    ax.set_xticks(xs)
    ax.set_xticklabels([f"{p}년 보유" for p in periods])
    ax.set_xlim(-0.6, 3.6)
    ax.set_ylim(-92, 95)
    unit(ax, "(연평균 변화율, %)")
    save(fig, "ch09-holding-range",
         ECOS + "(KOSPI지수 월말 값, 1995년 1월~2026년 11월에 시작하고 끝나는 모든 기간). 배당, 세금, 수수료 제외")


def matplotlib_rect(x, y, w, h):
    from matplotlib.patches import Rectangle
    return Rectangle((x, y), w, h, facecolor=K15, edgecolor=K100, lw=0.8)


# 3. 복리 곡선과 72의 법칙 (가상의 수익률)
def compound():
    fig, ax = new(3.1)
    years = list(range(0, 41))
    items = [(2, dict(color=K40, lw=1.6, ls="-")), (5, dict(color=K70, lw=1.3, ls=(0, (4, 2)))),
             (8, dict(color=K100, lw=1.6, ls="-"))]
    for r, st in items:
        v = [1000 * (1 + r / 100) ** t for t in years]
        ax.plot(years, v, **st)
        label_end(ax, 40, v[-1], f"연 {r}%  {v[-1]:,.0f}만 원", dy=0)
        d = 72 / r
        if d <= 40:
            k = 1
            while d * k <= 40:
                yv = 1000 * (1 + r / 100) ** (d * k)
                ax.plot([d * k], [yv], marker="o", ms=3.5, color=K100, mfc=WHITE if r != 8 else K100, mew=0.8)
                k += 1
    ax.axhline(2000, color=K40, lw=0.6, ls=(0, (1, 1.5)))
    ax.text(0.5, 2150, "두 배(2,000만 원)", fontsize=7, color=K70)
    ax.set_xlim(0, 52)
    ax.set_ylim(0, 23000)
    ax.set_xticks([0, 9, 14.4, 20, 30, 36, 40])
    ax.set_xticklabels(["0", "9", "14.4", "20", "30", "36", "40년"])
    ax.yaxis.set_major_formatter(matplotlib_fmt())
    unit(ax, "(만 원)")
    save(fig, "ch09-compound", "가상의 예: 1,000만 원을 연 2%, 5%, 8% 복리로 굴린 값. 점은 72의 법칙으로 구한 두 배 시점")


def matplotlib_fmt():
    from matplotlib.ticker import FuncFormatter
    return FuncFormatter(lambda v, _: f"{v:,.0f}")


def fv_monthly(pay, annual, months):
    r = annual / 12
    out, bal = [0.0], 0.0
    for _ in range(months):
        bal = bal * (1 + r) + pay
        out.append(bal)
    return out


# 4. 수수료 1%가 30년 뒤 만드는 차이: 매달 30만 원 (가상의 수익률)
def fee_paths():
    months = 360
    a = fv_monthly(30, 0.05, months)
    b = fv_monthly(30, 0.04, months)
    paid = [30 * m for m in range(months + 1)]
    xs = [m / 12 for m in range(months + 1)]
    fig, ax = new(3.0)
    ax.fill_between(xs, b, a, color=K15, lw=0)
    ax.plot(xs, a, color=K100, lw=1.6)
    ax.plot(xs, b, color=K70, lw=1.3, ls=(0, (4, 2)))
    ax.plot(xs, paid, color=K40, lw=1.2)
    label_end(ax, 30, a[-1], f"비용 뺀 수익률 연 5%  {a[-1]:,.0f}만 원", dy=4)
    label_end(ax, 30, b[-1], f"연 4%(비용 1%p 더)  {b[-1]:,.0f}만 원", dy=-3)
    label_end(ax, 30, paid[-1], f"넣은 돈  {paid[-1]:,.0f}만 원", dy=-2)
    ax.set_xlim(0, 46)
    ax.set_ylim(0, 27000)
    ax.set_xticks([0, 5, 10, 15, 20, 25, 30])
    ax.set_xticklabels(["0", "5", "10", "15", "20", "25", "30년"])
    ax.yaxis.set_major_formatter(matplotlib_fmt())
    unit(ax, "(만 원)")
    save(fig, "ch09-fee-paths", "가상의 예: 매달 30만 원씩 30년, 월복리로 계산. 세금 제외")


# 5. 비용 수준별 30년 뒤 금액: 1,000만 원 한 번에 (가상의 수익률 연 5%에서 비용을 뺌)
def fee_bars():
    fees = [0, 0.25, 0.5, 1.0, 1.5, 2.0]
    vals = [1000 * (1 + (5 - f) / 100) ** 30 for f in fees]
    fig, ax = new(2.9)
    labels = [f"{f:g}%" for f in fees]
    fills = [K15, K15, K15, K70, K15, K15]
    bars = ax.bar(labels, vals, color=fills, edgecolor=K100, lw=0.6, width=0.6)
    for bb, v in zip(bars, vals):
        ax.text(bb.get_x() + bb.get_width() / 2, v + 80, f"{v:,.0f}", ha="center", va="bottom", fontsize=7.5)
    ax.set_ylim(0, 5000)
    ax.set_xlabel("해마다 빠지는 비용(연 %)", fontsize=7.5, color=K70)
    ax.yaxis.set_major_formatter(matplotlib_fmt())
    unit(ax, "(30년 뒤, 만 원)")
    save(fig, "ch09-fee-bars", "가상의 예: 1,000만 원, 비용을 빼기 전 수익률 연 5%, 30년 복리. 세금 제외")


# 6. 한 번에 넣기와 12개월 나눠 넣기: 코스피로 계산
def lump_dca():
    keys, vals = kospi_month_end()
    dep = deposit_rate()
    xs, diff = [], []
    for i, k in enumerate(keys):
        if k < (2000, 1) or i + 12 >= len(keys):
            continue
        lump = 1200 * vals[i + 12] / vals[i]
        units, cash = 0.0, 1200.0
        for j in range(12):
            units += 100 / vals[i + j]
            cash -= 100
            cash *= 1 + dep[keys[i + j]] / 100 / 12
        dca = units * vals[i + 12] + cash
        xs.append(dt.date(k[0], k[1], 1))
        diff.append((lump - dca) / 1200 * 100)
    fig, ax = new(3.0)
    ax.bar(xs, diff, width=31, color=[K70 if d >= 0 else K40 for d in diff], lw=0)
    ax.axhline(0, color=K100, lw=0.6)
    wins = sum(d > 0 for d in diff)
    ax.text(dt.date(2000, 6, 1), 88, "한 번에 넣기가 더 남음", fontsize=7, color=K70)
    ax.text(dt.date(2000, 6, 1), -48, "나눠 넣기가 더 남음", fontsize=7, color=K70)
    ax.set_ylim(-55, 105)
    ax.set_xlim(dt.date(1999, 6, 1), dt.date(2026, 6, 1))
    import matplotlib.dates as mdates
    ax.xaxis.set_major_locator(mdates.YearLocator(5))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    unit(ax, "(1년 뒤 차이, 넣은 돈 1,200만 원 대비 %p)")
    print(f"  한 번에 넣기가 이긴 달 {wins}/{len(diff)}, 최대 {max(diff):.1f}, 최소 {min(diff):.1f}")
    save(fig, "ch09-lump-dca",
         ECOS + "(KOSPI지수 월말 값, 정기예금 금리). 시작 달 2000년 1월~2025년 11월, 배당, 세금, 수수료 제외")


def main():
    kospi_years()
    holding_range()
    compound()
    fee_paths()
    fee_bars()
    lump_dca()
