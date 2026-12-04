#!/usr/bin/env python3
"""4장 "미국 달러와 환율" 통계 그래프. 결과는 book/figures/ch04-*.svg.

실행(저장소 맨 위 폴더에서):  python3 book/tools/make_charts.py 04
자료(book/data/, 2026-12-04 받음):
  FRED  EXKOUS(원/달러 월평균), DEXKOUS(원/달러 일별), FEDFUNDS, DFEDTAR, DFEDTARU,
        DTWEXBGS(달러 인덱스, 넓은 범위), DTWEXAFEGS(선진국 통화 대비), TWEXMMTH(주요 통화 대비, 1973~2019),
        WALCL(연준 총자산), M2SL(미국 M2), TRESEGKRM052N(한국 외환보유액, 금 제외),
        DEXJPUS, DEXUSEU, DEXUSUK, DEXCHUS, DEXINUS, DEXMXUS, DEXBZUS(각국 통화의 달러 환율),
        POILDUBUSDM(두바이유 월평균)
  ECOS  722Y001 0101000(한국은행 기준금리), 401Y015 *AA W/C(수입물가지수 총지수, 원화기준과 계약통화기준)
        ECOS 수입물가 파일은 받은 뒤 이름의 '*'를 빼서 ecos_401Y015_AA_W_M.csv, ecos_401Y015_AA_C_M.csv 로 바꿨다.
"""
import datetime as dt

from charts import *  # noqa: F401,F403
from charts import K100, K70, K40, K15, WHITE, load, new, date_axis, shade, label_end, unit, save, yoy

FRED = "미국 세인트루이스 연방준비은행 FRED"
FED_BOARD = "미국 연방준비제도(FRED에서 받음)"


def monthly(xs, ys, how="mean"):
    """일별, 주별 자료를 월 단위로 묶는다(평균 또는 월말 값). 날짜는 그달 1일."""
    out = {}
    for x, y in zip(xs, ys):
        out.setdefault(dt.date(x.year, x.month, 1), []).append(y)
    ks = sorted(out)
    return ks, [sum(out[k]) / len(out[k]) if how == "mean" else out[k][-1] for k in ks]


def peak_note(ax, x, y, text, dx=0, dy=8, ha="center"):
    ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points", ha=ha, va="bottom",
                fontsize=7, color=K100)


# 1. 원/달러 환율 1997~최근, 위기 구간 음영
def krw_usd():
    xs, ys = load("fred_EXKOUS.csv", start="1997-01-01")
    fig, ax = new(3.1)
    ax.set_ylim(700, 1800)
    for a, b, lab, tx, ha in [("1997-11-01", "1998-06-01", "외환위기", "1998-09-01", "left"),
                              ("2008-09-01", "2009-03-01", "금융위기", "2008-06-01", "right"),
                              ("2020-03-01", "2020-05-01", "코로나", "2020-01-01", "right"),
                              ("2022-03-01", "2022-10-01", "금리 급등", "2022-12-01", "left")]:
        shade(ax, a, b)
        ax.text(dt.date.fromisoformat(tx), 1760, lab, fontsize=7, color=K70, ha=ha, va="top")
    ax.plot(xs, ys, **STYLES[0])
    d = dict(zip(xs, ys))
    peak_note(ax, dt.date(1998, 1, 1), d[dt.date(1998, 1, 1)], f"{d[dt.date(1998, 1, 1)]:,.0f}", dx=5, dy=-6, ha="left")
    for k in [dt.date(2009, 3, 1), dt.date(2022, 10, 1), dt.date(2026, 6, 1)]:
        peak_note(ax, k, d[k], f"{d[k]:,.0f}")
    label_end(ax, xs[-1], ys[-1], f"{ys[-1]:,.0f}")
    date_axis(ax, 4)
    ax.set_xlim(dt.date(1997, 1, 1), dt.date(2027, 12, 1))
    unit(ax, "(원, 1달러당 월평균)")
    save(fig, "ch04-krw-usd", FRED + ", EXKOUS")


# 2. 달러 가치 장기 흐름(1973~)
def dollar_long():
    xs, ys = load("fred_TWEXMMTH.csv")
    bx, by = monthly(*load("fred_DTWEXAFEGS.csv"))
    # 2006년 1월 값을 맞춰 이어 붙인다(눈금 맞춤만 하고 모양은 그대로)
    base_old = dict(zip(xs, ys))[dt.date(2006, 1, 1)]
    base_new = by[0]
    by2 = [v * base_old / base_new for v in by]
    fig, ax = new(3.0)
    ax.plot(xs, ys, **STYLES[0])
    ax.plot(bx, by2, **STYLES[1])
    d = dict(zip(xs, ys))
    peak_note(ax, dt.date(1985, 3, 1), d[dt.date(1985, 3, 1)], "1985년 3월 143.9")
    ax.axvline(dt.date(1985, 9, 1), color=K40, lw=0.8, ls=(0, (2, 2)))
    ax.text(dt.date(1986, 2, 1), 128, "플라자 합의\n(1985년 9월)", fontsize=7, color=K70, va="top")
    peak_note(ax, dt.date(2002, 2, 1), d[dt.date(2002, 2, 1)], "2002년 2월 112.2")
    ax.annotate("2011년 8월 69.1", (dt.date(2011, 8, 1), d[dt.date(2011, 8, 1)]), xytext=(0, -12),
                textcoords="offset points", ha="center", va="top", fontsize=7)
    ax.text(dt.date(1974, 1, 1), 84, "주요 통화 대비(1973~2019)", fontsize=7.5, color=K100)
    label_end(ax, bx[-1], by2[-1], "선진국 통화 대비\n(2006~, 이어 붙임)", dx=-62, dy=22, color=K70)
    ax.set_ylim(55, 155)
    date_axis(ax, 5)
    ax.set_xlim(dt.date(1972, 1, 1), dt.date(2027, 12, 1))
    unit(ax, "(지수, 1973년 3월 = 100)")
    save(fig, "ch04-dollar-long", FED_BOARD + ", TWEXMMTH, DTWEXAFEGS")


# 3. 연준 기준금리와 달러 인덱스
def fed_dxy():
    fx, fy = load("fred_FEDFUNDS.csv", start="2006-01-01")
    bx, by = monthly(*load("fred_DTWEXBGS.csv"))
    fig, (a1, a2) = new(3.9, nrows=2, sharex=True)
    for a, b in [("2008-09-01", "2009-03-01"), ("2020-03-01", "2020-05-01"), ("2022-03-01", "2022-10-01")]:
        for ax in (a1, a2):
            shade(ax, a, b)
    a1.plot(fx, fy, **STYLES[0])
    label_end(a1, fx[-1], fy[-1], f"{fy[-1]:.2f}")
    unit(a1, "(%, 미국 실효 연방기금금리 월평균)")
    a1.set_ylim(0, 6)
    a2.plot(bx, by, **STYLES[0])
    label_end(a2, bx[-1], by[-1], f"{by[-1]:.1f}")
    d = dict(zip(bx, by))
    for k in [dt.date(2022, 10, 1), dt.date(2025, 1, 1)]:
        peak_note(a2, k, d[k], f"{d[k]:.1f}", dy=4)
    unit(a2, "(달러 인덱스, 2006년 1월 = 100, 월평균)")
    a2.set_ylim(80, 140)
    date_axis(a2, 2)
    a2.set_xlim(dt.date(2006, 1, 1), dt.date(2027, 6, 1))
    save(fig, "ch04-fed-dxy", FED_BOARD + ", FEDFUNDS, DTWEXBGS")


# 4. 한미 기준금리
def rate_gap():
    ox, oy = load("fred_DFEDTAR.csv", start="1999-01-01")
    nx, ny = load("fred_DFEDTARU.csv")
    ux, uy = monthly(ox + nx, oy + ny, how="last")
    kx, ky = load("ecos_722Y001_0101000_M.csv")
    fig, ax = new(3.0)
    # 미국이 더 높은 구간 음영
    kd = dict(zip(kx, ky))
    run = None
    for x, y in zip(ux, uy):
        if x in kd and y > kd[x]:
            run = run or x
        elif run:
            ax.axvspan(run, x, color=K15, lw=0, zorder=0)
            run = None
    if run:
        ax.axvspan(run, ux[-1] + dt.timedelta(days=31), color=K15, lw=0, zorder=0)
    ax.step(ux, uy, where="post", **STYLES[1])
    ax.step(kx, ky, where="post", **STYLES[0])
    label_end(ax, ux[-1], uy[-1], f"미국 {uy[-1]:.2f}", dy=5, color=K70)
    label_end(ax, kx[-1], ky[-1], f"한국 {ky[-1]:.2f}", dy=-5)
    ax.text(dt.date(2023, 11, 1), 5.95, "미국이 더 높은 기간", fontsize=7, color=K70, ha="center")
    ax.set_ylim(0, 7)
    date_axis(ax, 3)
    ax.set_xlim(dt.date(1999, 5, 1), dt.date(2028, 1, 1))
    unit(ax, "(%, 월말 기준. 미국은 연방기금금리 목표 범위 위쪽 끝)")
    save(fig, "ch04-rate-gap", "한국은행 ECOS(기준금리), " + FED_BOARD + "(DFEDTAR, DFEDTARU)")


# 5. 세계에 풀린 돈: 연준 총자산과 미국 M2
def liquidity():
    wx, wy = load("fred_WALCL.csv", scale=1 / 1e6)  # 백만 달러 -> 조 달러
    mx, my = load("fred_M2SL.csv", start="2004-01-01")
    gx, gy = yoy(mx, my)
    fig, (a1, a2) = new(3.9, nrows=2, sharex=True)
    for a, b in [("2008-09-01", "2009-03-01"), ("2020-03-01", "2020-05-01")]:
        for ax in (a1, a2):
            shade(ax, a, b)
    a1.plot(wx, wy, **STYLES[0])
    d = dict(zip(wx, wy))
    pk = max(wx, key=lambda k: d[k])
    peak_note(a1, pk, d[pk], f"{d[pk]:.2f}조 달러({pk.year}년 {pk.month}월)", dy=3)
    label_end(a1, wx[-1], wy[-1], f"{wy[-1]:.2f}")
    a1.set_ylim(0, 10.5)
    unit(a1, "(조 달러, 연준 총자산, 주별)")
    a2.plot(gx, gy, **STYLES[0])
    a2.axhline(0, color=K70, lw=0.6)
    gd = dict(zip(gx, gy))
    gp = max(gx, key=lambda k: gd[k])
    peak_note(a2, gp, gd[gp], f"{gd[gp]:.1f}%", dy=2)
    gm = min(gx, key=lambda k: gd[k])
    a2.annotate(f"{gd[gm]:.1f}%", (gm, gd[gm]), xytext=(0, -10), textcoords="offset points", ha="center",
                va="top", fontsize=7)
    label_end(a2, gx[-1], gy[-1], f"{gy[-1]:.1f}")
    a2.set_ylim(-10, 32)
    unit(a2, "(%, 미국 M2 통화량의 전년 같은 달 대비 증가율)")
    date_axis(a2, 2)
    a2.set_xlim(dt.date(2004, 1, 1), dt.date(2027, 6, 1))
    save(fig, "ch04-liquidity", FED_BOARD + ", WALCL, M2SL")


# 6. 2022년 각국 통화의 달러 대비 가치 변화
def em_2022():
    series = [("원", "DEXKOUS", False), ("엔", "DEXJPUS", False), ("유로", "DEXUSEU", True),
              ("파운드", "DEXUSUK", True), ("위안", "DEXCHUS", False), ("인도 루피", "DEXINUS", False),
              ("멕시코 페소", "DEXMXUS", False), ("브라질 헤알", "DEXBZUS", False)]
    rows = []
    for name, sid, usd_per in series:
        xs, ys = load(f"fred_{sid}.csv", start="2021-12-01", end="2022-10-31")
        a = [y for x, y in zip(xs, ys) if x <= dt.date(2021, 12, 31)][-1]
        b = ys[-1]
        # 그 나라 돈 1단위의 달러 값 변화(%)
        chg = (b / a - 1) * 100 if usd_per else (a / b - 1) * 100
        rows.append((name, chg))
    rows.sort(key=lambda r: r[1])
    fig, ax = new(3.0)
    names = [r[0] for r in rows]
    vals = [r[1] for r in rows]
    colors = [K100 if n == "원" else (K40 if v > 0 else K70) for n, v in rows]
    ax.barh(names, vals, color=colors, height=0.6)
    for i, v in enumerate(vals):
        ax.text(v + (0.6 if v >= 0 else -0.6), i, f"{v:+.1f}", va="center", ha="left" if v >= 0 else "right",
                fontsize=7)
    ax.axvline(0, color=K100, lw=0.8)
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True, color=K15, lw=0.5)
    ax.set_xlim(-28, 12)
    ax.invert_yaxis()
    unit(ax, "(%, 2021년 말 대비 2022년 10월 말, 각 통화 1단위의 달러 값 변화)")
    save(fig, "ch04-em-2022", FED_BOARD + "(각국 통화 환율, FRED)")


# 7. 1997년: 원/달러 환율과 외환보유액
def crisis_1997():
    kx, ky = load("fred_DEXKOUS.csv", start="1997-01-01", end="1998-12-31")
    rx, ry = load("fred_TRESEGKRM052N.csv", start="1997-01-01", end="1998-12-31", scale=1 / 100)  # 백만 -> 억 달러
    fig, (a1, a2) = new(3.9, nrows=2, sharex=True)
    for ax in (a1, a2):
        shade(ax, "1997-11-21", "1997-12-31")
    a1.plot(kx, ky, color=K100, lw=1.0)
    d = dict(zip(kx, ky))
    pk = max(kx, key=lambda k: d[k])
    peak_note(a1, pk, d[pk], f"{d[pk]:,.0f}원({pk.month}월 {pk.day}일)", dx=6, dy=-2, ha="left")
    peak_note(a1, kx[0], ky[0], f"{ky[0]:,.0f}", dy=4)
    a1.set_ylim(700, 2100)
    a1.text(dt.date(1997, 11, 14), 1700, "구제금융 신청\n(11월 21일)", fontsize=7, color=K70, ha="right", va="top")
    unit(a1, "(원, 1달러당, 일별)")
    a2.plot(rx, ry, color=K100, lw=1.4, marker="o", ms=2.5)
    rd = dict(zip(rx, ry))
    rm = min(rx, key=lambda k: rd[k])
    a2.annotate(f"{rd[rm]:.0f}억 달러({rm.year}년 {rm.month}월)", (rm, rd[rm]), xytext=(6, -4),
                textcoords="offset points", ha="left", va="top", fontsize=7)
    peak_note(a2, rx[0], ry[0], f"{ry[0]:.0f}", dy=3)
    label_end(a2, rx[-1], ry[-1], f"{ry[-1]:.0f}")
    a2.set_ylim(0, 600)
    unit(a2, "(억 달러, 외환보유액(금 제외), 월말)")
    import matplotlib.dates as mdates
    a2.xaxis.set_major_locator(mdates.MonthLocator(bymonth=[1, 4, 7, 10]))
    a2.xaxis.set_major_formatter(mdates.DateFormatter("%Y.%m"))
    a2.set_xlim(dt.date(1997, 1, 1), dt.date(1999, 1, 31))
    save(fig, "ch04-crisis-1997", FRED + ", DEXKOUS(뉴욕 정오 기준), TRESEGKRM052N(국제통화기금 자료)")


# 8. 2020년 봄: 위기 때 달러로 몰린 돈(달러 스마일의 왼쪽 끝)
def smile_2020():
    bx, by = load("fred_DTWEXBGS.csv", start="2020-01-01", end="2020-06-30")
    kx, ky = load("fred_DEXKOUS.csv", start="2020-01-01", end="2020-06-30")
    fig, (a1, a2) = new(3.7, nrows=2, sharex=True)
    for ax in (a1, a2):
        ax.axvline(dt.date(2020, 3, 19), color=K70, lw=0.8, ls=(0, (2, 2)))
    a1.plot(bx, by, color=K100, lw=1.2)
    d = dict(zip(bx, by))
    pk = max(bx, key=lambda k: d[k])
    peak_note(a1, pk, d[pk], f"{d[pk]:.1f}({pk.month}월 {pk.day}일)", dx=4, dy=0, ha="left")
    peak_note(a1, bx[0], by[0], f"{by[0]:.1f}", dy=3)
    a1.text(dt.date(2020, 3, 17), 127.5, "한미 통화스와프 발표(3월 19일)", fontsize=7, color=K70, ha="right", va="top")
    a1.set_ylim(112, 129)
    unit(a1, "(달러 인덱스, 2006년 1월 = 100, 일별)")
    a2.plot(kx, ky, color=K100, lw=1.2)
    kd = dict(zip(kx, ky))
    kp = max(kx, key=lambda k: kd[k])
    peak_note(a2, kp, kd[kp], f"{kd[kp]:,.0f}원({kp.month}월 {kp.day}일)", dx=4, dy=0, ha="left")
    peak_note(a2, kx[0], ky[0], f"{ky[0]:,.0f}", dy=10)
    a2.set_ylim(1120, 1300)
    unit(a2, "(원, 1달러당, 일별)")
    import matplotlib.dates as mdates
    a2.xaxis.set_major_locator(mdates.MonthLocator())
    a2.xaxis.set_major_formatter(mdates.DateFormatter("%m월"))
    a2.set_xlim(dt.date(2020, 1, 1), dt.date(2020, 6, 30))
    save(fig, "ch04-smile-2020", FED_BOARD + ", DTWEXBGS, DEXKOUS")


# 9. 수입물가: 원화 기준과 계약통화 기준
def import_price():
    wx, wy = load("ecos_401Y015_AA_W_M.csv")
    cx, cy = load("ecos_401Y015_AA_C_M.csv")
    wx, wy = yoy(wx, wy)
    cx, cy = yoy(cx, cy)
    s = dt.date(2015, 1, 1)
    wx, wy = zip(*[(x, y) for x, y in zip(wx, wy) if x >= s])
    cx, cy = zip(*[(x, y) for x, y in zip(cx, cy) if x >= s])
    fig, ax = new(3.0)
    shade(ax, "2022-01-01", "2022-12-01")
    ax.plot(wx, wy, **STYLES[0])
    ax.plot(cx, cy, **STYLES[1])
    ax.axhline(0, color=K70, lw=0.6)
    wd, cd = dict(zip(wx, wy)), dict(zip(cx, cy))
    k = dt.date(2022, 5, 1)
    peak_note(ax, k, wd[k], f"{wd[k]:.1f}", dy=3)
    ax.annotate(f"{cd[k]:.1f}", (k, cd[k]), xytext=(8, -2), textcoords="offset points", ha="left",
                va="top", fontsize=7, color=K70)
    label_end(ax, wx[-1], wy[-1], f"원화 기준 {wy[-1]:.1f}", dy=-6)
    label_end(ax, cx[-1], cy[-1], f"계약통화 기준 {cy[-1]:.1f}", dy=6, color=K70)
    ax.set_ylim(-30, 45)
    date_axis(ax, 2)
    ax.set_xlim(dt.date(2015, 1, 1), dt.date(2028, 9, 1))
    unit(ax, "(%, 수입물가지수 총지수의 전년 같은 달 대비)")
    save(fig, "ch04-import-price", "한국은행 ECOS, 수입물가지수(기본분류)")


# 10. 두바이유: 달러 값과 원화 값
def oil_won():
    ox, oy = load("fred_POILDUBUSDM.csv", start="2019-01-01")
    kx, ky = load("fred_EXKOUS.csv", start="2019-01-01")
    kd = dict(zip(kx, ky))
    pairs = [(x, y, y * kd[x]) for x, y in zip(ox, oy) if x in kd]
    xs = [p[0] for p in pairs]
    b0 = [p for p in pairs if p[0] == dt.date(2021, 1, 1)][0]
    usd = [p[1] / b0[1] * 100 for p in pairs]
    krw = [p[2] / b0[2] * 100 for p in pairs]
    fig, ax = new(3.0)
    ax.axhline(100, color=K40, lw=0.6)
    ax.plot(xs, krw, **STYLES[0])
    ax.plot(xs, usd, **STYLES[1])
    d1, d2 = dict(zip(xs, krw)), dict(zip(xs, usd))
    k = dt.date(2022, 6, 1)
    peak_note(ax, k, d1[k], f"{d1[k]:.0f}", dy=3)
    ax.annotate(f"{d2[k]:.0f}", (k, d2[k]), xytext=(0, -10), textcoords="offset points", ha="center",
                va="top", fontsize=7, color=K70)
    label_end(ax, xs[-1], krw[-1], f"원화로 낸 값 {krw[-1]:.0f}", dy=6)
    label_end(ax, xs[-1], usd[-1], f"달러 값 {usd[-1]:.0f}", dy=-6, color=K70)
    ax.set_ylim(0, 320)
    date_axis(ax, 1)
    ax.set_xlim(dt.date(2019, 1, 1), dt.date(2028, 1, 1))
    unit(ax, "(지수, 2021년 1월 = 100, 두바이유 1배럴 월평균)")
    save(fig, "ch04-oil-won", "FRED(국제통화기금 POILDUBUSDM, EXKOUS)로 계산")


def main():
    krw_usd()
    dollar_long()
    fed_dxy()
    rate_gap()
    liquidity()
    em_2022()
    crisis_1997()
    smile_2020()
    import_price()
    oil_won()


if __name__ == "__main__":
    main()
