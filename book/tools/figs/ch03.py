"""3장 물가: 통계 그래프. 실행: python3 book/tools/make_charts.py 03

자료(book/data/):
  한국은행 ECOS 901Y009 소비자물가지수(총지수 0, 12개 지출목적 A~L, 휘발유 G02101)
  한국은행 ECOS 901Y010 소비자물가지수 특수분류(근원 QB, DB, 생활물가 110, 신선식품 10, 외식 2231,
      집세 221, 석유류 2125, 가공식품 2121, 상품 21, 서비스 22)
  한국은행 ECOS 901Y102 시간당 명목임금지수(비농전산업)
  FRED: POILDUBUSDM(두바이유), EXKOUS(원/달러), PFOODINDEXM(IMF 세계 식료품 가격지수),
      CPIAUCSL(미국 CPI), FEDFUNDS(미국 연방기금금리), UNRATE(미국 실업률),
      FPCPITOTLZGJPN, FPCPITOTLZGKOR(세계은행 연간 물가상승률)

주의: 미국 CPI는 2025년 10월 값이 없습니다(발표되지 않음). 그래서 전년 동월 대비는 charts.yoy(자리 차이)가 아니라
날짜를 맞춰 계산하는 yoy_by_date()로 구합니다.
"""
import datetime as dt

from charts import *  # noqa: F401,F403
from charts import K100, K70, K40, K15, WHITE, load, new, date_axis, shade, label_end, unit, save, STYLES
import matplotlib.ticker as mticker

SRC_CPI = "국가데이터처 소비자물가조사(한국은행 ECOS에서 받음)"
SRC_SPECIAL = "국가데이터처 소비자물가조사 특수분류(한국은행 ECOS에서 받음)"


def yoy_by_date(xs, ys):
    """같은 달 1년 전 값이 있을 때만 전년 동월 대비 변화율(%)을 냅니다."""
    m = dict(zip(xs, ys))
    ox, oy = [], []
    for x, y in zip(xs, ys):
        p = x.replace(year=x.year - 1)
        if p in m:
            ox.append(x)
            oy.append((y / m[p] - 1) * 100)
    return ox, oy


def cut(xs, ys, start):
    s = dt.date.fromisoformat(start)
    pairs = [(x, y) for x, y in zip(xs, ys) if x >= s]
    return [p[0] for p in pairs], [p[1] for p in pairs]


def zero_line(ax):
    ax.axhline(0, color=K70, lw=0.6, zorder=1)


# 1. 10년 단위 평균 물가상승률(연평균, 복리)
def cpi_decades():
    xs, ys = load("ecos_901Y009_0_A.csv")
    c = {x.year: y for x, y in zip(xs, ys)}
    spans = [(1966, 1969, "1966~69"), (1970, 1979, "1970년대"), (1980, 1989, "1980년대"), (1990, 1999, "1990년대"),
             (2000, 2009, "2000년대"), (2010, 2019, "2010년대"), (2020, 2025, "2020~25")]
    vals = [((c[b] / c[a - 1]) ** (1 / (b - a + 1)) - 1) * 100 for a, b, _ in spans]
    fig, ax = new(2.8)
    ax.bar(range(len(spans)), vals, color=[K100 if i == len(spans) - 1 else K40 for i in range(len(spans))],
           width=0.62)
    for i, v in enumerate(vals):
        ax.text(i, v + 0.3, f"{v:.1f}", ha="center", fontsize=7.5, color=K100)
    ax.set_xticks(range(len(spans)))
    ax.set_xticklabels([t for _, _, t in spans])
    ax.grid(axis="x", visible=False)
    ax.set_ylim(0, 17)
    unit(ax, "(연평균 상승률, %)")
    save(fig, "ch03-cpi-decades", SRC_CPI + ", 연간 지수로 계산")


# 2. 12개 지출목적별 2020년 평균 대비 오름폭(2026년 11월)
CATS = [("A", "식료품, 비주류음료"), ("B", "주류, 담배"), ("C", "의류, 신발"), ("D", "주택, 수도, 전기, 연료"),
        ("E", "가정용품, 가사 서비스"), ("F", "보건"), ("G", "교통"), ("H", "통신"), ("I", "오락, 문화"),
        ("J", "교육"), ("K", "음식, 숙박"), ("L", "기타 상품, 서비스")]


def cpi_categories():
    rows = []
    for code, name in CATS:
        xs, ys = load(f"ecos_901Y009_{code}_M.csv")
        rows.append((ys[-1] - 100, name))
    xs, ys = load("ecos_901Y009_0_M.csv")
    rows.append((ys[-1] - 100, "총지수"))
    rows.sort()
    fig, ax = new(3.6)
    names = [r[1] for r in rows]
    vals = [r[0] for r in rows]
    colors = [K100 if n == "총지수" else K40 for n in names]
    ax.barh(range(len(rows)), vals, color=colors, height=0.62)
    for i, v in enumerate(vals):
        ax.text(v + 0.4, i, f"{v:.1f}", va="center", fontsize=7.2, color=K100)
    ax.set_yticks(range(len(rows)))
    ax.set_yticklabels(names)
    for lab in ax.get_yticklabels():
        if lab.get_text() == "총지수":
            lab.set_fontweight("bold")
    ax.grid(axis="y", visible=False)
    ax.grid(axis="x", visible=True, color=K15, lw=0.5)
    ax.set_xlim(0, 35)
    unit(ax, "(2020년 평균 대비 오른 정도, %, 2026년 11월)")
    save(fig, "ch03-cpi-categories", "국가데이터처 소비자물가조사 지출목적별(한국은행 ECOS에서 받음)")


# 3. 헤드라인과 근원물가(전년 동월 대비)
def core_headline():
    fig, ax = new()
    series = [("ecos_901Y009_0_M.csv", "소비자물가", STYLES[0], 0),
              ("ecos_901Y010_QB_M.csv", "농산물, 석유류 제외", STYLES[1], 0),
              ("ecos_901Y010_DB_M.csv", "식료품, 에너지 제외", STYLES[2], 0)]
    for fname, name, st, _ in series:
        xs, ys = yoy_by_date(*load(fname))
        xs, ys = cut(xs, ys, "2005-01-01")
        ax.plot(xs, ys, **st)
        series_end = (xs[-1], ys[-1])
    zero_line(ax)
    date_axis(ax, 3)
    # 선 끝 이름(겹치지 않게 위치를 손으로 조정)
    ax.annotate("소비자물가", (dt.date(2022, 7, 1), 6.3), xytext=(6, 2), textcoords="offset points",
                fontsize=7.5, color=K100)
    ax.annotate("농산물, 석유류 제외", (dt.date(2008, 12, 1), 5.6), xytext=(6, 4), textcoords="offset points",
                fontsize=7.5, color=K70)
    ax.annotate("식료품, 에너지 제외", (dt.date(2010, 6, 1), 1.7), xytext=(dt.date(2009, 1, 1), 0.3),
                fontsize=7.5, color=K70, arrowprops=dict(arrowstyle="-", color=K70, lw=0.6))
    unit(ax, "(전년 동월 대비, %)")
    save(fig, "ch03-core-headline", SRC_SPECIAL)


# 4. 생활물가와 소비자물가(전년 동월 대비)
def living_headline():
    fig, ax = new()
    xs, ys = cut(*yoy_by_date(*load("ecos_901Y009_0_M.csv")), "2005-01-01")
    ax.plot(xs, ys, **STYLES[0])
    label_end(ax, xs[-1], ys[-1] + 0.5, "소비자물가")
    xl, yl = cut(*yoy_by_date(*load("ecos_901Y010_110_M.csv")), "2005-01-01")
    ax.plot(xl, yl, **STYLES[1])
    label_end(ax, xl[-1], yl[-1] - 0.6, "생활물가", color=K70)
    zero_line(ax)
    date_axis(ax, 3)
    ax.set_xlim(xs[0], xs[-1] + dt.timedelta(days=640))
    unit(ax, "(전년 동월 대비, %)")
    save(fig, "ch03-living-headline", SRC_SPECIAL)


# 5. 품목 묶음마다 다른 오름세(2019~2026, 2020=100)
def special_items():
    fig, ax = new(3.2)
    items = [("ecos_901Y010_2125_M.csv", "석유류", dict(color=K100, lw=1.0, ls="-")),
             ("ecos_901Y010_2231_M.csv", "외식", dict(color=K100, lw=1.8, ls="-")),
             ("ecos_901Y010_10_M.csv", "신선식품", dict(color=K40, lw=1.3, ls="-")),
             ("ecos_901Y010_221_M.csv", "집세", dict(color=K70, lw=1.3, ls=(0, (4, 2))))]
    for fname, name, st in items:
        xs, ys = load(fname, start="2019-01-01")
        ax.plot(xs, ys, **st)
        dy = {"석유류": 4, "외식": 2, "신선식품": -6, "집세": 0}[name]
        label_end(ax, xs[-1], ys[-1], f"{name} {ys[-1]:.1f}", dy=dy, color=K70 if st["color"] == K40 else st["color"])
    ax.axhline(100, color=K40, lw=0.6)
    date_axis(ax, 1)
    ax.set_xlim(dt.date(2019, 1, 1), dt.date(2027, 10, 1))
    unit(ax, "(2020=100)")
    save(fig, "ch03-special-items", SRC_SPECIAL)


# 6. 임금 상승률과 물가상승률(연간)
def wage_cpi():
    wx, wy = load("ecos_901Y102_A10001_A.csv")
    cx, cy = load("ecos_901Y009_0_A.csv")
    w = {x.year: y for x, y in zip(wx, wy)}
    c = {x.year: y for x, y in zip(cx, cy)}
    years = [y for y in range(2012, 2026)]
    gw = [(w[y] / w[y - 1] - 1) * 100 for y in years]
    gc = [(c[y] / c[y - 1] - 1) * 100 for y in years]
    fig, ax = new()
    ax.bar([y - 0.2 for y in years], gw, width=0.4, color=K40, label="임금")
    ax.bar([y + 0.2 for y in years], gc, width=0.4, color=K100, label="물가")
    for y, a, b in zip(years, gw, gc):
        if y in (2018, 2022, 2025):
            ax.text(y - 0.2, a + 0.15, f"{a:.1f}", ha="center", fontsize=6.8, color=K70)
            ax.text(y + 0.2, b + 0.15, f"{b:.1f}", ha="center", fontsize=6.8, color=K100)
    ax.set_xticks(years)
    ax.set_xticklabels([f"{y % 100:02d}" if y not in (2012, 2025) else str(y) for y in years])
    ax.set_xlim(2011.3, 2025.7)
    ax.set_ylim(0, 8)
    # 범례 대신 그림 안 작은 이름표
    ax.add_patch(matplotlib_rect(2011.6, 7.2, K40))
    ax.text(2012.05, 7.35, "시간당 명목임금", fontsize=7.2, va="center", color=K100)
    ax.add_patch(matplotlib_rect(2014.6, 7.2, K100))
    ax.text(2015.05, 7.35, "소비자물가", fontsize=7.2, va="center", color=K100)
    ax.grid(axis="x", visible=False)
    unit(ax, "(전년 대비, %)")
    save(fig, "ch03-wage-cpi", "한국은행 ECOS(시간당 명목임금지수 비농전산업), 국가데이터처 소비자물가조사, 연간")


def matplotlib_rect(x, y, color):
    from matplotlib.patches import Rectangle
    return Rectangle((x, y), 0.35, 0.3, color=color, lw=0)


# 7. 국제유가(원화)와 휘발유 물가
def oil_gasoline():
    ox, oy = load("fred_POILDUBUSDM.csv", start="2019-01-01")
    fx, fy = load("fred_EXKOUS.csv", start="2019-01-01")
    fxm = dict(zip(fx, fy))
    won = [(x, y * fxm[x]) for x, y in zip(ox, oy) if x in fxm]
    base = [v for x, v in won if x.year == 2020]
    b = sum(base) / len(base)
    wx = [x for x, _ in won]
    wy = [v / b * 100 for _, v in won]
    gx, gy = load("ecos_901Y009_G02101_M.csv", start="2019-01-01")
    fig, ax = new(3.1)
    ax.plot(wx, wy, **STYLES[1])
    ax.plot(gx, gy, **STYLES[0])
    label_end(ax, wx[-1], wy[-1] + 8, "두바이유(원화)", color=K70)
    label_end(ax, gx[-1], gy[-1] - 10, "휘발유 물가")
    ax.axhline(100, color=K40, lw=0.6)
    date_axis(ax, 1)
    ax.set_xlim(dt.date(2019, 1, 1), dt.date(2027, 12, 1))
    unit(ax, "(2020년 평균=100)")
    save(fig, "ch03-oil-gasoline", "FRED(두바이유 POILDUBUSDM, 원/달러 환율 EXKOUS), 국가데이터처 소비자물가조사(휘발유)")


# 8. 세계 식료품 가격과 국내 가공식품 물가(전년 동월 대비)
def food_global():
    fx, fy = cut(*yoy_by_date(*load("fred_PFOODINDEXM.csv")), "2006-01-01")
    px, py = cut(*yoy_by_date(*load("ecos_901Y010_2121_M.csv")), "2006-01-01")
    fig, ax = new()
    ax.plot(fx, fy, **STYLES[1])
    ax.plot(px, py, **STYLES[0])
    zero_line(ax)
    date_axis(ax, 2)
    ax.annotate("세계 식료품 가격(달러)", (dt.date(2021, 5, 1), 41.2), xytext=(8, -2), textcoords="offset points",
                fontsize=7.5, color=K70)
    ax.annotate("국내 가공식품 물가", (dt.date(2018, 6, 1), 2.0), xytext=(dt.date(2016, 9, 1), -17),
                fontsize=7.5, color=K100, arrowprops=dict(arrowstyle="-", color=K100, lw=0.6))
    unit(ax, "(전년 동월 대비, %)")
    save(fig, "ch03-food-global", "FRED(IMF 세계 식료품 가격지수 PFOODINDEXM), 국가데이터처 소비자물가조사(가공식품)")


# 9. 상품 물가와 서비스 물가(전년 동월 대비)
def goods_services():
    gx, gy = cut(*yoy_by_date(*load("ecos_901Y010_21_M.csv")), "2010-01-01")
    sx, sy = cut(*yoy_by_date(*load("ecos_901Y010_22_M.csv")), "2010-01-01")
    fig, ax = new()
    ax.plot(gx, gy, **STYLES[1])
    ax.plot(sx, sy, **STYLES[0])
    zero_line(ax)
    ax.annotate("상품", (dt.date(2022, 7, 1), 8.9), xytext=(8, -2), textcoords="offset points",
                fontsize=7.5, color=K70)
    ax.annotate("서비스", (dt.date(2017, 1, 1), 2.4), xytext=(dt.date(2016, 6, 1), 3.6),
                fontsize=7.5, color=K100, arrowprops=dict(arrowstyle="-", color=K100, lw=0.6))
    date_axis(ax, 2)
    unit(ax, "(전년 동월 대비, %)")
    save(fig, "ch03-goods-services", SRC_SPECIAL)


# 10. 미국 1970년대와 2020년대: 물가상승률과 연방기금금리
def us_two_eras():
    cx, cy = yoy_by_date(*load("fred_CPIAUCSL.csv"))
    fx, fy = load("fred_FEDFUNDS.csv")
    fig, axes = new(3.0, ncols=2, sharey=True, gridspec_kw={"width_ratios": [21, 12]})
    for ax, (a, b) in zip(axes, (("1965-01-01", "1985-12-01"), ("2015-01-01", "2026-12-01"))):
        A, B = dt.date.fromisoformat(a), dt.date.fromisoformat(b)
        px = [(x, y) for x, y in zip(cx, cy) if A <= x <= B]
        pf = [(x, y) for x, y in zip(fx, fy) if A <= x <= B]
        ax.plot([p[0] for p in px], [p[1] for p in px], **STYLES[1])
        ax.plot([p[0] for p in pf], [p[1] for p in pf], **STYLES[0])
        zero_line(ax)
        ax.set_xlim(A, B)
    date_axis(axes[0], 5)
    date_axis(axes[1], 3)
    axes[0].set_title("1965~1985년 (%)", fontsize=8, loc="left", color=K100, pad=8)
    axes[1].set_title("2015~2026년", fontsize=8, loc="left", color=K100, pad=8)
    axes[0].set_yticks([0, 5, 10, 15, 20])
    axes[0].annotate("물가상승률", (dt.date(1974, 11, 1), 12.2), xytext=(-60, 6), textcoords="offset points",
                     fontsize=7.5, color=K70)
    axes[0].annotate("연방기금금리", (dt.date(1981, 6, 1), 19.1), xytext=(-62, 0), textcoords="offset points",
                     fontsize=7.5, color=K100)
    axes[1].annotate("물가상승률", (dt.date(2022, 6, 1), 9.0), xytext=(-52, 2), textcoords="offset points",
                     fontsize=7.5, color=K70)
    axes[1].annotate("연방기금금리", (dt.date(2023, 12, 1), 5.33), xytext=(-4, 12), textcoords="offset points",
                     fontsize=7.5, color=K100)
    axes[1].tick_params(axis="y", left=False)
    save(fig, "ch03-us-two-eras", "FRED(미국 소비자물가지수 CPIAUCSL 전년 동월 대비, 연방기금금리 FEDFUNDS)")


# 11. 일본과 한국의 연간 물가상승률(디플레이션)
def japan_korea():
    jx, jy = load("fred_FPCPITOTLZGJPN.csv", start="1985-01-01")
    kx, ky = load("fred_FPCPITOTLZGKOR.csv", start="1985-01-01")
    fig, ax = new()
    ax.axhspan(-2, 0, color=K15, lw=0, zorder=0)
    ax.plot(kx, ky, **STYLES[2])
    ax.plot(jx, jy, **STYLES[0])
    zero_line(ax)
    label_end(ax, kx[-1], ky[-1] - 0.6, "한국", color=K70)
    label_end(ax, jx[-1], jy[-1] + 0.6, "일본")
    ax.text(dt.date(1986, 1, 1), -1.7, "0 아래: 물가가 내린 해", fontsize=7, color=K70)
    ax.set_ylim(-2, 10)
    date_axis(ax, 5)
    ax.set_xlim(dt.date(1985, 1, 1), dt.date(2028, 1, 1))
    unit(ax, "(전년 대비, %)")
    save(fig, "ch03-japan-korea", "FRED(세계은행 소비자물가 상승률, 연간)")


def main():
    cpi_decades()
    cpi_categories()
    core_headline()
    living_headline()
    special_items()
    wage_cpi()
    oil_gasoline()
    food_global()
    goods_services()
    us_two_eras()
    japan_korea()


if __name__ == "__main__":
    import sys, os
    sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
    main()
