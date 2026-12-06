#!/usr/bin/env python3
"""11장 "AI와 함께 쓰는 우리 집 경제 주간 보고서" 통계 그래프. 실행: python3 book/tools/make_charts.py 11

주간 보고서에 넣는 그래프의 예를 실제 공개 통계로 그린다. 받아 둔 자료(book/data/, 모두 한국은행 ECOS):
  ecos_731Y001_0000001_D.csv       원/미국달러 매매기준율(일별, 2026-06-01~)        <- 11장에서 받음
  ecos_817Y002_010200000_D.csv     국고채(3년) 금리(일별, 2026-06-01~)              <- 11장에서 받음
  ecos_722Y001_0101000_D.csv       한국은행 기준금리(일별, 2026-01-01~)             <- 11장에서 받음
  ecos_722Y001_0101000_M.csv       한국은행 기준금리(월말)
  ecos_721Y001_5020000_M.csv       국고채(3년) 금리(월)
  ecos_901Y009_0_M.csv             소비자물가지수 총지수
  ecos_901Y010_DB_M.csv            소비자물가지수 식료품 및 에너지 제외 지수
  ecos_731Y004_0000001_0000100_M.csv  원/미국달러 매매기준율 월평균
  ecos_901Y067_I16D_M.csv, ..._I16E_M.csv  경기종합지수 동행, 선행 순환변동치(원자료는 국가데이터처)
  ecos_901Y027_I61BC_I28B_M.csv    실업률(계절조정, 원자료는 국가데이터처)
  ecos_121Y006_BECBLA0302_M.csv, ..._BECBLA03041_M.csv  예금은행 주택담보대출, 전세자금대출 금리(신규취급액)
  ecos_901Y063_P64AC_M.csv, ecos_901Y062_P63AC_M.csv  아파트 전세가격지수, 매매가격지수(KB, 10장과 같은 자료)
주간 묶음은 그 주(월~일)의 마지막 거래일 값이다.
"""
import datetime as dt

from charts import *  # noqa: F401,F403
from charts import K100, K70, K40, K15, WHITE, STYLES, load, new, date_axis, label_end, unit, save
import matplotlib.dates as mdates  # noqa: E402

ECOS = "한국은행 ECOS"


def d(s):
    return dt.date.fromisoformat(s)


def yoy_series(name, start):
    xs, ys = load(name)
    idx = {x: y for x, y in zip(xs, ys)}
    ox, oy = [], []
    for x, y in zip(xs, ys):
        p = dt.date(x.year - 1, x.month, 1)
        if x >= d(start) and p in idx:
            ox.append(x)
            oy.append((y / idx[p] - 1) * 100)
    return ox, oy


def weekly_last(xs, ys):
    """일별 자료를 주(ISO 주) 단위로 묶어 그 주 마지막 값을 고른다."""
    wk = {}
    for x, y in zip(xs, ys):
        wk[x.isocalendar()[:2]] = (x, y)
    keys = sorted(wk)
    return [wk[k][0] for k in keys], [wk[k][1] for k in keys]


def month_axis(ax, every=3):
    ax.xaxis.set_major_locator(mdates.MonthLocator(bymonth=range(1, 13, every)))
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%y.%m"))


# 1. 꼭지별 그래프 여섯 장(최근 2년, 같은 양식)
def six_panels():
    fig, axes = new(4.6, ncols=3, nrows=2)
    start = "2024-11-01"
    panels = []

    a = axes[0][0]
    bx, by = load("ecos_722Y001_0101000_M.csv", start=start)
    tx, ty = load("ecos_721Y001_5020000_M.csv", start=start)
    a.step(bx, by, where="post", color=K40, lw=1.6)
    a.plot(tx, ty, **STYLES[0])
    a.set_ylim(2, 4.5)
    a.text(bx[1] + (bx[1] - bx[0]) * 0, 2.08, "기준금리(옅은 계단)", fontsize=6.8, color=K70)
    a.text(0.05, 0.9, "국고채 3년(실선)", transform=a.transAxes, fontsize=6.8, color=K70)
    panels.append((a, "금리", "(연 %)"))

    a = axes[0][1]
    cx, cy = yoy_series("ecos_901Y009_0_M.csv", start)
    a.plot(cx, cy, **STYLES[0])
    a.axhline(2, color=K70, lw=0.8, ls=(0, (2, 2)))
    a.text(0.05, 0.9, "점선은 목표 2%", transform=a.transAxes, fontsize=6.8, color=K70)
    a.set_ylim(1, 4)
    panels.append((a, "물가: 소비자물가 상승률", "(전년 동월 대비, %)"))

    a = axes[0][2]
    fx, fy = load("ecos_731Y004_0000001_0000100_M.csv", start=start)
    a.plot(fx, fy, **STYLES[0])
    a.set_ylim(1250, 1600)
    panels.append((a, "환율: 원/달러 월평균", "(원)"))

    a = axes[1][0]
    gx, gy = load("ecos_901Y067_I16D_M.csv", start=start)
    a.plot(gx, gy, **STYLES[0])
    a.axhline(100, color=K70, lw=0.8, ls=(0, (2, 2)))
    a.set_ylim(97, 104)
    panels.append((a, "경기: 동행지수 순환변동치", "(추세 = 100)"))

    a = axes[1][1]
    ux, uy = load("ecos_901Y027_I61BC_I28B_M.csv", start=start)
    a.plot(ux, uy, **STYLES[0])
    a.set_ylim(2, 3.5)
    panels.append((a, "일자리: 실업률(계절조정)", "(%)"))

    a = axes[1][2]
    jx, jy = yoy_series("ecos_901Y063_P64AC_M.csv", start)
    sx, sy = yoy_series("ecos_901Y062_P63AC_M.csv", start)
    a.plot(jx, jy, **STYLES[0])
    a.plot(sx, sy, **STYLES[1])
    a.axhline(0, color=K70, lw=0.6)
    a.set_ylim(-2, 7)
    a.text(0.05, 0.9, "전셋값(실선), 집값(파선)", transform=a.transAxes, fontsize=6.8, color=K70)
    panels.append((a, "집: 아파트 전셋값과 집값", "(전년 동월 대비, %)"))

    for a, title, u in panels:
        a.set_title(title, loc="left", fontsize=8, pad=14)
        a.text(0, 1.02, u, transform=a.transAxes, ha="left", va="bottom", fontsize=6.8, color=K70)
        a.set_xlim(d("2024-11-01"), d("2026-12-31"))
        a.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1]))
        a.xaxis.set_minor_locator(mdates.MonthLocator(bymonth=[7]))
        a.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
        a.tick_params(labelsize=6.8)
    save(fig, "ch11-six-panels", ECOS + "(기준금리, 시장금리, 소비자물가, 환율, 경기종합지수, 실업률, 주택전세가격지수와 주택매매가격지수(KB))")


# 2. 원/달러 환율(일별)과 주간 마감 값
def fx_daily():
    fig, ax = new(2.9)
    xs, ys = load("ecos_731Y001_0000001_D.csv", start="2026-06-01")
    wx, wy = weekly_last(xs, ys)
    ax.axvspan(d("2026-11-09"), d("2026-12-06"), color=K15, lw=0, zorder=0)
    ax.text(d("2026-11-22"), 1585, "최근 4주", ha="center", fontsize=7, color=K70)
    ax.plot(xs, ys, color=K40, lw=1.0)
    ax.plot(wx, wy, color=K100, lw=0, marker="o", ms=3.2)
    label_end(ax, xs[-1], ys[-1], f"{ys[-1]:,.1f}원", dx=5)
    ax.set_ylim(1300, 1600)
    ax.set_xlim(d("2026-06-01"), d("2026-12-31"))
    month_axis(ax, 1)
    unit(ax, "(원, 매매기준율, 점은 그 주 마지막 거래일)")
    save(fig, "ch11-fx-daily", ECOS + "(주요국 통화의 대원화환율, 일별)")


# 3. 국고채 3년 금리(일별)와 기준금리
def bond_daily():
    fig, ax = new(2.9)
    xs, ys = load("ecos_817Y002_010200000_D.csv", start="2026-06-01")
    bx, by = load("ecos_722Y001_0101000_D.csv", start="2026-06-01")
    ax.plot(xs, ys, **STYLES[0])
    ax.step(bx, by, where="post", color=K40, lw=1.8)
    label_end(ax, xs[-1], ys[-1], "국고채 3년", dy=6)
    label_end(ax, bx[-1], by[-1], "기준금리", dy=-6)
    for day, txt in (("2026-07-16", "2.75%"), ("2026-08-27", "3.00%"), ("2026-11-26", "3.25%")):
        v = dict(zip(bx, by))[d(day)]
        ax.annotate(txt, (d(day), v), xytext=(-4, -12), textcoords="offset points", ha="right", fontsize=7, color=K70)
    ax.set_ylim(2.25, 4.5)
    ax.set_xlim(d("2026-06-01"), d("2027-01-15"))
    month_axis(ax, 1)
    unit(ax, "(연 %)")
    save(fig, "ch11-bond-daily", ECOS + "(시장금리 일별, 한국은행 기준금리)")


# 4. 소비자물가 상승률과 근원물가(최근 3년)
def cpi_recent():
    fig, ax = new(2.8)
    cx, cy = yoy_series("ecos_901Y009_0_M.csv", "2024-01-01")
    kx, ky = yoy_series("ecos_901Y010_DB_M.csv", "2024-01-01")
    ax.plot(cx, cy, **STYLES[0])
    ax.plot(kx, ky, **STYLES[1])
    ax.axhline(2, color=K70, lw=0.8, ls=(0, (2, 2)))
    ax.text(d("2026-09-15"), 1.83, "물가안정목표 2%", fontsize=7, color=K70, ha="center")
    label_end(ax, cx[-1], cy[-1], f"소비자물가 {cy[-1]:.1f}%", dy=-6)
    label_end(ax, kx[-1], ky[-1], f"근원물가 {ky[-1]:.1f}%", dy=6)
    ax.set_ylim(0.5, 4)
    ax.set_xlim(d("2024-01-01"), d("2027-06-01"))
    month_axis(ax, 6)
    unit(ax, "(전년 동월 대비, %)")
    save(fig, "ch11-cpi-recent", ECOS + "(소비자물가지수 총지수, 식료품 및 에너지 제외 지수)")


# 5. 대출 금리와 기준금리(최근 3년)
def loan_recent():
    fig, ax = new(2.8)
    hx, hy = load("ecos_121Y006_BECBLA0302_M.csv", start="2024-01-01")
    jx, jy = load("ecos_121Y006_BECBLA03041_M.csv", start="2024-01-01")
    bx, by = load("ecos_722Y001_0101000_M.csv", start="2024-01-01")
    ax.plot(hx, hy, **STYLES[0])
    ax.plot(jx, jy, **STYLES[1])
    ax.step(bx, by, where="post", color=K40, lw=1.6)
    label_end(ax, hx[-1], hy[-1], "주택담보대출", dy=5)
    label_end(ax, jx[-1], jy[-1], "전세자금대출", dy=-5)
    label_end(ax, bx[-1], by[-1], "기준금리")
    ax.set_ylim(2, 5.5)
    ax.set_xlim(d("2024-01-01"), d("2027-06-01"))
    month_axis(ax, 6)
    unit(ax, "(연 %, 대출금리는 신규취급액 기준)")
    save(fig, "ch11-loan-recent", ECOS + "(예금은행 대출금리, 한국은행 기준금리)")


# 6. 경기종합지수 순환변동치(최근 4년)
def cycle_recent():
    fig, ax = new(2.8)
    gx, gy = load("ecos_901Y067_I16D_M.csv", start="2023-01-01")
    lx, ly = load("ecos_901Y067_I16E_M.csv", start="2023-01-01")
    ax.plot(gx, gy, **STYLES[0])
    ax.plot(lx, ly, **STYLES[1])
    ax.axhline(100, color=K70, lw=0.8, ls=(0, (2, 2)))
    label_end(ax, gx[-1], gy[-1], "동행", dy=-5)
    label_end(ax, lx[-1], ly[-1], "선행", dy=5)
    ax.set_ylim(96, 106)
    ax.set_xlim(d("2023-01-01"), d("2027-03-01"))
    month_axis(ax, 6)
    unit(ax, "(추세 = 100)")
    save(fig, "ch11-cycle-recent", ECOS + "(경기종합지수 순환변동치, 원자료 국가데이터처)")


# 7. 원/달러 환율의 주간 변화율(26주)
def fx_weekly_change():
    fig, ax = new(2.7)
    xs, ys = load("ecos_731Y001_0000001_D.csv", start="2026-06-01")
    wx, wy = weekly_last(xs, ys)
    cx = wx[1:]
    cv = [(wy[i] / wy[i - 1] - 1) * 100 for i in range(1, len(wy))]
    ax.bar(cx, cv, width=4.5, color=[K100 if v > 0 else K40 for v in cv], lw=0)
    ax.axhline(0, color=K100, lw=0.6)
    for lim in (1, -1):
        ax.axhline(lim, color=K70, lw=0.7, ls=(0, (2, 2)))
    ax.text(d("2026-06-03"), 1.12, "+1%", fontsize=7, color=K70)
    ax.text(d("2026-06-03"), -1.42, "-1%", fontsize=7, color=K70)
    ax.set_ylim(-4, 4)
    ax.set_xlim(d("2026-06-01"), d("2026-12-10"))
    month_axis(ax, 1)
    unit(ax, "(지난주 마지막 거래일 대비, %, 검은 막대는 오른 주)")
    save(fig, "ch11-fx-weekly", ECOS + "(주요국 통화의 대원화환율, 일별)")


def main():
    six_panels()
    fx_daily()
    bond_daily()
    cpi_recent()
    loan_recent()
    cycle_recent()
    fx_weekly_change()


if __name__ == "__main__":
    main()
