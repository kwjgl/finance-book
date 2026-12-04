#!/usr/bin/env python3
"""2장 "금리: 돈의 가격" 통계 그래프. 실행: python3 book/tools/make_charts.py 02

받아 둔 자료(book/data/, 모두 한국은행 ECOS, 월별):
  ecos_722Y001_0101000_M.csv   한국은행 기준금리 (월말 값)
  ecos_721Y001_2010000_M.csv   CD(91일) 금리
  ecos_721Y001_50x0000_M.csv   국고채 금리 (5030000 1년, 5020000 3년, 5040000 5년, 5050000 10년, 5060000 20년, 5070000 30년)
  ecos_121Y006_BECBLA0302_M.csv     예금은행 주택담보대출 금리(신규취급액)
  ecos_121Y006_BECBLA030201_M.csv   고정형 주택담보대출,  ..._030202 변동형
  ecos_121Y006_BECBLA03041_M.csv    전세자금대출,  ..._03051 일반신용대출
  ecos_121Y002_BEABAA211_M.csv      예금은행 정기예금 금리(신규취급액)
  ecos_901Y009_0_M.csv              소비자물가지수 총지수
상환액 그림 두 개(월 상환액 막대, 상환 방식 비교)는 가상의 대출로 계산한 값이다.
"""
import datetime as dt

from charts import *  # noqa: F401,F403
from charts import K100, K70, K40, K15, WHITE, STYLES, load, new, date_axis, label_end, unit, save

ECOS = "한국은행 ECOS"


def series(name, start="2000-01-01", end=None):
    return load(name, start=start, end=end)


def cpi_yoy(start="2000-01-01"):
    xs, ys = load("ecos_901Y009_0_M.csv", start="1999-01-01")
    out_x, out_y = [], []
    for i in range(12, len(xs)):
        if xs[i].isoformat() >= start:
            out_x.append(xs[i])
            out_y.append((ys[i] / ys[i - 12] - 1) * 100)
    return out_x, out_y


def pmt(principal, annual, months):
    r = annual / 12
    return principal * r * (1 + r) ** months / ((1 + r) ** months - 1)


# 1. 기준금리, 국고채 3년, 주택담보대출 금리
def three_rates():
    fig, ax = new(3.1)
    items = [("ecos_721Y001_5020000_M.csv", "국고채 3년", STYLES[1]),
             ("ecos_121Y006_BECBLA0302_M.csv", "주택담보대출", STYLES[0]),
             ("ecos_722Y001_0101000_M.csv", "기준금리", dict(color=K40, lw=1.6, ls="-"))]
    for f, name, st in items:
        xs, ys = series(f)
        if f.startswith("ecos_722"):
            ax.step(xs, ys, where="post", **st)
        else:
            ax.plot(xs, ys, **st)
        dy = {"국고채 3년": 5, "주택담보대출": 4, "기준금리": -6}[name]
        label_end(ax, xs[-1], ys[-1], name, dy=dy)
    ax.set_ylim(0, 10)
    ax.set_xlim(dt.date(2000, 1, 1), dt.date(2029, 6, 1))
    date_axis(ax, 5)
    unit(ax, "(연 %)")
    save(fig, "ch02-three-rates", ECOS + "(기준금리, 시장금리, 예금은행 대출금리 신규취급액)")


# 2. 명목금리와 실질금리: 정기예금 금리, 소비자물가 상승률, 그 차이
def real_rate():
    fig, (a1, a2) = new(3.6, nrows=2, sharex=True, gridspec_kw=dict(height_ratios=[1.6, 1]))
    dx, dy = series("ecos_121Y002_BEABAA211_M.csv")
    cx, cy = cpi_yoy()
    a1.plot(dx, dy, **STYLES[0])
    a1.plot(cx, cy, **STYLES[1])
    label_end(a1, dx[-1], dy[-1], "정기예금 금리", dy=5)
    label_end(a1, cx[-1], cy[-1], "물가상승률", dy=-5)
    a1.set_ylim(-1, 8)
    unit(a1, "(%)")
    cmap = dict(zip(cx, cy))
    rx = [x for x in dx if x in cmap]
    ry = [d - cmap[x] for x, d in zip(dx, dy) if x in cmap]
    a2.bar(rx, ry, width=31, color=[K70 if v >= 0 else K40 for v in ry], lw=0)
    a2.axhline(0, color=K100, lw=0.6)
    a2.set_ylim(-4.5, 6)
    unit(a2, "(%p) 실질금리 = 정기예금 금리 - 물가상승률")
    a2.set_xlim(dt.date(2000, 1, 1), dt.date(2029, 6, 1))
    date_axis(a2, 5)
    save(fig, "ch02-real-rate", ECOS + "(정기예금 금리 신규취급액, 소비자물가지수)")


# 3. 기준금리와 물가상승률
def policy_and_inflation():
    fig, ax = new(3.0)
    bx, by = series("ecos_722Y001_0101000_M.csv")
    cx, cy = cpi_yoy()
    ax.plot(cx, cy, **STYLES[1])
    ax.step(bx, by, where="post", **STYLES[0])
    ax.axhline(2, color=K40, lw=0.8, ls=(0, (1, 1.5)))
    label_end(ax, dt.date(2026, 11, 1), 2, "물가안정목표 2%", dy=-6, color=K70)
    label_end(ax, bx[-1], by[-1], "기준금리", dy=5)
    label_end(ax, cx[-1], cy[-1], "물가상승률", dy=-1)
    ax.set_ylim(-0.5, 7)
    ax.set_xlim(dt.date(2000, 1, 1), dt.date(2029, 6, 1))
    date_axis(ax, 5)
    unit(ax, "(%)")
    save(fig, "ch02-policy-inflation", ECOS + "(기준금리, 소비자물가지수 전년 동월 대비)")


# 4. 기준금리, CD 91일, 국고채 3년 (2019년부터 확대)
def market_rates():
    fig, ax = new(3.0)
    s = "2019-01-01"
    items = [("ecos_721Y001_5020000_M.csv", "국고채 3년", STYLES[1], 6),
             ("ecos_721Y001_2010000_M.csv", "CD 91일", STYLES[3], -1),
             ("ecos_722Y001_0101000_M.csv", "기준금리", STYLES[0], -7)]
    for f, name, st, dy in items:
        xs, ys = series(f, start=s)
        if f.startswith("ecos_722"):
            ax.step(xs, ys, where="post", **st)
        else:
            ax.plot(xs, ys, **st)
        label_end(ax, xs[-1], ys[-1], name, dy=dy)
    ax.set_ylim(0, 4.5)
    ax.set_xlim(dt.date(2019, 1, 1), dt.date(2027, 9, 1))
    date_axis(ax, 1, "%y")
    unit(ax, "(연 %, 가로축은 연도 뒤 두 자리)")
    save(fig, "ch02-market-rates", ECOS + "(기준금리, 시장금리)")


# 5. 대출 종류별 금리: 주택담보, 전세자금, 일반신용
def loan_types():
    fig, ax = new(3.0)
    s = "2015-01-01"
    items = [("ecos_121Y006_BECBLA03051_M.csv", "일반신용대출", STYLES[0], 0),
             ("ecos_121Y006_BECBLA0302_M.csv", "주택담보대출", STYLES[1], 5),
             ("ecos_121Y006_BECBLA03041_M.csv", "전세자금대출", STYLES[2], -5)]
    for f, name, st, dy in items:
        xs, ys = series(f, start=s)
        ax.plot(xs, ys, **st)
        label_end(ax, xs[-1], ys[-1], name, dy=dy)
    ax.set_ylim(0, 9)
    ax.set_xlim(dt.date(2015, 1, 1), dt.date(2028, 9, 1))
    date_axis(ax, 2)
    unit(ax, "(연 %, 예금은행 신규취급액)")
    save(fig, "ch02-loan-types", ECOS + "(예금은행 대출금리 신규취급액)")


# 6. 고정형과 변동형 주택담보대출 금리
def fixed_variable():
    fig, ax = new(2.9)
    s = "2013-01-01"
    fx, fy = series("ecos_121Y006_BECBLA030201_M.csv", start=s)
    vx, vy = series("ecos_121Y006_BECBLA030202_M.csv", start=s)
    ax.plot(fx, fy, **STYLES[0])
    ax.plot(vx, vy, **STYLES[1])
    label_end(ax, fx[-1], fy[-1], "고정형", dy=5)
    label_end(ax, vx[-1], vy[-1], "변동형", dy=-5)
    ax.set_ylim(1.5, 6)
    ax.set_xlim(dt.date(2013, 1, 1), dt.date(2027, 12, 1))
    date_axis(ax, 2)
    unit(ax, "(연 %, 예금은행 신규취급액)")
    save(fig, "ch02-fixed-variable", ECOS + "(예금은행 주택담보대출 금리, 고정형과 변동형)")


# 7. 금리별 월 상환액(가상: 3억 원, 30년, 원리금균등)
def payment_bars():
    fig, ax = new(2.7)
    rates = [3, 4, 5, 6]
    vals = [pmt(3e8, r / 100, 360) / 10000 for r in rates]
    fills = [K15, K40, K70, K100]
    bars = ax.bar([f"연 {r}%" for r in rates], vals, color=fills, width=0.6, edgecolor=K100, lw=0.6)
    for b, v in zip(bars, vals):
        ax.text(b.get_x() + b.get_width() / 2, v + 4, f"{v:,.1f}만 원", ha="center", va="bottom", fontsize=7.5)
    ax.set_ylim(0, 210)
    unit(ax, "(만 원)")
    save(fig, "ch02-payment-bars", "가상의 대출 3억 원, 30년, 원리금균등 상환으로 계산")


# 8. 원리금균등과 원금균등의 월 상환액(가상: 3억 원, 연 4%, 30년)
def amort_paths():
    fig, ax = new(2.9)
    P, a, n = 3e8, 0.04, 360
    r = a / 12
    m = pmt(P, a, n)
    months = list(range(1, n + 1))
    ann = [m / 10000] * n
    eq = [(P / n + (P - P / n * (k - 1)) * r) / 10000 for k in months]
    ax.plot(months, ann, **STYLES[0])
    ax.plot(months, eq, **STYLES[1])
    label_end(ax, n, ann[-1], "원리금균등", dy=6)
    label_end(ax, n, eq[-1], "원금균등", dy=-2)
    ax.set_xlim(0, 420)
    ax.set_xticks([1, 60, 120, 180, 240, 300, 360])
    ax.set_xticklabels(["1회", "60회\n(5년)", "120회\n(10년)", "180회\n(15년)", "240회\n(20년)", "300회\n(25년)",
                        "360회\n(30년)"])
    ax.set_ylim(0, 200)
    unit(ax, "(만 원)")
    save(fig, "ch02-amort-paths", "가상의 대출 3억 원, 연 4%, 30년으로 계산")


# 9. 원리금균등 상환액 안의 이자와 원금
def amort_split():
    fig, ax = new(2.7)
    P, a, n = 3e8, 0.04, 360
    r = a / 12
    m = pmt(P, a, n)
    bal, rows = P, {}
    for k in range(1, n + 1):
        it = bal * r
        rows[k] = (it, m - it)
        bal -= m - it
    picks = [1, 60, 120, 180, 240, 300, 360]
    labels = [f"{k}회" for k in picks]
    ints = [rows[k][0] / 10000 for k in picks]
    prs = [rows[k][1] / 10000 for k in picks]
    ax.bar(labels, prs, color=K15, edgecolor=K100, lw=0.6, width=0.6)
    ax.bar(labels, ints, bottom=prs, color=K70, edgecolor=K100, lw=0.6, width=0.6)
    for i, (p, it) in enumerate(zip(prs, ints)):
        ax.text(i, p / 2, f"{p:.0f}", ha="center", va="center", fontsize=7)
        if it > 8:
            ax.text(i, p + it / 2, f"{it:.0f}", ha="center", va="center", fontsize=7, color=WHITE)
    ax.text(6.95, 172, "짙은 칸: 이자   옅은 칸: 원금", ha="right", va="top", fontsize=7.5)
    ax.set_ylim(0, 180)
    ax.set_xlim(-0.6, 7.0)
    unit(ax, "(만 원, 회차별 월 상환액 143.2만 원의 구성)")
    save(fig, "ch02-amort-split", "가상의 대출 3억 원, 연 4%, 30년, 원리금균등 상환으로 계산")


# 10. 국고채 수익률 곡선 세 시점
def yield_curves():
    fig, ax = new(2.9)
    codes = [("5030000", 1), ("5020000", 3), ("5040000", 5), ("5050000", 10), ("5060000", 20), ("5070000", 30)]
    dates = [("2020-08-01", "2020년 8월", STYLES[2]), ("2022-12-01", "2022년 12월", STYLES[1]),
             ("2026-10-01", "2026년 10월", STYLES[0])]
    for d, name, st in dates:
        xs, ys = [], []
        for c, yr in codes:
            _, v = load(f"ecos_721Y001_{c}_M.csv", start=d, end=d)
            xs.append(yr)
            ys.append(v[0])
        ax.plot(xs, ys, marker="o", ms=3, **st)
        label_end(ax, xs[-1], ys[-1], name, dy={"2022년 12월": -5, "2026년 10월": 3}.get(name, 0))
    ax.set_xticks([1, 3, 5, 10, 20, 30])
    ax.set_xticklabels(["1년", "3년", "5년", "10년", "20년", "30년"])
    ax.set_xlim(0, 38)
    ax.set_ylim(0, 5)
    ax.set_xlabel("만기", fontsize=7.5, color=K70)
    unit(ax, "(연 %, 월별 값)")
    save(fig, "ch02-yield-curves", ECOS + "(국고채 만기별 금리)")


# 11. 장단기 금리차: 국고채 10년 - 국고채 3년
def term_spread():
    fig, ax = new(2.9)
    x10, y10 = series("ecos_721Y001_5050000_M.csv")
    m3 = dict(zip(*series("ecos_721Y001_5020000_M.csv")))
    xs = [x for x in x10 if x in m3]
    ys = [v - m3[x] for x, v in zip(x10, y10) if x in m3]
    ax.fill_between(xs, ys, 0, where=[v < 0 for v in ys], color=K100, lw=0, step="mid")
    ax.plot(xs, ys, **STYLES[0])
    ax.axhline(0, color=K100, lw=0.7)
    ax.set_ylim(-0.3, 2.0)
    ax.set_xlim(dt.date(2000, 10, 1), dt.date(2027, 6, 1))
    date_axis(ax, 5)
    unit(ax, "(%p, 국고채 10년 - 국고채 3년)")
    save(fig, "ch02-term-spread", ECOS + "(국고채 3년, 10년 금리)")


def main():
    three_rates()
    real_rate()
    policy_and_inflation()
    market_rates()
    loan_types()
    fixed_variable()
    payment_bars()
    amort_paths()
    amort_split()
    yield_curves()
    term_spread()


if __name__ == "__main__":
    main()
