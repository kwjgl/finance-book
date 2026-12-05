"""1장 통계 그래프. 실행: python3 book/tools/make_charts.py 01

쓰는 자료(book/data/, 모두 한국은행 ECOS에서 받음):
  ch01_cpi_1965.csv                    소비자물가지수 총지수(2020=100), 1965.1~ (901Y009 0, 1965년부터 받은 것을 1장용으로 따로 둠)
  ecos_722Y001_0101000_M.csv           한국은행 기준금리
  ecos_731Y004_0000001_0000100_M.csv   원/달러 환율(매매기준율, 월평균)
  ecos_901Y027_I61BC_I28A_M.csv        실업률(원계열)
  ecos_901Y027_I61BC_I28B_M.csv        실업률(계절조정)
  ecos_200Y102_10111_Q.csv             실질 GDP 성장률(계절조정, 전기 대비)
  ecos_511Y002_FME_99988_M.csv         소비자심리지수
"""
import datetime as dt

import matplotlib.dates as mdates
import matplotlib.ticker as mticker

from charts import *  # noqa: F401,F403
from charts import K100, K70, K40, K15, load, new, date_axis, label_end, unit, save

CPI = "ch01_cpi_1965.csv"
SRC_CPI = "국가데이터처 소비자물가조사(한국은행 ECOS에서 받음)"


def mom(xs, ys):
    return xs[1:], [(ys[i] / ys[i - 1] - 1) * 100 for i in range(1, len(ys))]


def yoy12(xs, ys):
    return xs[12:], [(ys[i] / ys[i - 12] - 1) * 100 for i in range(12, len(ys))]


def cpi_level():
    xs, ys = load(CPI, "2019-01-01")
    fig, ax = new()
    ax.plot(xs, ys, color=K100, lw=1.5)
    ax.set_xlim(xs[0], xs[-1] + dt.timedelta(days=150))
    date_axis(ax, 1)
    ax.plot([xs[-1]], [ys[-1]], "o", color=K100, ms=3.5)
    label_end(ax, xs[-1], ys[-1], f"{ys[-1]:.2f}", dx=5)
    unit(ax, "(2020년=100)")
    save(fig, "ch01-cpi-level", SRC_CPI)


def cpi_mom():
    xs, ys = load(CPI, "2018-12-01")
    mx, my = mom(xs, ys)
    fig, ax = new()
    ax.bar(mx, my, width=22, color=[K100 if v < 0 else K40 for v in my], lw=0)
    ax.axhline(0, color=K70, lw=0.6)
    date_axis(ax, 1)
    ax.set_xlim(mx[0] - dt.timedelta(days=20), mx[-1] + dt.timedelta(days=20))
    unit(ax, "(전월 대비, %)")
    save(fig, "ch01-cpi-mom", SRC_CPI)


def cpi_yoy():
    xs, ys = load(CPI, "2018-01-01")
    yx, yy = yoy12(xs, ys)
    fig, ax = new()
    ax.axhline(2, color=K70, lw=0.8, ls=(0, (2, 2)))
    ax.text(yx[0] + dt.timedelta(days=40), 2.15, "물가안정목표 2%", fontsize=7, color=K70, va="bottom")
    ax.axhline(0, color=K70, lw=0.6)
    ax.plot(yx, yy, color=K100, lw=1.5)
    i = max(range(len(yy)), key=lambda k: yy[k])
    ax.plot([yx[i]], [yy[i]], "o", color=K100, ms=3.5)
    ax.annotate(f"{yx[i].year}년 {yx[i].month}월 {yy[i]:.1f}%", (yx[i], yy[i]), xytext=(6, 0),
                textcoords="offset points", fontsize=7.5, va="center")
    ax.plot([yx[-1]], [yy[-1]], "o", color=K100, ms=3.5)
    label_end(ax, yx[-1], yy[-1], f"{yy[-1]:.1f}%", dx=5)
    ax.set_xlim(yx[0], yx[-1] + dt.timedelta(days=150))
    date_axis(ax, 1)
    unit(ax, "(전년 동월 대비, %)")
    save(fig, "ch01-cpi-yoy", SRC_CPI)


def _fx():
    return load("ecos_731Y004_0000001_0000100_M.csv", "2025-07-01")


def _fx_axis(ax, xs):
    ax.xaxis.set_major_locator(mdates.MonthLocator((1, 4, 7, 10)))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y.%m"))
    ax.set_xlim(xs[0] - dt.timedelta(days=15), xs[-1] + dt.timedelta(days=15))


def axis_cut():
    xs, ys = _fx()
    fig, ax = new(2.6)
    ax.plot(xs, ys, color=K100, lw=1.8)
    ax.set_ylim(1330, 1540)
    _fx_axis(ax, xs)
    ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    unit(ax, "(원, 월평균)")
    save(fig, "ch01-axis-cut", "한국은행 ECOS(원/달러 매매기준율 월평균)")


def axis_full():
    xs, ys = _fx()
    fig, ax = new(2.6)
    ax.plot(xs, ys, color=K100, lw=1.8)
    ax.set_ylim(0, 1700)
    _fx_axis(ax, xs)
    ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    unit(ax, "(원, 월평균)")
    save(fig, "ch01-axis-full", "한국은행 ECOS(원/달러 매매기준율 월평균)")


def seasonal():
    ax_, ay = load("ecos_901Y027_I61BC_I28A_M.csv", "2022-01-01")
    bx, by = load("ecos_901Y027_I61BC_I28B_M.csv", "2022-01-01")
    fig, ax = new()
    ax.plot(ax_, ay, color=K40, lw=1.4)
    ax.plot(bx, by, color=K100, lw=1.6)
    label_end(ax, ax_[-1], ay[-1], "원계열", dx=5, dy=-4, color=K70)
    label_end(ax, bx[-1], by[-1], "계절조정", dx=5, dy=4)
    ax.set_xlim(bx[0], bx[-1] + dt.timedelta(days=200))
    ax.set_ylim(0, 5)
    date_axis(ax, 1)
    unit(ax, "(%)")
    save(fig, "ch01-seasonal", "국가데이터처 경제활동인구조사(한국은행 ECOS에서 받음)")


def log_scale():
    xs, ys = load(CPI, "1965-01-01")
    fig, (a, b) = new(2.7, ncols=2)
    for ax in (a, b):
        ax.plot(xs, ys, color=K100, lw=1.3)
        date_axis(ax, 10)
        ax.set_xlim(xs[0], xs[-1])
    a.set_ylim(0, 130)
    a.set_title("보통 눈금(2020년=100)", loc="left", fontsize=8)
    b.set_yscale("log")
    b.set_ylim(2, 160)
    b.yaxis.set_major_locator(mticker.FixedLocator([2.5, 5, 10, 20, 40, 80, 160]))
    b.yaxis.set_minor_locator(mticker.NullLocator())
    b.yaxis.set_major_formatter(mticker.FuncFormatter(lambda v, p: f"{v:g}"))
    b.set_title("로그 눈금(한 칸마다 두 배)", loc="left", fontsize=8)
    for ax in (a, b):
        ax.tick_params(axis="x", labelsize=7)
    save(fig, "ch01-log", SRC_CPI)


def six():
    panels = [
        ("기준금리(연 %)", "ecos_722Y001_0101000_M.csv", None),
        ("소비자물가 상승률(전년 동월 대비, %)", CPI, "yoy"),
        ("원/달러 환율(원, 월평균)", "ecos_731Y004_0000001_0000100_M.csv", None),
        ("실업률(계절조정, %)", "ecos_901Y027_I61BC_I28B_M.csv", None),
        ("실질 GDP 성장률(전기 대비, %)", "ecos_200Y102_10111_Q.csv", "bar"),
        ("소비자심리지수(기준 100)", "ecos_511Y002_FME_99988_M.csv", "ref100"),
    ]
    fig, axes = new(5.0, ncols=2, nrows=3)
    for ax, (title, f, kind) in zip(axes.flat, panels):
        start = "2014-01-01" if kind == "yoy" else "2015-01-01"
        xs, ys = load(f, start)
        if kind == "yoy":
            xs, ys = yoy12(xs, ys)
        if kind == "bar":
            ax.bar(xs, ys, width=60, color=[K100 if v < 0 else K40 for v in ys], lw=0)
            ax.axhline(0, color=K70, lw=0.6)
        else:
            if kind == "ref100":
                ax.axhline(100, color=K70, lw=0.7, ls=(0, (2, 2)))
            ax.plot(xs, ys, color=K100, lw=1.2)
        ax.set_title(title, loc="left", fontsize=7.8)
        ax.set_xlim(dt.date(2015, 1, 1), dt.date(2026, 12, 31))
        date_axis(ax, 3)
        ax.tick_params(labelsize=7)
        if "환율" in title:
            ax.yaxis.set_major_formatter(mticker.StrMethodFormatter("{x:,.0f}"))
    save(fig, "ch01-six", "한국은행 ECOS(기준금리, 환율, GDP, 소비자심리지수), 국가데이터처(물가, 실업률)")


def main():
    six()
    cpi_level()
    cpi_mom()
    cpi_yoy()
    axis_cut()
    axis_full()
    seasonal()
    log_scale()
