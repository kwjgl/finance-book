#!/usr/bin/env python3
"""8장 "자산의 지도" 통계 그래프. 실행: python3 book/tools/make_charts.py 08

한국 생활자 기준 자산 수익률을 받아 둔 공개 통계로 직접 계산한다(모두 원화, 세금과 수수료 전).
받아 둔 자료(book/data/):
  한국은행 ECOS
    ecos_121Y002_BEABAA211_M.csv     예금은행 정기예금 금리(신규취급액, 월)
    ecos_721Y001_5020000_M.csv       국고채(3년) 금리(월평균)
    ecos_802Y001_0001000_D.csv       KOSPI 지수(일별 종가). 12월 평균을 쓴다
    ecos_731Y004_0000001_0000100_M.csv  원/미국달러 매매기준율(월평균)
    ecos_902Y003_040101_M.csv        국제상품가격 금(달러/트로이온스, 월평균, 원자료 IMF)
    ecos_901Y093_H69B_R70A_M.csv     한국부동산원 유형별 주택매매가격지수 아파트 전국(기준 2021.06, 2003.11~2025.03)
    ecos_901Y149_01_a0_M.csv         같은 지수(기준 2026.06, 2021.06~). 2025년 1월부터는 이 지수의 변화율로 이어 붙인다
    ecos_901Y009_0_M.csv             소비자물가지수 총지수
  미국 FRED
    fred_SPASTT01USM661N.csv         OECD 미국 주가지수(2015 = 100, 월평균)

계산 방법(본문 8.2.1 노트와 같다):
  - 시장 가격(코스피, 미국 주식, 금, 달러)은 각 해 12월 평균끼리 비교한다. 미국 주가지수와 금 값이
    월평균으로만 공개되므로 모든 자산에 같은 잣대를 쓰려는 것이다. 배당은 넣지 않았다(가격만).
  - 아파트는 12월 지수끼리 비교한다(임대 수입, 세금, 거래 비용 없음).
  - 예금은 전년 12월 정기예금 금리를 그해 수익률로 본다(1년 만기, 세전).
  - 국채는 전년 12월 국고채 3년 금리로 산 만기 3년 채권(연 1회 이자)을 1년 뒤 그해 12월 3년 금리로
    판다고 보고 이자와 값의 변화를 더한 근사값이다(실제 채권 지수가 아니다).
  - 원화로 본 미국 주식 = (1 + 달러 기준 지수 변화율) × (1 + 원/달러 변화율) - 1.
한국 기준순환일(정점, 저점)은 5장 ch05.py 의 KR_CONTRACTIONS 와 같다(국가데이터처 공표).
나눠 담은 바구니의 비율은 설명을 위한 가상의 예이다.
"""
import datetime as dt
import math

from charts import *  # noqa: F401,F403
from charts import K100, K70, K40, K15, WHITE, STYLES, load, new, date_axis, label_end, unit, save, shade
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib.patches import Rectangle  # noqa: E402

ECOS = "한국은행 ECOS"
Y0, Y1 = 2006, 2025

ASSETS = ["예금", "국채", "코스피", "미국주식", "금", "달러", "아파트"]
# 그림 안에서 쓸 이름(칸이 좁으므로 짧게)
SHORT = {"예금": "예금", "국채": "국채", "코스피": "코스피", "미국주식": "미국주식", "금": "금", "달러": "달러", "아파트": "아파트"}

# 국가데이터처(옛 통계청) 기준순환일: (정점, 저점). ch05.py와 같은 값
KR_CONTRACTIONS = [("2008-01-01", "2009-02-01"), ("2011-08-01", "2013-03-01"), ("2017-09-01", "2020-05-01")]
CYCLE_END = "2020-05-01"   # 정점과 저점이 모두 공표된 마지막 날(2026년 11월 현재)

# 가상의 나눠 담은 바구니(권하는 비율이 아니다)
BASKET = {"예금": 0.30, "국채": 0.20, "코스피": 0.20, "미국주식": 0.20, "금": 0.10}


# ---------------------------------------------------------------------------------------------
# 자료 읽기와 계산
# ---------------------------------------------------------------------------------------------
def monthly(name):
    """CSV를 {(연, 월): 값} 사전으로."""
    xs, ys = load(name)
    return {(x.year, x.month): y for x, y in zip(xs, ys)}


def monthly_avg_daily(name):
    xs, ys = load(name)
    acc = {}
    for x, y in zip(xs, ys):
        acc.setdefault((x.year, x.month), []).append(y)
    return {k: sum(v) / len(v) for k, v in acc.items()}


def apartment():
    """아파트 매매가격지수(전국). 2024년 12월까지는 901Y093, 그 뒤는 901Y149의 변화율로 이어 붙인다."""
    old = monthly("ecos_901Y093_H69B_R70A_M.csv")
    new_ = monthly("ecos_901Y149_01_a0_M.csv")
    out = {k: v for k, v in old.items() if k <= (2024, 12)}
    base_old, base_new = old[(2024, 12)], new_[(2024, 12)]
    for k, v in new_.items():
        if k > (2024, 12):
            out[k] = base_old * v / base_new
    return out


def bond_price(coupon, y, n):
    """연 1회 이자(coupon, %)를 주는 만기 n년 채권의 값(액면 100), 할인율 y(%)."""
    c, r = coupon, y / 100
    return sum(c / (1 + r) ** k for k in range(1, n + 1)) + 100 / (1 + r) ** n


def bond_return(y0, y1, years=1.0):
    """y0에 산 3년 국고채를 years년 뒤 y1로 팔 때의 수익률(%). 남은 만기 할인에도 3년 금리를 쓰는 근사."""
    if years == 1.0:
        p1 = bond_price(y0, y1, 2) + y0     # 1년 뒤: 이자 y0 받고, 남은 2년짜리를 판다
        return p1 - 100
    # 한 달: 이자 y0/12 + 수정듀레이션 근사로 값의 변화
    dmod = modified_duration(y0)
    return y0 / 12 - dmod * (y1 - y0)


def modified_duration(y, n=3):
    r = y / 100
    p = bond_price(y, y, n)
    mac = sum(k * (y if k < n else y + 100) / (1 + r) ** k for k in range(1, n + 1)) / p
    return mac / (1 + r)


def series():
    """월별 원화 가격(또는 금리) 사전들."""
    dep = monthly("ecos_121Y002_BEABAA211_M.csv")
    ktb = monthly("ecos_721Y001_5020000_M.csv")
    kospi = monthly_avg_daily("ecos_802Y001_0001000_D.csv")
    fx = monthly("ecos_731Y004_0000001_0000100_M.csv")
    gold_usd = monthly("ecos_902Y003_040101_M.csv")
    us = monthly("fred_SPASTT01USM661N.csv")
    apt = apartment()
    cpi = monthly("ecos_901Y009_0_M.csv")
    gold = {k: v * fx[k] for k, v in gold_usd.items() if k in fx}
    us_krw = {k: v * fx[k] for k, v in us.items() if k in fx}
    return dict(dep=dep, ktb=ktb, kospi=kospi, fx=fx, gold_usd=gold_usd, gold=gold, us=us, us_krw=us_krw,
                apt=apt, cpi=cpi)


def annual_returns(s=None):
    """{자산: {연도: 수익률(%)}}  2006~2025."""
    s = s or series()
    price = {"코스피": s["kospi"], "미국주식": s["us_krw"], "금": s["gold"], "달러": s["fx"], "아파트": s["apt"]}
    out = {a: {} for a in ASSETS}
    for y in range(Y0, Y1 + 1):
        a, b = (y - 1, 12), (y, 12)
        out["예금"][y] = s["dep"][a]
        out["국채"][y] = bond_return(s["ktb"][a], s["ktb"][b])
        for name, d in price.items():
            out[name][y] = (d[b] / d[a] - 1) * 100
    return out


def extra_annual(s=None):
    """달러 기준 미국 주가 변화율, 원/달러 변화율, 물가상승률(12월 대비)."""
    s = s or series()
    us_usd, fxr, cpi = {}, {}, {}
    for y in range(Y0, Y1 + 1):
        a, b = (y - 1, 12), (y, 12)
        us_usd[y] = (s["us"][b] / s["us"][a] - 1) * 100
        fxr[y] = (s["fx"][b] / s["fx"][a] - 1) * 100
        cpi[y] = (s["cpi"][b] / s["cpi"][a] - 1) * 100
    return us_usd, fxr, cpi


def growth(ret, start=100.0):
    """연 수익률(%)로 2005년 말 start가 해마다 얼마가 되는지. [2005, 2006, ..., 2025]"""
    vals = [start]
    for y in range(Y0, Y1 + 1):
        vals.append(vals[-1] * (1 + ret[y] / 100))
    return vals


def cagr(ret):
    g = growth(ret, 1.0)
    return (g[-1] ** (1 / (Y1 - Y0 + 1)) - 1) * 100


def basket_returns(ret, weights=BASKET):
    """해마다 처음 비율로 다시 맞추는(리밸런싱) 바구니의 연 수익률."""
    return {y: sum(w * ret[a][y] for a, w in weights.items()) for y in range(Y0, Y1 + 1)}


def basket_no_rebalance(ret, weights=BASKET):
    vals = {a: w * 100 for a, w in weights.items()}
    out = [100.0]
    for y in range(Y0, Y1 + 1):
        for a in vals:
            vals[a] *= 1 + ret[a][y] / 100
        out.append(sum(vals.values()))
    return out, vals


def chase_last_winner(ret):
    """지난해 1등 자산을 해마다 통째로 사는 가상의 방법(2007년부터)."""
    out = {}
    for y in range(Y0 + 1, Y1 + 1):
        best = max(ASSETS, key=lambda a: ret[a][y - 1])
        out[y] = (best, ret[best][y])
    return out


def cycle_returns(s=None):
    """수축기와 확장기의 연율 수익률(%). 2006년 1월~2020년 5월, 월별 수익률을 기하평균해 연율로 바꾼다."""
    s = s or series()
    months = []
    y, m = 2006, 1
    while (y, m) <= (2020, 5):
        months.append((y, m))
        m += 1
        if m > 12:
            y, m = y + 1, 1

    def prev(k):
        return (k[0], k[1] - 1) if k[1] > 1 else (k[0] - 1, 12)

    def in_contraction(k):
        d = dt.date(k[0], k[1], 1)
        return any(dt.date.fromisoformat(p) < d <= dt.date.fromisoformat(t) for p, t in KR_CONTRACTIONS)

    price = {"코스피": s["kospi"], "미국주식": s["us_krw"], "금": s["gold"], "달러": s["fx"], "아파트": s["apt"]}
    acc = {a: {"수축": [1.0, 0], "확장": [1.0, 0]} for a in ASSETS}
    for k in months:
        p = prev(k)
        reg = "수축" if in_contraction(k) else "확장"
        r = {"예금": s["dep"][p] / 12, "국채": bond_return(s["ktb"][p], s["ktb"][k], years=1 / 12)}
        for name, d in price.items():
            r[name] = (d[k] / d[p] - 1) * 100
        for a in ASSETS:
            acc[a][reg][0] *= 1 + r[a] / 100
            acc[a][reg][1] += 1
    out = {}
    for a in ASSETS:
        out[a] = {reg: (v[0] ** (12 / v[1]) - 1) * 100 for reg, v in acc[a].items()}
    n_con = acc["예금"]["수축"][1]
    n_exp = acc["예금"]["확장"][1]
    return out, n_con, n_exp


# ---------------------------------------------------------------------------------------------
# 그림
# ---------------------------------------------------------------------------------------------
SRC_ALL = ECOS + "(한국부동산원 아파트 지수 포함), FRED(OECD 미국 주가지수). 지은이 계산"


def fmt(v):
    """+12.3 / -4.5 / 0.0 꼴."""
    return "0.0" if abs(v) < 0.05 else f"{v:+.1f}"


def shade_of(v):
    """수익률 크기에 따른 칸의 명암과 글자 색."""
    if v >= 20:
        return K70, WHITE
    if v >= 10:
        return K40, K100
    if v >= 0:
        return K15, K100
    return WHITE, K100


def fig_table(ret, years, name, legend=True, ax=None):
    standalone = ax is None
    if standalone:
        fig, ax = plt.subplots(figsize=(WIDTH, 3.55 if legend else 3.1))
    n = len(years)
    ax.set_xlim(0, n)
    ax.set_ylim(len(ASSETS), -0.9)
    ax.axis("off")
    for i, y in enumerate(years):
        ax.text(i + 0.5, -0.45, str(y), ha="center", va="center", fontsize=7.6, fontweight="bold", color=K100)
        ranked = sorted(ASSETS, key=lambda a: ret[a][y], reverse=True)
        for r, a in enumerate(ranked):
            v = ret[a][y]
            fill, tc = shade_of(v)
            ax.add_patch(Rectangle((i + 0.03, r + 0.04), 0.94, 0.92, facecolor=fill, edgecolor=K70, lw=0.5))
            ax.text(i + 0.5, r + 0.36, SHORT[a], ha="center", va="center", fontsize=7.2, fontweight="bold", color=tc)
            ax.text(i + 0.5, r + 0.70, fmt(v), ha="center", va="center", fontsize=7.0, color=tc)
    for r in range(len(ASSETS)):
        ax.text(-0.08, r + 0.5, f"{r + 1}위", ha="right", va="center", fontsize=7.2, color=K70)
    ax.set_xlim(-0.45, n)
    if not legend:
        ax.set_ylim(7.05, -0.9)
        if standalone:
            save(fig, name, SRC_ALL)
        return
    # 명암 안내(그림 아래)
    keys = [(K70, "20% 이상"), (K40, "10~20%"), (K15, "0~10%"), (WHITE, "0% 미만")]
    x = 0.0
    for fill, lab in keys:
        ax.add_patch(Rectangle((x, 7.25), 0.28, 0.32, facecolor=fill, edgecolor=K70, lw=0.5, clip_on=False))
        ax.text(x + 0.36, 7.41, lab, ha="left", va="center", fontsize=7, color=K70)
        x += 1.6
    ax.text(n, 7.41, "칸 아래 숫자: 그해 수익률(%)", ha="right", va="center", fontsize=7, color=K70)
    ax.set_ylim(7.75, -0.9)
    if standalone:
        save(fig, name, SRC_ALL)


def fig_table_both(ret):
    fig, (a1, a2) = plt.subplots(2, 1, figsize=(WIDTH, 7.8), gridspec_kw={"height_ratios": [7.95, 8.65], "hspace": 0.08})
    fig_table(ret, list(range(2006, 2016)), None, legend=False, ax=a1)
    fig_table(ret, list(range(2016, 2026)), None, legend=True, ax=a2)
    save(fig, "ch08-table", SRC_ALL)


def fig_growth(ret, cpi):
    fig, axes = plt.subplots(2, 4, figsize=(WIDTH, 3.6), sharex=True, sharey=True)
    xs = list(range(Y0 - 1, Y1 + 1))
    gs = {a: growth(ret[a]) for a in ASSETS}
    gs["소비자물가"] = growth(cpi)
    order = ASSETS + ["소비자물가"]
    for ax, a in zip(axes.flat, order):
        for b in order:
            if b != a:
                ax.plot(xs, gs[b], color=K15, lw=0.8)
        ax.plot(xs, gs[a], color=K100, lw=1.6, ls="-" if a != "소비자물가" else (0, (3, 1.5)))
        ax.set_yscale("log")
        ax.set_yticks([50, 100, 200, 400, 800])
        ax.set_yticklabels(["50", "100", "200", "400", "800"])
        ax.minorticks_off()
        ax.set_title(a, fontsize=8, loc="left", pad=3)
        ax.text(Y1, gs[a][-1] * 1.13, f"{gs[a][-1]:.0f}", ha="right", va="bottom", fontsize=7, color=K100)
        ax.set_xticks([2005, 2015, 2025])
        ax.set_ylim(40, 1700)
        ax.tick_params(labelsize=7)
    fig.suptitle("(2005년 12월 = 100, 로그 눈금)", x=0.01, ha="left", fontsize=7, color=K70)
    save(fig, "ch08-growth", SRC_ALL + ", 국가데이터처 소비자물가지수")


def fig_ranks(ret):
    fig, axes = plt.subplots(1, 7, figsize=(WIDTH, 2.6), sharey=True)
    years = list(range(Y0, Y1 + 1))
    for ax, a in zip(axes, ASSETS):
        ranks = [sorted(ASSETS, key=lambda b: ret[b][y], reverse=True).index(a) + 1 for y in years]
        ax.plot(years, ranks, color=K40, lw=0.8)
        ax.scatter(years, ranks, s=9, color=K100, zorder=3)
        ax.set_ylim(7.6, 0.4)
        ax.set_yticks([1, 4, 7])
        ax.set_yticklabels(["1위", "4위", "7위"])
        ax.set_xticks([2006, 2025])
        ax.set_xticklabels(["06", "25"])
        ax.set_title(a, fontsize=7.8, pad=3)
        ax.grid(axis="y", color=K15, lw=0.5)
        ax.tick_params(labelsize=7)
        n1 = ranks.count(1)
        n7 = ranks.count(7)
        ax.text(0.5, -0.30, f"1위 {n1}번\n7위 {n7}번", transform=ax.transAxes, ha="center", va="top",
                fontsize=6.8, color=K70)
    save(fig, "ch08-ranks", SRC_ALL)


def fig_range(ret):
    fig, ax = plt.subplots(figsize=(WIDTH, 3.0))
    order = sorted(ASSETS, key=lambda a: max(ret[a].values()) - min(ret[a].values()))
    for i, a in enumerate(order):
        vals = ret[a]
        lo_y = min(vals, key=vals.get)
        hi_y = max(vals, key=vals.get)
        lo, hi = vals[lo_y], vals[hi_y]
        ax.plot([lo, hi], [i, i], color=K40, lw=3, solid_capstyle="butt")
        ax.scatter(list(vals.values()), [i] * len(vals), s=7, color=K70, zorder=3)
        c = cagr(vals)
        ax.scatter([c], [i], marker="D", s=26, color=WHITE, edgecolor=K100, lw=1.1, zorder=4)
        ax.text(lo - 1.5, i, f"{lo:+.1f} ({lo_y})", ha="right", va="center", fontsize=6.8, color=K70)
        ax.text(hi + 1.5, i, f"{hi:+.1f} ({hi_y})", ha="left", va="center", fontsize=6.8, color=K70)
    ax.axvline(0, color=K70, lw=0.6)
    ax.set_yticks(range(len(order)))
    ax.set_yticklabels(order)
    ax.set_xlim(-62, 75)
    ax.grid(axis="x", color=K15, lw=0.5)
    ax.grid(axis="y", visible=False)
    unit(ax, "(연 수익률, %. 점은 해마다의 값, 마름모는 20년 연평균)")
    save(fig, "ch08-range", SRC_ALL)


def fig_cycle(cyc):
    fig, ax = plt.subplots(figsize=(WIDTH, 2.9))
    order = ASSETS
    xs = range(len(order))
    w = 0.38
    con = [cyc[a]["수축"] for a in order]
    exp = [cyc[a]["확장"] for a in order]
    ax.bar([x - w / 2 for x in xs], con, w, color=K70, label="수축기")
    ax.bar([x + w / 2 for x in xs], exp, w, color=WHITE, edgecolor=K100, lw=0.8, label="확장기")
    for x, v in zip(xs, con):
        ax.text(x - w / 2, v + (0.6 if v >= 0 else -0.6), f"{v:.1f}", ha="center", va="bottom" if v >= 0 else "top",
                fontsize=6.6, color=K100)
    for x, v in zip(xs, exp):
        ax.text(x + w / 2, v + (0.6 if v >= 0 else -0.6), f"{v:.1f}", ha="center", va="bottom" if v >= 0 else "top",
                fontsize=6.6, color=K100)
    ax.axhline(0, color=K70, lw=0.6)
    ax.set_xticks(list(xs))
    ax.set_xticklabels(order)
    lo = min(con + exp)
    hi = max(con + exp)
    ax.set_ylim(lo - 4, hi + 4)
    # 이름표(범례 대신 막대 옆 글자)
    ax.add_patch(Rectangle((0.70, 0.90), 0.025, 0.05, transform=ax.transAxes, facecolor=K70, clip_on=False))
    ax.text(0.73, 0.925, "수축기", transform=ax.transAxes, va="center", fontsize=7.2)
    ax.add_patch(Rectangle((0.83, 0.90), 0.025, 0.05, transform=ax.transAxes, facecolor=WHITE, edgecolor=K100,
                           lw=0.8, clip_on=False))
    ax.text(0.86, 0.925, "확장기", transform=ax.transAxes, va="center", fontsize=7.2)
    unit(ax, "(연율 환산 수익률, %. 2006년 1월~2020년 5월)")
    save(fig, "ch08-cycle", SRC_ALL + ", 국가데이터처 기준순환일")


def fig_2008(s):
    fig, ax = plt.subplots(figsize=(WIDTH, 2.9))
    keys = []
    y, m = 2007, 12
    while (y, m) <= (2010, 12):
        keys.append((y, m))
        m += 1
        if m > 12:
            y, m = y + 1, 1
    base = (2007, 12)
    xs = [dt.date(k[0], k[1], 1) for k in keys]
    # 예금: 매달 이자를 쌓는다
    dep = [100.0]
    for i in range(1, len(keys)):
        dep.append(dep[-1] * (1 + s["dep"][keys[i - 1]] / 1200))
    lines = [("코스피", s["kospi"], dict(color=K100, lw=1.6, ls="-")),
             ("미국주식(원화)", s["us_krw"], dict(color=K70, lw=1.2, ls=(0, (4, 2)))),
             ("금(원화)", s["gold"], dict(color=K40, lw=1.6, ls="-")),
             ("달러", s["fx"], dict(color=K100, lw=1.0, ls=(0, (1, 1.5))))]
    shade(ax, "2008-01-01", "2009-02-01")
    ends = []
    for lab, d, st in lines:
        vals = [d[k] / d[base] * 100 for k in keys]
        ax.plot(xs, vals, **st)
        ends.append((lab, vals[-1]))
    ax.plot(xs, dep, color=K70, lw=1.0, ls="-")
    ends.append(("예금", dep[-1]))
    ax.axhline(100, color=K70, lw=0.5)
    # 선 끝 이름이 겹치지 않게 조금씩 띄운다
    ends.sort(key=lambda t: t[1])
    placed = []
    for lab, v in ends:
        yv = v
        for p in placed:
            if abs(yv - p) < 11:
                yv = p + 11
        placed.append(yv)
        ax.annotate(f"{lab} {v:.0f}", (xs[-1], v), xytext=(xs[-1] + dt.timedelta(days=25), yv),
                    textcoords="data", va="center", fontsize=7.2)
    ax.set_xlim(xs[0], dt.date(2011, 9, 1))
    top = max(max(d[k] / d[base] * 100 for k in keys) for _, d, _ in lines)
    ax.set_ylim(40, top + 15)
    ax.text(dt.date(2008, 7, 15), top + 10, "수축기\n(2008.1~2009.2)", ha="center", va="top", fontsize=7, color=K70)
    date_axis(ax, every=1)
    ax.spines["right"].set_visible(False)
    unit(ax, "(2007년 12월 = 100, 월평균)")
    save(fig, "ch08-2008", ECOS + "(KOSPI, 원/달러, 금 값, 정기예금 금리), FRED(OECD 미국 주가지수). 지은이 계산")


def fig_basket(ret):
    fig, ax = plt.subplots(figsize=(WIDTH, 3.0))
    xs = list(range(Y0 - 1, Y1 + 1))
    b = basket_returns(ret)
    lines = [("나눠 담은 바구니", growth(b), dict(color=K100, lw=2.0, ls="-")),
             ("모두 코스피", growth(ret["코스피"]), dict(color=K70, lw=1.2, ls=(0, (4, 2)))),
             ("모두 미국주식", growth(ret["미국주식"]), dict(color=K40, lw=1.4, ls="-")),
             ("모두 예금", growth(ret["예금"]), dict(color=K100, lw=1.0, ls=(0, (1, 1.5))))]
    for lab, g, st in lines:
        ax.plot(xs, g, **st)
        dy = {"나눠 담은 바구니": 5, "모두 코스피": -5}.get(lab, 0)
        label_end(ax, xs[-1], g[-1], f"{lab} {g[-1]:.0f}", dy=dy)
    ax.set_xlim(Y0 - 1, Y1 + 5.5)
    ax.set_xticks([2005, 2010, 2015, 2020, 2025])
    ax.set_yscale("log")
    ax.set_yticks([50, 100, 200, 400, 800])
    ax.set_yticklabels(["50", "100", "200", "400", "800"])
    ax.minorticks_off()
    unit(ax, "(2005년 말 100만 원 = 100, 로그 눈금, 세금과 수수료 전)")
    save(fig, "ch08-basket", SRC_ALL)


def fig_basket_years(ret):
    fig, ax = plt.subplots(figsize=(WIDTH, 2.9))
    years = list(range(Y0, Y1 + 1))
    b = basket_returns(ret)
    for y in years:
        vals = [ret[a][y] for a in ASSETS]
        ax.plot([y, y], [min(vals), max(vals)], color=K15, lw=5, solid_capstyle="butt")
        ax.scatter([y], [max(vals)], marker="_", s=40, color=K70)
        ax.scatter([y], [min(vals)], marker="_", s=40, color=K70)
    ax.plot(years, [b[y] for y in years], color=K100, lw=1.2, marker="o", ms=3.2)
    ax.axhline(0, color=K70, lw=0.6)
    ax.set_xticks([2006, 2010, 2015, 2020, 2025])
    label_end(ax, years[-1], b[years[-1]], "바구니", dx=6)
    ax.set_xlim(Y0 - 0.7, Y1 + 2.2)
    unit(ax, "(연 수익률, %. 회색 막대는 그해 1위와 7위 자산 사이)")
    save(fig, "ch08-basket-years", SRC_ALL)


def fig_fx_split(ret, us_usd, fxr):
    fig, ax = plt.subplots(figsize=(WIDTH, 2.9))
    years = list(range(Y0, Y1 + 1))
    w = 0.38
    ax.bar([y - w / 2 for y in years], [us_usd[y] for y in years], w, color=K40, label="달러 기준")
    ax.bar([y + w / 2 for y in years], [fxr[y] for y in years], w, color=WHITE, edgecolor=K100, lw=0.7)
    ax.plot(years, [ret["미국주식"][y] for y in years], color=K100, lw=1.0, marker="o", ms=3)
    ax.axhline(0, color=K70, lw=0.6)
    ax.set_xticks([2006, 2010, 2015, 2020, 2025])
    ax.add_patch(Rectangle((0.02, 0.92), 0.022, 0.05, transform=ax.transAxes, facecolor=K40, clip_on=False))
    ax.text(0.05, 0.945, "달러로 잰 주가 변화", transform=ax.transAxes, va="center", fontsize=7.2)
    ax.add_patch(Rectangle((0.30, 0.92), 0.022, 0.05, transform=ax.transAxes, facecolor=WHITE, edgecolor=K100,
                           lw=0.7, clip_on=False))
    ax.text(0.33, 0.945, "원/달러 변화", transform=ax.transAxes, va="center", fontsize=7.2)
    ax.plot([0.52, 0.56], [0.945, 0.945], transform=ax.transAxes, color=K100, lw=1.0, marker="o", ms=3)
    ax.text(0.57, 0.945, "원화로 본 수익률", transform=ax.transAxes, va="center", fontsize=7.2)
    ax.set_ylim(-45, 70)
    unit(ax, "(%)")
    save(fig, "ch08-fx-split", "FRED(OECD 미국 주가지수), " + ECOS + "(원/달러). 지은이 계산")


def report(ret, s):
    """본문에 쓸 숫자를 화면에 찍는다."""
    print("연도 " + " ".join(f"{a:>7}" for a in ASSETS))
    for y in range(Y0, Y1 + 1):
        print(y, " ".join(f"{ret[a][y]:7.1f}" for a in ASSETS),
              " 1위:", max(ASSETS, key=lambda a: ret[a][y]), " 7위:", min(ASSETS, key=lambda a: ret[a][y]))
    for a in ASSETS:
        g = growth(ret[a])
        print(f"{a}: 2025년 말 {g[-1]:.1f}, 연평균 {cagr(ret[a]):.2f}%, 최고 {max(ret[a].values()):.1f}, "
              f"최저 {min(ret[a].values()):.1f}, 마이너스 해 {sum(v < 0 for v in ret[a].values())}")
    us_usd, fxr, cpi = extra_annual(s)
    print("물가 누적", f"{growth(cpi)[-1]:.1f}", "연평균", f"{cagr(cpi):.2f}")
    b = basket_returns(ret)
    print("바구니 누적", f"{growth(b)[-1]:.1f}", "연평균", f"{cagr(b):.2f}", "최저", f"{min(b.values()):.1f}",
          min(b, key=b.get), "최고", f"{max(b.values()):.1f}", max(b, key=b.get),
          "마이너스 해", sum(v < 0 for v in b.values()))
    for y in range(Y0, Y1 + 1):
        rank = sorted([ret[a][y] for a in ASSETS] + [b[y]], reverse=True).index(b[y]) + 1
        print(y, f"바구니 {b[y]:.1f} (8개 중 {rank}위)", end="; ")
    print()
    nr, vals = basket_no_rebalance(ret)
    print("리밸런싱 없음 누적", f"{nr[-1]:.1f}", {a: round(v / nr[-1] * 100, 1) for a, v in vals.items()})
    ch = chase_last_winner(ret)
    g = 100.0
    for y, (a, r) in ch.items():
        g *= 1 + r / 100
    print("지난해 1등 따라 사기(2007~2025):", f"{g:.1f}", ch)
    g2 = 100.0
    for y in range(Y0 + 1, Y1 + 1):
        g2 *= 1 + b[y] / 100
    print("같은 기간 바구니:", f"{g2:.1f}")
    print("달러기준 미국", {y: round(v, 1) for y, v in us_usd.items()})
    print("원달러", {y: round(v, 1) for y, v in fxr.items()})
    print("물가", {y: round(v, 1) for y, v in cpi.items()})
    cyc, nc, ne = cycle_returns(s)
    print("수축 달", nc, "확장 달", ne)
    for a in ASSETS:
        print(a, {k: round(v, 1) for k, v in cyc[a].items()})


def main(verbose=False):
    s = series()
    ret = annual_returns(s)
    us_usd, fxr, cpi = extra_annual(s)
    if verbose:
        report(ret, s)
    fig_table_both(ret)
    fig_growth(ret, cpi)
    fig_ranks(ret)
    fig_range(ret)
    cyc, _, _ = cycle_returns(s)
    fig_cycle(cyc)
    fig_2008(s)
    fig_basket(ret)
    fig_basket_years(ret)
    fig_fx_split(ret, us_usd, fxr)


if __name__ == "__main__":
    import os
    import sys
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    main(verbose=True)
