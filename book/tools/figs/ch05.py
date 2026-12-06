#!/usr/bin/env python3
"""5장 "경기의 리듬" 통계 그래프. 실행: python3 book/tools/make_charts.py 05

받아 둔 자료(book/data/):
  한국은행 ECOS
    ecos_901Y067_I16D_M.csv    경기종합지수 동행지수 순환변동치(1970~, 원자료는 국가데이터처)
    ecos_901Y067_I16E_M.csv    경기종합지수 선행지수 순환변동치
    ecos_200Y102_10211_Q.csv   실질 GDP 성장률(원계열, 전년 동기 대비)
    ecos_200Y102_10223_Q.csv   실질 설비투자 증가율(원계열, 전년 동기 대비)
    ecos_200Y102_7014_Q.csv    실질 가계총처분가능소득(원계열)
    ecos_511Y002_FME_99988_M.csv  소비자심리지수
    ecos_901Y009_0_M.csv       소비자물가지수 총지수
    ecos_901Y032_I11AC_3_M.csv 제조업 생산자제품 출하지수(원지수),  ..._I11AC_5_M 재고지수(원지수)
    ecos_901Y032_I11AC?_1_A.csv  업종별 광공업 생산지수(연),  ecos_901Y038_I51A*_2_A.csv 업종별 서비스업생산지수(불변, 연)
    ecos_901Y027_I61BC_I28B_M.csv 실업률(계절조정)
  미국 FRED
    fred_T10Y2Y.csv  미국 국채 10년 - 2년 금리차(일별),  fred_USREC.csv  NBER 경기 침체 표시(월별)
    fred_BAA10Y.csv  무디스 Baa 회사채 금리 - 국채 10년 금리(일별),  fred_UNRATE.csv  미국 실업률
한국 기준순환일(정점, 저점)은 국가데이터처(옛 통계청) 공표 자료를 아래 KR_CONTRACTIONS에 옮겨 적었다.
여러 주기를 겹친 합성 곡선(waves, waves_sum)은 실제 자료가 아니라 설명을 위해 만든 가상의 곡선이다.
"""
import datetime as dt
import math
import random

from charts import *  # noqa: F401,F403
from charts import K100, K70, K40, K15, WHITE, STYLES, load, new, date_axis, label_end, unit, save, shade
import matplotlib.pyplot as plt  # noqa: E402

ECOS = "한국은행 ECOS"

# 국가데이터처(옛 통계청) 기준순환일: (정점, 저점). 1993년 이후, KOSIS 경기순환시계 기준순환일 표(2026년 11월 확인)
KR_CONTRACTIONS = [("1992-01-01", "1993-01-01"), ("1996-03-01", "1998-08-01"), ("2000-08-01", "2001-07-01"),
                   ("2002-12-01", "2005-04-01"), ("2008-01-01", "2009-02-01"), ("2011-08-01", "2013-03-01"),
                   ("2017-09-01", "2020-05-01")]
KR_TROUGHS = ["1993-01-01", "1998-08-01", "2001-07-01", "2005-04-01", "2009-02-01", "2013-03-01", "2020-05-01"]


def d(s):
    return dt.date.fromisoformat(s)


def monthly_mean(name, start=None):
    xs, ys = load(name, start=start)
    acc = {}
    for x, y in zip(xs, ys):
        acc.setdefault((x.year, x.month), []).append(y)
    keys = sorted(acc)
    return [dt.date(y, m, 1) for y, m in keys], [sum(acc[k]) / len(acc[k]) for k in keys]


def us_recessions(start="1960-01-01"):
    """fred_USREC.csv에서 침체 구간(시작 달, 끝 달) 목록."""
    xs, ys = load("fred_USREC.csv", start=start)
    out, s0 = [], None
    for x, y in zip(xs, ys):
        if y == 1 and s0 is None:
            s0 = x
        if y == 0 and s0 is not None:
            out.append((s0.isoformat(), x.isoformat()))
            s0 = None
    return out


def kr_shade(ax, start="1990-01-01"):
    for a, b in KR_CONTRACTIONS:
        if b >= start:
            shade(ax, max(a, start), b)


# 1. 동행지수 순환변동치와 기준순환일
def reference():
    fig, ax = new(3.1)
    xs, ys = load("ecos_901Y067_I16D_M.csv", start="1990-01-01")
    kr_shade(ax)
    ax.plot(xs, ys, **STYLES[0])
    ax.axhline(100, color=K70, lw=0.7, ls=(0, (4, 2)))
    for a, b in KR_CONTRACTIONS:
        ax.annotate("정점", (d(a), 106.8), ha="center", fontsize=6.5, color=K70)
    ax.set_ylim(93, 108)
    ax.set_xlim(dt.date(1990, 1, 1), dt.date(2027, 6, 1))
    label_end(ax, xs[-1], ys[-1], "동행지수\n순환변동치", dy=0)
    date_axis(ax, 5)
    unit(ax, "(2020=100, 음영은 정점에서 저점까지의 수축기)")
    save(fig, "ch05-reference", ECOS + "(경기종합지수, 원자료 국가데이터처), 국가데이터처 기준순환일")


# 2. 선행지수와 동행지수 순환변동치
def leading():
    fig, ax = new(2.9)
    s = "2005-01-01"
    kr_shade(ax, s)
    lx, ly = load("ecos_901Y067_I16E_M.csv", start=s)
    cx, cy = load("ecos_901Y067_I16D_M.csv", start=s)
    ax.plot(lx, ly, **STYLES[1])
    ax.plot(cx, cy, **STYLES[0])
    ax.axhline(100, color=K40, lw=0.6)
    label_end(ax, lx[-1], ly[-1], "선행", dy=4)
    label_end(ax, cx[-1], cy[-1], "동행", dy=-4)
    ax.set_ylim(94, 106)
    ax.set_xlim(dt.date(2005, 1, 1), dt.date(2027, 9, 1))
    date_axis(ax, 2)
    unit(ax, "(순환변동치, 2020=100)")
    save(fig, "ch05-leading", ECOS + "(경기종합지수, 원자료 국가데이터처)")


# 3. 확장기와 수축기의 길이(1993년 이후 기준순환일)
def durations():
    def months(a, b):
        a, b = d(a), d(b)
        return (b.year - a.year) * 12 + b.month - a.month
    fig, ax = new(2.7)
    rows = []
    for i in range(1, len(KR_CONTRACTIONS)):
        t0 = KR_CONTRACTIONS[i - 1][1]
        pk, t1 = KR_CONTRACTIONS[i]
        rows.append((t0, pk, t1, months(t0, pk), months(pk, t1)))
    for i, (t0, pk, t1, e, c) in enumerate(rows):
        y = len(rows) - 1 - i
        ax.barh(y, e, color=K40, height=0.6, lw=0)
        ax.barh(y, c, left=e, color=WHITE, edgecolor=K100, height=0.6, lw=0.8)
        ax.text(e / 2, y, f"{e}", ha="center", va="center", fontsize=7.5, color=K100)
        ax.text(e + c / 2, y, f"{c}", ha="center", va="center", fontsize=7.5)
        ax.text(e + c + 1.5, y, f"합계 {e + c}개월", va="center", fontsize=7, color=K70)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels([f"{r[0][:4]}.{int(r[0][5:7])}~{r[2][:4]}.{int(r[2][5:7])}" for r in rows][::-1])
    ax.set_xlim(0, 100)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True)
    ax.text(0.99, 1.02, "회색 막대: 확장기(저점에서 정점), 흰 막대: 수축기(정점에서 저점)", transform=ax.transAxes,
            ha="right", va="bottom", fontsize=7, color=K70)
    unit(ax, "(개월)")
    save(fig, "ch05-durations", "국가데이터처 기준순환일(KOSIS 경기순환시계)")


# 4. GDP 성장률과 실질 가계 처분가능소득 증가율
def gdp_income():
    fig, ax = new(2.9)
    gx, gy = load("ecos_200Y102_10211_Q.csv", start="2011-01-01")
    hx, hy = load("ecos_200Y102_7014_Q.csv", start="2010-01-01")
    ix, iy = hx[4:], [(hy[i] / hy[i - 4] - 1) * 100 for i in range(4, len(hy))]
    ax.plot(gx, gy, **STYLES[0])
    ax.plot(ix, iy, **STYLES[1])
    ax.axhline(0, color=K70, lw=0.6)
    label_end(ax, gx[-1], gy[-1], "실질 GDP", dy=5)
    label_end(ax, ix[-1], iy[-1], "실질 가계\n처분가능소득", dy=-9)
    ax.set_xlim(dt.date(2011, 1, 1), dt.date(2028, 9, 1))
    date_axis(ax, 2)
    unit(ax, "(전년 동기 대비 %, 분기)")
    save(fig, "ch05-gdp-income", ECOS + "(국민계정 주요지표)")
    return gx, gy, ix, iy


# 5. 물가의 수준과 변화율
def cpi_level_rate():
    fig, (a1, a2) = new(3.4, nrows=2, sharex=True, gridspec_kw=dict(height_ratios=[1.4, 1]))
    xs, ys = load("ecos_901Y009_0_M.csv", start="2018-01-01")
    a1.plot(xs[12:], ys[12:], **STYLES[0])
    a1.set_ylim(95, 125)
    unit(a1, "(소비자물가지수, 2020=100)")
    yx, yy = xs[12:], [(ys[i] / ys[i - 12] - 1) * 100 for i in range(12, len(ys))]
    a2.bar(yx, yy, width=25, color=K40, lw=0)
    a2.axhline(0, color=K100, lw=0.6)
    a2.set_ylim(-0.5, 7)
    unit(a2, "(전년 동월 대비 %)")
    a2.set_xlim(dt.date(2019, 1, 1), dt.date(2027, 1, 1))
    date_axis(a2, 1)
    save(fig, "ch05-cpi-level", ECOS + "(소비자물가지수, 원자료 국가데이터처)")


# 6. GDP 성장률과 소비자심리지수
def gdp_csi():
    fig, (a1, a2) = new(3.6, nrows=2, sharex=True)
    gx, gy = load("ecos_200Y102_10211_Q.csv", start="2008-07-01")
    a1.bar(gx, gy, width=70, color=K40, lw=0)
    a1.axhline(0, color=K100, lw=0.6)
    unit(a1, "(실질 GDP 성장률, 전년 동기 대비 %)")
    cx, cy = load("ecos_511Y002_FME_99988_M.csv", start="2008-07-01")
    a2.plot(cx, cy, **STYLES[0])
    a2.axhline(100, color=K70, lw=0.7, ls=(0, (4, 2)))
    unit(a2, "(소비자심리지수, 장기평균 = 100)")
    a2.set_ylim(60, 125)
    a2.set_xlim(dt.date(2008, 7, 1), dt.date(2027, 3, 1))
    date_axis(a2, 2)
    save(fig, "ch05-gdp-csi", ECOS + "(국민계정, 한국은행 소비자동향조사)")


# 7. 제조업 출하와 재고의 증가율
def inventory():
    fig, ax = new(3.0)
    sx, sy = load("ecos_901Y032_I11AC_3_M.csv", start="2004-01-01")
    ix, iy = load("ecos_901Y032_I11AC_5_M.csv", start="2004-01-01")
    def yoy12(xs, ys):
        return xs[12:], [(ys[i] / ys[i - 12] - 1) * 100 for i in range(12, len(ys))]
    sx, sy = yoy12(sx, sy)
    ix, iy = yoy12(ix, iy)
    # 3개월 이동평균으로 잔물결을 줄인다
    def ma3(v):
        return [sum(v[max(0, i - 2):i + 1]) / len(v[max(0, i - 2):i + 1]) for i in range(len(v))]
    kr_shade(ax, "2005-01-01")
    ax.plot(sx, ma3(sy), **STYLES[0])
    ax.plot(ix, ma3(iy), **STYLES[1])
    ax.axhline(0, color=K70, lw=0.6)
    label_end(ax, sx[-1], ma3(sy)[-1], "출하", dy=4)
    label_end(ax, ix[-1], ma3(iy)[-1], "재고", dy=-4)
    ax.set_ylim(-25, 30)
    ax.set_xlim(dt.date(2005, 1, 1), dt.date(2027, 9, 1))
    date_axis(ax, 2)
    unit(ax, "(제조업, 전년 동월 대비 %, 3개월 이동평균)")
    save(fig, "ch05-inventory", ECOS + "(산업별 생산/출하/재고 지수, 원자료 국가데이터처)")


# 8. 설비투자와 GDP 증가율
def equipment():
    fig, ax = new(2.9)
    s = "1990-01-01"
    ex, ey = load("ecos_200Y102_10223_Q.csv", start=s)
    gx, gy = load("ecos_200Y102_10211_Q.csv", start=s)
    kr_shade(ax, s)
    ax.plot(ex, ey, **STYLES[1])
    ax.plot(gx, gy, **STYLES[0])
    ax.axhline(0, color=K70, lw=0.6)
    label_end(ax, ex[-1], ey[-1], "설비투자", dy=6)
    label_end(ax, gx[-1], gy[-1], "GDP", dy=-4)
    ax.set_ylim(-50, 70)
    ax.set_xlim(dt.date(1990, 1, 1), dt.date(2029, 6, 1))
    date_axis(ax, 5)
    unit(ax, "(실질, 전년 동기 대비 %, 분기)")
    save(fig, "ch05-equipment", ECOS + "(국민계정 주요지표), 국가데이터처 기준순환일")


# 9~10. 여러 길이의 주기를 겹친 가상의 곡선
PERIODS = [(40 / 12, 1.0, 0.7, "짧은 주기(약 3.3년)"), (10, 1.6, 2.1, "중간 주기(10년)"), (60, 2.6, 4.0, "긴 주기(60년)")]


def wave_data():
    t = [i / 12 for i in range(0, 120 * 12 + 1)]
    comps = [[a * math.sin(2 * math.pi * x / p + ph) for x in t] for p, a, ph, _ in PERIODS]
    total = [sum(c[i] for c in comps) for i in range(len(t))]
    return t, comps, total


def waves():
    t, comps, total = wave_data()
    fig, axes = new(3.5, nrows=3, sharex=True)
    for ax, c, (p, a, ph, name) in zip(axes, comps, PERIODS):
        ax.plot(t, c, color=K100, lw=1.0)
        ax.set_ylim(-3, 3)
        ax.set_yticks([-2, 0, 2])
        ax.text(0.005, 0.97, name, transform=ax.transAxes, fontsize=7.5, va="top",
                bbox=dict(facecolor=WHITE, edgecolor="none", pad=1))
    axes[-1].set_xlim(0, 120)
    axes[-1].set_xlabel("햇수(가상의 시간)", fontsize=7.5, color=K70)
    save(fig, "ch05-waves", "지은이가 만든 가상의 곡선(슘페터 『경기순환론』(1939)의 세 주기 겹침 아이디어)")


def waves_sum():
    t, comps, total = wave_data()
    rnd = random.Random(5)
    noise, e = [], 0.0
    for _ in t:
        e = 0.9 * e + rnd.gauss(0, 0.35)
        noise.append(e)
    noisy = [a + b for a, b in zip(total, noise)]
    fig, (a1, a2) = new(3.4, nrows=2, sharex=True)
    a1.plot(t, total, color=K100, lw=1.1)
    a1.text(0.005, 0.97, "세 주기를 더한 곡선", transform=a1.transAxes, fontsize=7.5, va="top",
            bbox=dict(facecolor=WHITE, edgecolor="none", pad=1))
    a2.plot(t, noisy, color=K100, lw=0.8)
    a2.text(0.005, 0.97, "여기에 우연한 충격(잡음)을 더한 곡선", transform=a2.transAxes, fontsize=7.5, va="top",
            bbox=dict(facecolor=WHITE, edgecolor="none", pad=1))
    for ax in (a1, a2):
        ax.set_ylim(-7, 7)
        ax.axhline(0, color=K40, lw=0.5)
    a2.set_xlim(0, 120)
    a2.set_xlabel("햇수(가상의 시간)", fontsize=7.5, color=K70)
    save(fig, "ch05-waves-sum", "지은이가 만든 가상의 곡선")


# 11. 미국 장단기 금리차와 침체
def us_spread():
    fig, ax = new(3.0)
    xs, ys = monthly_mean("fred_T10Y2Y.csv")
    for a, b in us_recessions("1976-01-01"):
        shade(ax, a, b)
    ax.plot(xs, ys, color=K100, lw=1.0)
    ax.axhline(0, color=K100, lw=0.7)
    ax.set_ylim(-2.5, 3.5)
    ax.set_xlim(dt.date(1976, 1, 1), dt.date(2027, 6, 1))
    date_axis(ax, 5)
    unit(ax, "(%p, 미국 국채 10년 - 2년, 월평균, 음영은 NBER 침체기)")
    save(fig, "ch05-us-spread", "FRED(T10Y2Y, USREC), 미국 NBER")
    return xs, ys


# 12. 미국 신용 스프레드와 침체
def credit_spread():
    fig, ax = new(2.9)
    xs, ys = monthly_mean("fred_BAA10Y.csv")
    for a, b in us_recessions("1986-01-01"):
        shade(ax, a, b)
    ax.plot(xs, ys, color=K100, lw=1.0)
    ax.set_ylim(0, 7)
    ax.set_xlim(dt.date(1986, 1, 1), dt.date(2027, 6, 1))
    date_axis(ax, 5)
    unit(ax, "(%p, Baa 등급 회사채 금리 - 국채 10년, 월평균, 음영은 NBER 침체기)")
    save(fig, "ch05-credit-spread", "FRED(BAA10Y, USREC), Moody's, 미국 NBER")
    return xs, ys


# 13. 미국과 한국의 실업률
def unemployment():
    fig, (a1, a2) = new(3.8, nrows=2)
    ux, uy = load("fred_UNRATE.csv", start="1970-01-01")
    for a, b in us_recessions("1970-01-01"):
        shade(a1, a, b)
    a1.plot(ux, uy, color=K100, lw=1.0)
    a1.set_ylim(0, 16)
    a1.set_xlim(dt.date(1970, 1, 1), dt.date(2027, 6, 1))
    date_axis(a1, 5)
    unit(a1, "(미국 실업률 %, 음영은 NBER 침체기)")
    kx, ky = load("ecos_901Y027_I61BC_I28B_M.csv", start="2000-01-01")
    kr_shade(a2, "2000-01-01")
    a2.plot(kx, ky, color=K100, lw=1.0)
    a2.set_ylim(2, 6)
    a2.set_xlim(dt.date(2000, 1, 1), dt.date(2027, 6, 1))
    date_axis(a2, 2)
    unit(a2, "(한국 실업률 %, 계절조정, 음영은 수축기)")
    save(fig, "ch05-unemployment", "FRED(UNRATE, USREC), " + ECOS + "(경제활동인구, 원자료 국가데이터처)")


# 14. 업종별 생산의 변화: 2009년과 2020년
INDUSTRIES = [("ecos_901Y032_I11ACU_1_A.csv", "자동차 제조"), ("ecos_901Y032_I11ACT_1_A.csv", "기계와 장비 제조"),
              ("ecos_901Y032_I11ACA_1_A.csv", "식료품 제조"), ("ecos_901Y032_I11ACL_1_A.csv", "의약품 제조"),
              ("ecos_901Y038_I51ACC_2_A.csv", "항공 운송"), ("ecos_901Y038_I51AD_2_A.csv", "숙박과 음식점"),
              ("ecos_901Y038_I51AJ_2_A.csv", "교육 서비스"), ("ecos_901Y038_I51AKA_2_A.csv", "보건업")]


def industry_change(year):
    out = []
    for f, name in INDUSTRIES:
        xs, ys = load(f)
        m = {x.year: y for x, y in zip(xs, ys)}
        out.append((name, (m[year] / m[year - 1] - 1) * 100))
    return out


def industry():
    fig, axes = new(3.3, ncols=2, sharey=True)
    for ax, year in zip(axes, (2009, 2020)):
        vals = industry_change(year)
        names = [n for n, _ in vals][::-1]
        v = [x for _, x in vals][::-1]
        ax.barh(range(len(v)), v, color=[K70 if x < 0 else K15 for x in v], edgecolor=K100, lw=0.5, height=0.62)
        ax.axvline(0, color=K100, lw=0.7)
        for i, x in enumerate(v):
            ax.text(x + (1.5 if x >= 0 else -1.5), i, f"{x:.1f}", va="center", ha="left" if x >= 0 else "right",
                    fontsize=7)
        ax.set_yticks(range(len(v)))
        ax.set_yticklabels(names)
        ax.set_title(f"{year}년 (전년 대비 %)", fontsize=8, color=K100)
        ax.grid(axis="y", visible=False)
        lo = min(v)
        ax.set_xlim(min(-30, lo - 22), 25)
    save(fig, "ch05-industry", ECOS + "(광공업생산지수, 서비스업생산지수 불변지수, 원자료 국가데이터처)")


def main():
    reference()
    leading()
    durations()
    gdp_income()
    cpi_level_rate()
    gdp_csi()
    inventory()
    equipment()
    waves()
    waves_sum()
    us_spread()
    credit_spread()
    unemployment()
    industry()
