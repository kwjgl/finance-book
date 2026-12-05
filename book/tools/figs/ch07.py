#!/usr/bin/env python3
"""7장 "거품과 위기의 역사: 미국과 한국" 통계 그래프. 결과는 book/figures/ch07-*.svg.

실행(저장소 맨 위 폴더에서):  python3 book/tools/make_charts.py 07
자료(book/data/, 2026-12-04 받음):
  FRED  USREC(미국 경기 침체 기간, NBER), M1109BUSM293NNBR(다우존스 공업지수 월별, 1914~1968, NBER),
        SPASTT01USM661N(OECD 미국 주가지수, 2015 = 100), NASDAQCOM(나스닥 종합지수 일별),
        M0892AUSM156SNBR(미국 실업률 1929~1942, NBER), UNRATE(미국 실업률), M13009USM156NNBR(뉴욕 연준 할인율),
        FEDFUNDS, DFF(연방기금금리), CPIAUCNS, CPIAUCSL(미국 소비자물가), MORTGAGE30US(30년 고정 주택담보대출 금리),
        CSUSHPINSA(S&P 코어로직 케이스-실러 미국 전국 주택가격지수), EXKOUS, DEXKOUS(원/달러 환율),
        LRHUTTTTKRM156S(OECD 기준 한국 실업률, 계절조정, 1990~)
  ECOS  802Y001 0001000(코스피 일별, 1995~), 721Y001 1010000(무담보콜금리), 721Y001 7020000(회사채 3년 AA-),
        722Y001 0101000(기준금리), 901Y027 I61BC/I28B(실업률 계절조정), 901Y062 P63A(주택매매가격지수 총지수),
        601Y003 201010/00, 201030/00(개인 신용카드 일반구매, 현금서비스 이용금액, 분기),
        200Y102 10222(민간소비 실질 전년동기비)
본문에만 쓰는 자료(그림 없음): ECOS 200Y102 10211(실질 GDP 전년동기비), 511Y002 FME/99988(소비자심리지수),
        FRED UMCSENT(미시간대학교 소비자심리)
그림마다 본문에 쓰는 숫자를 print()로 찍는다(원고와 대조용).
"""
import datetime as dt

from charts import *  # noqa: F401,F403
from charts import K100, K70, K40, K15, load, new, date_axis, label_end, unit, save, yoy, STYLES

import matplotlib.dates as mdates

FRED = "미국 세인트루이스 연방준비은행 FRED"
ECOS = "한국은행 ECOS"
D = dt.date


def monthly(xs, ys, how="mean"):
    """일별, 주별 자료를 월 단위로 묶는다(평균 또는 월말 값). 날짜는 그달 1일."""
    out = {}
    for x, y in zip(xs, ys):
        out.setdefault(D(x.year, x.month, 1), []).append(y)
    ks = sorted(out)
    return ks, [sum(out[k]) / len(out[k]) if how == "mean" else out[k][-1] for k in ks]


def drawdown(ys):
    """그때까지의 최고점 대비 몇 % 아래에 있는지."""
    out, top = [], None
    for y in ys:
        top = y if top is None or y > top else top
        out.append((y / top - 1) * 100)
    return out


def recessions(start="1900-01-01"):
    """USREC가 1인 구간 목록 [(시작, 끝)]."""
    xs, ys = load("fred_USREC.csv", start=start)
    out, run = [], None
    for x, y in zip(xs, ys):
        if y >= 1 and run is None:
            run = x
        elif y < 1 and run is not None:
            out.append((run, x))
            run = None
    if run:
        out.append((run, xs[-1]))
    return out


def ext(xs, ys, a, b, fn=max):
    """a~b 기간의 최댓값(또는 최솟값)과 그 날짜."""
    pts = [(x, y) for x, y in zip(xs, ys) if D.fromisoformat(a) <= x <= D.fromisoformat(b)]
    return fn(pts, key=lambda p: p[1])


def note(ax, x, y, text, dx=0, dy=6, ha="center", va="bottom"):
    ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points", ha=ha, va=va, fontsize=7, color=K100)
    ax.plot([x], [y], marker="o", ms=2.6, color=K100)


def panel(ax, title, a, b, every=1, fmt="%Y"):
    ax.set_title(title, loc="left", fontsize=8, fontweight="bold", pad=12)
    ax.set_xlim(D.fromisoformat(a), D.fromisoformat(b))
    ax.xaxis.set_major_locator(mdates.YearLocator(every))
    ax.xaxis.set_major_formatter(mdates.DateFormatter(fmt))


def mark(axes, when, label=None):
    """여러 칸에 같은 날짜의 세로 점선을 긋는다."""
    x = D.fromisoformat(when)
    for ax in axes:
        ax.axvline(x, color=K40, lw=0.8, ls=(0, (2, 2)), zorder=1)
    if label:
        axes[0].text(x, 1.0, label, transform=axes[0].get_xaxis_transform(), fontsize=6.8, color=K70,
                     ha="left", va="bottom")


# 1. 미국 주가지수의 낙폭과 침체 음영(1920~)
def us_drawdown():
    ox, oy = load("fred_M1109BUSM293NNBR.csv", start="1920-01-01", end="1956-12-01")
    nx, ny = load("fred_SPASTT01USM661N.csv")
    od, nd = drawdown(oy), drawdown(ny)
    fig, ax = new(3.2)
    for a, b in recessions("1920-01-01"):
        ax.axvspan(a, b, color=K15, lw=0, zorder=0)
    ax.plot(ox, od, **STYLES[0])
    ax.plot(nx, nd, **STYLES[0])
    ax.axvline(D(1957, 1, 1), color=K40, lw=0.7, ls=(0, (1, 2)))
    ax.text(D(1938, 1, 1), 4, "다우존스 공업지수(~1956)", fontsize=7, color=K70, ha="center", va="bottom")
    ax.text(D(1990, 1, 1), 4, "OECD 미국 주가지수(1957~)", fontsize=7, color=K70, ha="center", va="bottom")
    for a, b, dx, ha in [("1929-01-01", "1934-12-01", 0, "center"), ("1972-01-01", "1976-12-01", 0, "center"),
                         ("2000-01-01", "2004-12-01", 0, "center"), ("2007-01-01", "2010-12-01", 0, "center"),
                         ("2020-01-01", "2020-12-01", -3, "right"), ("2022-01-01", "2023-06-01", 3, "left")]:
        xs, ys = (ox, od) if a < "1957" else (nx, nd)
        x, y = ext(xs, ys, a, b, min)
        print("낙폭", x, f"{y:.1f}")
        note(ax, x, y, f"{x.year}년 {x.month}월\n{y:.0f}%", dx=dx, dy=-5, ha=ha, va="top")
    ax.set_ylim(-100, 12)
    date_axis(ax, 10)
    ax.set_xlim(D(1920, 1, 1), D(2030, 12, 1))
    unit(ax, "(%, 그때까지의 최고점 대비. 월별)")
    save(fig, "ch07-us-drawdown", FRED + " (M1109BUSM293NNBR, SPASTT01USM661N, USREC)")


# 2. 1929년 대공황 묶음
def us_1929():
    sx, sy = load("fred_M1109BUSM293NNBR.csv", "1927-01-01", "1937-12-01")
    ux, uy = load("fred_M0892AUSM156SNBR.csv", end="1937-12-01")
    rx, ry = load("fred_M13009USM156NNBR.csv", "1927-01-01", "1937-12-01")
    cx, cy = load("fred_CPIAUCNS.csv", "1926-01-01", "1937-12-01")
    cx, cy = yoy(cx, cy)
    fig, ax = new(4.4, nrows=2, ncols=2)
    a, b = "1927-01-01", "1938-01-01"
    (a1, a2), (a3, a4) = ax
    a1.plot(sx, sy, **STYLES[0])
    p = ext(sx, sy, "1929-01-01", "1930-01-01")
    t = ext(sx, sy, "1931-01-01", "1933-12-01", min)
    note(a1, *p, f"{p[1]:.0f}", dx=4, ha="left")
    note(a1, *t, f"{t[1]:.0f}", dy=-4, va="top")
    print("다우 1929", p, t, f"{(t[1] / p[1] - 1) * 100:.1f}%")
    panel(a1, "다우존스 공업지수(월별)", a, b, 2)
    a2.plot(ux, uy, **STYLES[0])
    m = ext(ux, uy, "1929-01-01", "1937-12-01")
    note(a2, *m, f"{m[1]:.1f}%", dx=4, ha="left")
    print("실업률 1933", m)
    panel(a2, "실업률(%, 계절조정)", a, b, 2)
    a3.step(rx, ry, where="post", **STYLES[0])
    print("할인율", ext(rx, ry, "1929-01-01", "1929-12-01"), ext(rx, ry, "1930-01-01", "1933-12-01", min))
    panel(a3, "뉴욕 연준 할인율(%)", a, b, 2)
    a3.set_ylim(0, 7)
    a4.plot(cx, cy, **STYLES[0])
    a4.axhline(0, color=K70, lw=0.7)
    m = ext(cx, cy, "1930-01-01", "1934-12-01", min)
    note(a4, *m, f"{m[1]:.1f}%", dy=-5, va="top", dx=10)
    print("물가 1929~33", m)
    panel(a4, "소비자물가 상승률(%, 전년 동월 대비)", a, b, 2)
    for x in (a1, a2, a3, a4):
        x.axvline(D(1929, 10, 1), color=K40, lw=0.8, ls=(0, (2, 2)))
    save(fig, "ch07-us-1929", FRED + " (NBER 거시 역사 자료, 미국 노동통계국 CPI)")


# 3. 1970년대 스태그플레이션과 볼커의 금리 인상
def us_1970s():
    cx, cy = yoy(*load("fred_CPIAUCSL.csv", "1971-01-01", "1986-12-01"))
    fx, fy = load("fred_FEDFUNDS.csv", "1972-01-01", "1986-12-01")
    ux, uy = load("fred_UNRATE.csv", "1972-01-01", "1986-12-01")
    mx_, my_ = monthly(*load("fred_MORTGAGE30US.csv", "1972-01-01", "1986-12-31"))
    fig, ax = new(4.4, nrows=2, ncols=2)
    a, b = "1972-01-01", "1987-01-01"
    (a1, a2), (a3, a4) = ax
    for x in (a1, a2, a3, a4):
        for r0, r1 in recessions("1972-01-01"):
            if r0 < D(1987, 1, 1):
                x.axvspan(r0, r1, color=K15, lw=0, zorder=0)
    a1.plot(cx, cy, **STYLES[0])
    for p in [ext(cx, cy, "1974-01-01", "1975-12-01"), ext(cx, cy, "1979-01-01", "1981-12-01")]:
        note(a1, *p, f"{p[1]:.1f}", dy=3)
    panel(a1, "소비자물가 상승률(%)", a, b, 3)
    a2.plot(fx, fy, **STYLES[0])
    p = ext(fx, fy, "1979-01-01", "1984-12-01")
    note(a2, *p, f"{p[1]:.1f}", dx=4, dy=-2, ha="left")
    print("연방기금금리 최고", p)
    panel(a2, "연방기금금리(%, 월평균)", a, b, 3)
    a3.plot(ux, uy, **STYLES[0])
    for p in [ext(ux, uy, "1975-01-01", "1975-12-01"), ext(ux, uy, "1982-01-01", "1983-12-01")]:
        note(a3, *p, f"{p[1]:.1f}", dy=3)
    print("실업률", ext(ux, uy, "1975-01-01", "1975-12-01"), ext(ux, uy, "1982-01-01", "1983-12-01"))
    panel(a3, "실업률(%)", a, b, 3)
    a4.plot(mx_, my_, **STYLES[0])
    p = ext(mx_, my_, "1980-01-01", "1983-12-01")
    note(a4, *p, f"{p[1]:.1f}", dx=4, dy=-2, ha="left")
    print("주담대 30년 최고(월평균)", p)
    panel(a4, "30년 고정 주택담보대출 금리(%, 월평균)", a, b, 3)
    for x in (a1, a2, a3, a4):
        x.set_ylim(bottom=0)
        x.axvline(D(1979, 8, 1), color=K40, lw=0.8, ls=(0, (2, 2)))
    save(fig, "ch07-us-1970s", FRED + " (CPIAUCSL, FEDFUNDS, UNRATE, MORTGAGE30US, USREC)")


# 4. 1987년 블랙 먼데이
def us_1987():
    qx, qy = load("fred_NASDAQCOM.csv", "1987-07-01", "1988-06-30")
    sx, sy = load("fred_SPASTT01USM661N.csv", "1985-01-01", "1990-12-01")
    fx, fy = load("fred_DFF.csv", "1987-07-01", "1988-06-30")
    ux, uy = load("fred_UNRATE.csv", "1985-01-01", "1990-12-01")
    fig, ax = new(4.4, nrows=2, ncols=2)
    (a1, a2), (a3, a4) = ax
    a1.plot(qx, qy, color=K100, lw=1.1)
    d = dict(zip(qx, qy))
    note(a1, D(1987, 10, 16), d[D(1987, 10, 16)], f"10월 16일 {d[D(1987, 10, 16)]:.0f}", dx=4, ha="left", dy=2)
    note(a1, D(1987, 10, 19), d[D(1987, 10, 19)], f"10월 19일 {d[D(1987, 10, 19)]:.0f}", dx=6, ha="left", dy=-4, va="top")
    print("나스닥 1987", d[D(1987, 10, 16)], d[D(1987, 10, 19)], (d[D(1987, 10, 19)] / d[D(1987, 10, 16)] - 1) * 100)
    panel(a1, "나스닥 종합지수(일별)", "1987-07-01", "1988-07-01", 1, "%Y")
    a1.xaxis.set_major_locator(mdates.MonthLocator([1, 4, 7, 10]))
    a1.xaxis.set_major_formatter(mdates.DateFormatter("%y.%m"))
    a2.plot(sx, sy, **STYLES[0])
    p = ext(sx, sy, "1987-01-01", "1987-12-01")
    t = ext(sx, sy, "1987-10-01", "1988-12-01", min)
    note(a2, *p, f"{p[1]:.1f}", dy=3)
    note(a2, *t, f"{t[1]:.1f}", dy=-4, va="top")
    back = next((x, y) for x, y in zip(sx, sy) if x > p[0] and y >= p[1])
    print("OECD 미국 주가 1987", p, t, (t[1] / p[1] - 1) * 100, "회복", back)
    panel(a2, "OECD 미국 주가지수(월별, 2015 = 100)", "1985-01-01", "1991-01-01", 1, "%Y")
    a3.plot(fx, fy, color=K100, lw=1.0)
    panel(a3, "연방기금금리(%, 일별 실효)", "1987-07-01", "1988-07-01")
    a3.xaxis.set_major_locator(mdates.MonthLocator([1, 4, 7, 10]))
    a3.xaxis.set_major_formatter(mdates.DateFormatter("%y.%m"))
    a3.set_ylim(4, 10)
    a4.plot(ux, uy, **STYLES[0])
    print("실업률 1987~1989", ext(ux, uy, "1987-09-01", "1989-12-01", min), ext(ux, uy, "1987-09-01", "1989-12-01"))
    panel(a4, "실업률(%)", "1985-01-01", "1991-01-01", 1, "%Y")
    a4.set_ylim(0, 9)
    for x in (a1, a2, a3, a4):
        x.axvline(D(1987, 10, 19), color=K40, lw=0.8, ls=(0, (2, 2)))
    save(fig, "ch07-us-1987", FRED + " (NASDAQCOM, SPASTT01USM661N, DFF, UNRATE)")


# 5. 2000년 닷컴 버블
def us_2000():
    qx, qy = monthly(*load("fred_NASDAQCOM.csv", "1996-01-01", "2005-12-31"))
    sx, sy = load("fred_SPASTT01USM661N.csv", "1996-01-01", "2005-12-01")
    fx, fy = load("fred_FEDFUNDS.csv", "1996-01-01", "2005-12-01")
    ux, uy = load("fred_UNRATE.csv", "1996-01-01", "2005-12-01")
    dx_, dy_ = load("fred_NASDAQCOM.csv", "1999-01-01", "2003-12-31")
    print("나스닥 일별", ext(dx_, dy_, "2000-01-01", "2000-12-31"), ext(dx_, dy_, "2001-01-01", "2003-12-31", min))
    a, b = "1996-01-01", "2006-01-01"
    fig, ax = new(4.4, nrows=2, ncols=2)
    (a1, a2), (a3, a4) = ax
    for x in (a1, a2, a3, a4):
        for r0, r1 in recessions("1996-01-01"):
            if r0 < D(2006, 1, 1):
                x.axvspan(r0, r1, color=K15, lw=0, zorder=0)
    a1.plot(qx, qy, **STYLES[0])
    p, t = ext(qx, qy, "1999-01-01", "2001-01-01"), ext(qx, qy, "2001-01-01", "2003-12-01", min)
    note(a1, *p, f"{p[1]:,.0f}", dx=4, ha="left", dy=-2)
    note(a1, *t, f"{t[1]:,.0f}", dy=-4, va="top")
    print("나스닥 월평균", p, t, (t[1] / p[1] - 1) * 100)
    panel(a1, "나스닥 종합지수(월평균)", a, b, 2)
    a2.plot(sx, sy, **STYLES[0])
    p, t = ext(sx, sy, "1999-01-01", "2001-01-01"), ext(sx, sy, "2001-01-01", "2003-12-01", min)
    note(a2, *p, f"{p[1]:.1f}", dy=3)
    note(a2, *t, f"{t[1]:.1f}", dy=-4, va="top")
    print("OECD 미국 2000", p, t, (t[1] / p[1] - 1) * 100)
    panel(a2, "OECD 미국 주가지수(2015 = 100)", a, b, 2)
    a3.plot(fx, fy, **STYLES[0])
    p, t = ext(fx, fy, "2000-01-01", "2000-12-01"), ext(fx, fy, "2001-01-01", "2004-06-01", min)
    note(a3, *p, f"{p[1]:.2f}", dy=3)
    note(a3, *t, f"{t[1]:.2f}", dy=3)
    print("FF 2000", p, t)
    panel(a3, "연방기금금리(%, 월평균)", a, b, 2)
    a4.plot(ux, uy, **STYLES[0])
    p, t = ext(ux, uy, "2000-01-01", "2000-12-01", min), ext(ux, uy, "2001-01-01", "2004-12-01")
    note(a4, *p, f"{p[1]:.1f}", dy=-4, va="top")
    note(a4, *t, f"{t[1]:.1f}", dy=3)
    print("실업 2000", p, t)
    panel(a4, "실업률(%)", a, b, 2)
    a4.set_ylim(0, 8)
    save(fig, "ch07-us-2000", FRED + " (NASDAQCOM, SPASTT01USM661N, FEDFUNDS, UNRATE, USREC)")


# 6. 2008년 서브프라임 금융위기
def us_2008():
    hx, hy = load("fred_CSUSHPINSA.csv", "2003-01-01", "2013-12-01")
    sx, sy = load("fred_SPASTT01USM661N.csv", "2003-01-01", "2013-12-01")
    fx, fy = load("fred_FEDFUNDS.csv", "2003-01-01", "2013-12-01")
    mx_, my_ = monthly(*load("fred_MORTGAGE30US.csv", "2003-01-01", "2013-12-31"))
    ux, uy = load("fred_UNRATE.csv", "2003-01-01", "2013-12-01")
    a, b = "2003-01-01", "2014-01-01"
    fig, ax = new(4.4, nrows=2, ncols=2)
    (a1, a2), (a3, a4) = ax
    for x in (a1, a2, a3, a4):
        for r0, r1 in recessions("2003-01-01"):
            if r0 < D(2014, 1, 1):
                x.axvspan(r0, r1, color=K15, lw=0, zorder=0)
    a1.plot(hx, hy, **STYLES[0])
    p, t = ext(hx, hy, "2005-01-01", "2008-01-01"), ext(hx, hy, "2008-01-01", "2013-12-01", min)
    note(a1, *p, f"{p[1]:.1f}", dy=3)
    note(a1, *t, f"{t[1]:.1f}", dy=-4, va="top")
    print("케이스실러", p, t, (t[1] / p[1] - 1) * 100)
    panel(a1, "미국 전국 집값 지수(2000년 1월 = 100)", a, b, 2)
    a2.plot(sx, sy, **STYLES[0])
    p, t = ext(sx, sy, "2007-01-01", "2008-01-01"), ext(sx, sy, "2008-01-01", "2010-12-01", min)
    note(a2, *p, f"{p[1]:.1f}", dy=3)
    note(a2, *t, f"{t[1]:.1f}", dx=5, dy=-2, ha="left", va="top")
    print("OECD 미국 2008", p, t, (t[1] / p[1] - 1) * 100)
    panel(a2, "OECD 미국 주가지수(2015 = 100)", a, b, 2)
    a3.plot(fx, fy, **STYLES[0])
    a3.plot(mx_, my_, **STYLES[1])
    a3.text(D(2009, 9, 1), 7.0, "30년 고정 주택담보대출", fontsize=7, color=K70)
    label_end(a3, fx[-1], fy[-1], "연방기금금리", dx=-50, dy=8)
    print("FF 2007~", ext(fx, fy, "2006-01-01", "2007-12-01"), ext(fx, fy, "2009-01-01", "2013-12-01", min))
    panel(a3, "금리(%, 월평균)", a, b, 2)
    a3.set_ylim(0, 8)
    a4.plot(ux, uy, **STYLES[0])
    p, t = ext(ux, uy, "2006-01-01", "2007-12-01", min), ext(ux, uy, "2008-01-01", "2011-12-01")
    note(a4, *p, f"{p[1]:.1f}", dy=-4, va="top")
    note(a4, *t, f"{t[1]:.1f}", dy=3)
    print("실업 2008", p, t)
    panel(a4, "실업률(%)", a, b, 2)
    a4.set_ylim(0, 11.5)
    for x in (a1, a2, a3, a4):
        x.axvline(D(2008, 9, 15), color=K40, lw=0.8, ls=(0, (2, 2)))
    save(fig, "ch07-us-2008", FRED + " (CSUSHPINSA, SPASTT01USM661N, FEDFUNDS 등)")


def kospi(start, end):
    return load("ecos_802Y001_0001000_D.csv", start, end)


# 7. 1997년 외환위기 묶음
def kr_1997():
    ex, ey = load("fred_EXKOUS.csv", "1996-01-01", "2000-12-01")
    cx, cy = load("ecos_721Y001_1010000_M.csv", "1996-01-01", "2000-12-01")
    bx, by = load("ecos_721Y001_7020000_M.csv", "1996-01-01", "2000-12-01")
    ux, uy = load("fred_LRHUTTTTKRM156S.csv", "1996-01-01", "2000-12-01")
    kx, ky = monthly(*kospi("1996-01-01", "2000-12-31"))
    a, b = "1996-01-01", "2001-01-01"
    fig, ax = new(4.4, nrows=2, ncols=2)
    (a1, a2), (a3, a4) = ax
    a1.plot(ex, ey, **STYLES[0])
    p = ext(ex, ey, "1997-06-01", "1998-12-01")
    note(a1, *p, f"{p[1]:,.0f}", dx=4, ha="left", dy=-2)
    q = ext(ex, ey, "1997-01-01", "1997-10-01")
    print("환율 월평균", ext(ex, ey, "1997-10-01", "1997-10-01"), p)
    panel(a1, "원/달러 환율(원, 월평균)", a, b)
    a2.plot(bx, by, **STYLES[0])
    a2.plot(cx, cy, **STYLES[1])
    p = ext(bx, by, "1997-06-01", "1998-12-01")
    note(a2, *p, f"{p[1]:.1f}", dx=4, ha="left", dy=-2)
    p2 = ext(cx, cy, "1997-06-01", "1998-12-01")
    note(a2, *p2, f"{p2[1]:.1f}", dx=4, ha="left", dy=-2)
    print("회사채, 콜", p, p2, ext(cx, cy, "1997-10-01", "1997-10-01"))
    a2.text(D(1999, 6, 1), 14, "회사채 3년(AA-)", fontsize=7, color=K100)
    a2.text(D(1999, 6, 1), 2.0, "콜금리(1일)", fontsize=7, color=K70)
    panel(a2, "금리(%, 월평균)", a, b)
    a2.set_ylim(0, 30)
    a3.plot(ux, uy, **STYLES[0])
    p = ext(ux, uy, "1996-01-01", "1997-10-01", min)
    q = ext(ux, uy, "1998-01-01", "1999-12-01")
    note(a3, *q, f"{q[1]:.1f}", dx=4, ha="left", dy=0)
    print("실업 OECD", ext(ux, uy, "1997-10-01", "1997-10-01"), q)
    panel(a3, "실업률(%, OECD 기준, 계절조정)", a, b)
    a3.set_ylim(0, 10)
    a4.plot(kx, ky, **STYLES[0])
    p = ext(kx, ky, "1996-01-01", "1997-08-01")
    t = ext(kx, ky, "1997-09-01", "1998-12-01", min)
    note(a4, *t, f"{t[1]:.0f}", dy=-4, va="top")
    dx_, dy_ = kospi("1997-01-01", "1998-12-31")
    print("코스피 월평균", p, t, "일별 최저", ext(dx_, dy_, "1997-01-01", "1998-12-31", min),
          "1997-06~ 일별 최고", ext(dx_, dy_, "1997-01-01", "1997-12-31"))
    panel(a4, "코스피(월평균)", a, b)
    for x in (a1, a2, a3, a4):
        x.axvline(D(1997, 11, 21), color=K40, lw=0.8, ls=(0, (2, 2)))
    save(fig, "ch07-kr-1997", ECOS + "(콜금리, 회사채, 코스피), " + FRED + "(EXKOUS, OECD 실업률)")


# 8. 2003년 카드 대란 묶음
def kr_2003():
    gx, gy = load("ecos_601Y003_201010_00_Q.csv", "2002-01-01", "2006-12-01", scale=1e-6)
    hx, hy = load("ecos_601Y003_201030_00_Q.csv", "2002-01-01", "2006-12-01", scale=1e-6)
    sx, sy = load("ecos_200Y102_10222_Q.csv", "2000-01-01", "2006-12-01")
    ux, uy = load("ecos_901Y027_I61BC_I28B_M.csv", "2000-01-01", "2006-12-01")
    cx, cy = load("ecos_721Y001_1010000_M.csv", "2000-01-01", "2006-12-01")
    a, b = "2000-01-01", "2007-01-01"
    fig, ax = new(4.4, nrows=2, ncols=2)
    (a1, a2), (a3, a4) = ax
    w = 60
    a1.bar(hx, hy, width=w, color=K100, label="현금서비스")
    a1.bar(gx, gy, width=w, bottom=hy, color=K15, edgecolor=K70, lw=0.4)
    a1.text(D(2004, 9, 1), 75, "위: 일반구매", fontsize=7, color=K70)
    a1.text(D(2004, 9, 1), 63, "아래: 현금서비스", fontsize=7, color=K100)
    print("카드 현금서비스(조 원)", list(zip(hx, [round(v, 1) for v in hy])))
    print("카드 일반구매(조 원)", list(zip(gx, [round(v, 1) for v in gy])))
    panel(a1, "개인 신용카드 이용금액(조 원, 분기)", "2001-10-01", b)
    a2.bar(sx, sy, width=70, color=[K100 if v < 0 else K40 for v in sy])
    a2.axhline(0, color=K70, lw=0.7)
    print("민간소비", list(zip(sx, sy)))
    panel(a2, "민간소비 증가율(%, 실질, 전년 동기 대비)", a, b)
    a3.plot(ux, uy, **STYLES[0])
    print("실업 2001~2005", ext(ux, uy, "2002-01-01", "2002-12-01", min), ext(ux, uy, "2003-01-01", "2005-12-01"))
    panel(a3, "실업률(%, 계절조정)", a, b)
    a3.set_ylim(0, 6)
    a4.plot(cx, cy, **STYLES[0])
    print("콜 2002~2005", ext(cx, cy, "2002-01-01", "2003-06-01"), ext(cx, cy, "2003-06-01", "2005-12-01", min))
    panel(a4, "콜금리(%, 월평균)", a, b)
    a4.set_ylim(0, 6)
    for x in (a1, a2, a3, a4):
        x.xaxis.set_major_locator(mdates.YearLocator(2))
    save(fig, "ch07-kr-2003", ECOS + " (신용카드 이용실적, 국민계정, 경제활동인구, 시장금리)")


# 9. 2008년 한국 묶음
def kr_2008():
    ex, ey = load("fred_DEXKOUS.csv", "2007-01-01", "2010-12-31")
    rx, ry = load("ecos_722Y001_0101000_M.csv", "2007-01-01", "2010-12-01")
    ux, uy = load("ecos_901Y027_I61BC_I28B_M.csv", "2007-01-01", "2010-12-01")
    kx, ky = kospi("2007-01-01", "2010-12-31")
    a, b = "2007-01-01", "2011-01-01"
    fig, ax = new(4.4, nrows=2, ncols=2)
    (a1, a2), (a3, a4) = ax
    a1.plot(ex, ey, color=K100, lw=1.0)
    p = ext(ex, ey, "2008-09-01", "2009-06-01")
    note(a1, *p, f"{p[1]:,.0f}", dx=4, ha="left", dy=0)
    print("환율 일별 2008", ext(ex, ey, "2008-09-01", "2008-09-12"), p, ext(ex, ey, "2009-01-01", "2009-06-30"))
    panel(a1, "원/달러 환율(원, 일별)", a, b)
    a2.step(rx, ry, where="post", **STYLES[0])
    panel(a2, "한국은행 기준금리(%, 월말)", a, b)
    a2.set_ylim(0, 6)
    a3.plot(ux, uy, **STYLES[0])
    p = ext(ux, uy, "2008-01-01", "2008-09-01", min)
    q = ext(ux, uy, "2008-10-01", "2010-12-01")
    note(a3, *q, f"{q[1]:.1f}", dy=3)
    print("실업 2008", p, q)
    panel(a3, "실업률(%, 계절조정)", a, b)
    a3.set_ylim(0, 5)
    a4.plot(kx, ky, color=K100, lw=1.0)
    p = ext(kx, ky, "2007-01-01", "2007-12-31")
    t = ext(kx, ky, "2008-01-01", "2009-12-31", min)
    note(a4, *p, f"{p[1]:,.0f}", dy=3)
    note(a4, *t, f"{t[1]:,.0f}", dy=-4, va="top")
    print("코스피 2008", p, t, (t[1] / p[1] - 1) * 100)
    panel(a4, "코스피(일별)", a, b)
    for x in (a1, a2, a3, a4):
        x.axvline(D(2008, 9, 15), color=K40, lw=0.8, ls=(0, (2, 2)))
    save(fig, "ch07-kr-2008", ECOS + "(기준금리, 실업률, 코스피), " + FRED + "(DEXKOUS)")


# 10. 코스피 낙폭(1995~)
def kr_drawdown():
    kx, ky = kospi("1995-01-01", "2026-12-31")
    dd = drawdown(ky)
    fig, ax = new(3.0)
    ax.fill_between(kx, dd, 0, color=K15, lw=0)
    ax.plot(kx, dd, color=K100, lw=0.8)
    for a, b, lab, dx in [("1997-01-01", "1999-01-01", "1998년", 0), ("2000-01-01", "2001-12-31", "2001년", 6),
                          ("2002-06-01", "2003-12-31", "2003년", 6),
                          ("2008-01-01", "2009-06-30", "2008년", 0), ("2020-01-01", "2020-12-31", "2020년", 0),
                          ("2022-01-01", "2023-12-31", "2022년", 6), ("2026-06-23", "2026-12-31", "2026년", -4)]:
        x, y = ext(kx, dd, a, b, min)
        print("코스피 낙폭", lab, x, f"{y:.1f}")
        note(ax, x, y, f"{lab}\n{y:.0f}%", dx=dx, dy=-5, va="top", ha="right" if dx < 0 else "center")
    ax.set_ylim(-90, 5)
    date_axis(ax, 5)
    ax.set_xlim(D(1995, 1, 1), D(2027, 6, 1))
    unit(ax, "(%, 그때까지의 최고점 대비. 일별 종가)")
    save(fig, "ch07-kr-drawdown", ECOS + " (802Y001 코스피지수)")


# 11. 한국 실업률(1990~)
def kr_unemp():
    ux, uy = load("fred_LRHUTTTTKRM156S.csv")
    fig, ax = new(2.9)
    ax.plot(ux, uy, **STYLES[0])
    for a, b, dx in [("1998-01-01", "1999-12-01", 5), ("2003-01-01", "2004-12-01", 0), ("2009-01-01", "2010-12-01", 0),
                     ("2020-01-01", "2021-12-01", 0)]:
        x, y = ext(ux, uy, a, b)
        print("한국 실업 OECD", x, y)
        note(ax, x, y, f"{x.year}년 {x.month}월 {y:.1f}", dx=dx, ha="left" if dx else "center", dy=3)
    print("직전", ext(ux, uy, "1996-01-01", "1997-10-01", min))
    label_end(ax, ux[-1], uy[-1], f"{uy[-1]:.1f}")
    ax.set_ylim(0, 9.5)
    date_axis(ax, 5)
    ax.set_xlim(D(1990, 1, 1), D(2028, 1, 1))
    unit(ax, "(%, OECD 기준, 계절조정)")
    save(fig, "ch07-kr-unemp", FRED + " (OECD, LRHUTTTTKRM156S)")


# 12. 한국 주택매매가격지수(1986~)
def kr_house():
    hx, hy = load("ecos_901Y062_P63A_M.csv")
    fig, ax = new(3.0)
    ax.plot(hx, hy, **STYLES[0])
    pts = [("1990-01-01", "1992-12-01", max), ("1997-01-01", "1997-12-01", max), ("1998-01-01", "1999-12-01", min),
           ("2021-01-01", "2022-12-01", max), ("2023-01-01", "2024-12-01", min)]
    found = []
    for a, b, fn in pts:
        x, y = ext(hx, hy, a, b, fn)
        found.append((x, y))
        print("집값", x, y)
        note(ax, x, y, f"{x.year}.{x.month}", dy=4 if fn is max else -5, va="bottom" if fn is max else "top")
    (x1, y1), (x2, y2) = found[1], found[2]
    print("1997→1998", (y2 / y1 - 1) * 100)
    (x3, y3), (x4, y4) = found[3], found[4]
    print("2022→2023/24", (y4 / y3 - 1) * 100)
    print("2008", ext(hx, hy, "2008-01-01", "2009-12-01"), ext(hx, hy, "2008-09-01", "2009-06-01", min))
    label_end(ax, hx[-1], hy[-1], f"{hy[-1]:.1f}")
    ax.set_ylim(0, 120)
    date_axis(ax, 5)
    ax.set_xlim(D(1986, 1, 1), D(2028, 6, 1))
    unit(ax, "(지수, 2026년 1월 = 100, 전국 주택 종합)")
    save(fig, "ch07-kr-house", ECOS + " (901Y062 주택매매가격지수)")


def main():
    us_drawdown()
    us_1929()
    us_1970s()
    us_1987()
    us_2000()
    us_2008()
    kr_2003()
    kr_unemp()
    kr_house()
    try:
        load("ecos_802Y001_0001000_D.csv")
    except FileNotFoundError:
        print("코스피 일별 자료가 없어 kr_1997, kr_2008, kr_drawdown을 건너뜁니다.")
        return
    kr_1997()
    kr_2008()
    kr_drawdown()


if __name__ == "__main__":
    main()
