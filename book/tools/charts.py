#!/usr/bin/env python3
"""통계 그래프(SVG)를 책 양식으로 그리는 공통 도구. 장마다 book/tools/figs/chNN.py 가 이 파일을 불러 쓴다.

실행(저장소 맨 위 폴더에서):
    python3 book/tools/make_charts.py          # 모든 장의 통계 그래프를 다시 그린다
    python3 book/tools/make_charts.py 02       # 2장만

규칙(WRITING_GUIDE.md "책 디자인", "그림 캡션"):
  - 흑백 4단계만 쓴다: K100 #000000, K70 #4d4d4d, K40 #999999, K15 #d9d9d9. 색 이름을 쓰지 않는다.
  - 여러 선은 굵기, 실선/점선, 명암으로 구분한다. 범례 대신 선 끝에 이름을 직접 적는 것(label_end)을 권한다.
  - 그림 안 글자는 한글로 쓴다. 글꼴은 IBM Plex Sans KR(책 글꼴)이고 SVG 안에 글자로 남는다.
  - 그림 맨 아래 왼쪽에 "자료: …" 한 줄을 넣는다(source=...). 캡션에는 짧은 이름만 쓴다.
  - 크기: B5 본문 폭 118mm(4.65인치, 칼로스 총서 판면). 기본 높이 2.9인치. 글자 크기 7.5pt 이상.
  - 원고에 넣기: ![캡션](../figures/ch02-policy-rate.svg){#fig-policy-rate fig-alt="…" width=100%}

렌더할 때는 이 도구를 실행하지 않는다. 받아 둔 CSV(book/data/)로 그린 SVG(book/figures/)만 책에 들어간다.
"""
import csv
import datetime as dt
import os

import matplotlib

matplotlib.use("Agg")
import matplotlib.dates as mdates  # noqa: E402
import matplotlib.pyplot as plt  # noqa: E402
from matplotlib import font_manager  # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
BOOK = os.path.join(HERE, "..")
DATA = os.path.join(BOOK, "data")
OUT = os.path.join(BOOK, "figures")

K100, K70, K40, K15, K5, WHITE = "#000000", "#4d4d4d", "#999999", "#d9d9d9", "#f2f2f2", "#ffffff"
WIDTH = 4.65
HEIGHT = 2.9

for f in ("IBMPlexSansKR-Regular.ttf", "IBMPlexSansKR-Bold.ttf"):
    font_manager.fontManager.addfont(os.path.join(BOOK, "fonts", f))

plt.rcParams.update({
    "font.family": "IBM Plex Sans KR",
    "font.size": 8,
    "axes.titlesize": 8.5,
    "axes.labelsize": 8,
    "xtick.labelsize": 7.5,
    "ytick.labelsize": 7.5,
    "axes.edgecolor": K70,
    "axes.linewidth": 0.6,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.grid": True,
    "axes.grid.axis": "y",
    "grid.color": K15,
    "grid.linewidth": 0.5,
    "xtick.color": K70,
    "ytick.color": K70,
    "xtick.major.width": 0.6,
    "ytick.major.width": 0.6,
    "axes.unicode_minus": False,
    "svg.fonttype": "none",       # 글자를 글자로 남긴다(PDF에서 책 글꼴로 찍힘)
    "svg.hashsalt": "book",       # 다시 그려도 같은 SVG가 나오게 한다
    "lines.linewidth": 1.4,
    "legend.frameon": False,
    "legend.fontsize": 7.5,
})

# 선 모양 묶음: 순서대로 쓰면 흑백에서도 구분된다
STYLES = [
    dict(color=K100, lw=1.5, ls="-"),
    dict(color=K70, lw=1.2, ls=(0, (4, 2))),
    dict(color=K40, lw=1.4, ls="-"),
    dict(color=K100, lw=1.0, ls=(0, (1, 1.5))),
]


def load(name, start=None, end=None, scale=1.0):
    """book/data/<name> CSV를 (날짜 목록, 값 목록)으로 읽는다. start, end는 'YYYY-MM-DD' 문자열."""
    xs, ys = [], []
    with open(os.path.join(DATA, name), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            d = row["date"]
            if (start and d < start) or (end and d > end):
                continue
            try:
                v = float(row["value"]) * scale
            except ValueError:
                continue
            xs.append(dt.date.fromisoformat(d))
            ys.append(v)
    return xs, ys


def yearly(xs, ys, how="mean"):
    """월별이나 일별 자료를 연 단위로 묶는다. how: mean(평균) / last(연말 값)."""
    out = {}
    for x, y in zip(xs, ys):
        out.setdefault(x.year, []).append(y)
    years = sorted(out)
    vals = [sum(out[y]) / len(out[y]) if how == "mean" else out[y][-1] for y in years]
    return years, vals


def yoy(xs, ys, lag=12):
    """전년 동기 대비 변화율(%). 월별이면 lag=12, 분기별이면 4."""
    return xs[lag:], [(ys[i] / ys[i - lag] - 1) * 100 for i in range(lag, len(ys))]


def new(height=HEIGHT, ncols=1, nrows=1, **kw):
    fig, ax = plt.subplots(nrows, ncols, figsize=(WIDTH, height), **kw)
    return fig, ax


def date_axis(ax, every=5, fmt="%Y"):
    ax.xaxis.set_major_locator(mdates.YearLocator(every))
    ax.xaxis.set_major_formatter(mdates.DateFormatter(fmt))


def shade(ax, start, end, label=None, y=None):
    """기간 음영(침체기, 위기 등). start, end는 'YYYY-MM-DD'."""
    a, b = dt.date.fromisoformat(start), dt.date.fromisoformat(end)
    ax.axvspan(a, b, color=K15, lw=0, zorder=0)
    if label:
        ymax = ax.get_ylim()[1] if y is None else y
        ax.text(a + (b - a) / 2, ymax, label, ha="center", va="top", fontsize=7, color=K70)


def label_end(ax, x, y, text, dx=4, dy=0, color=K100):
    """선 끝에 이름을 적는다(범례 대신)."""
    ax.annotate(text, (x, y), xytext=(dx, dy), textcoords="offset points", va="center", fontsize=7.5, color=color)


def unit(ax, text):
    """세로축 단위를 왼쪽 위에 작게 적는다. 예: unit(ax, '(%)')."""
    ax.text(0, 1.02, text, transform=ax.transAxes, ha="left", va="bottom", fontsize=7, color=K70)


def save(fig, name, source):
    """figures/<name>.svg 로 저장한다. source는 '한국은행 ECOS'처럼 자료 출처. 그림 아래 왼쪽에 찍힌다."""
    bottom = 0
    if source:
        # 출처가 그림 폭보다 길면 띄어쓰기에서 줄을 바꾼다(본문 폭이 좁아도 그림 밖으로 나가지 않게).
        fw = fig.get_size_inches()[0] * fig.dpi * 0.98
        r = fig.canvas.get_renderer()
        lines, cur = [], ""
        for w in f"자료: {source}".split(" "):
            cand = (cur + " " + w).strip()
            t = fig.text(0, 0, cand, fontsize=6.8)
            wide = t.get_window_extent(r).width > fw
            t.remove()
            if wide and cur:
                lines.append(cur)
                cur = w
            else:
                cur = cand
        lines.append(cur)
        fig.text(0.01, 0.005, "\n".join(lines), ha="left", va="bottom", fontsize=6.8, color=K70, linespacing=1.3)
        bottom = (0.04 + 0.11 * (len(lines) - 1) / fig.get_size_inches()[1])
    fig.tight_layout(rect=(0, bottom, 1, 1))
    os.makedirs(OUT, exist_ok=True)
    path = os.path.join(OUT, f"{name}.svg")
    fig.savefig(path, format="svg", metadata={"Date": None, "Creator": None})
    plt.close(fig)
    print("그림:", os.path.relpath(path, BOOK))
