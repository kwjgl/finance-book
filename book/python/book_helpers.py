"""코드를 실행하는 Python 책에서만 쓰는 도우미(코드 없는 책에서는 쓰지 않는다).

장 맨 앞의 setup 코드 상자에서:
    import sys; sys.path.insert(0, "../python")
    from book_helpers import ans, print_answers, use_book_style
    use_book_style()

ans("1", "정답 본문")  : HTML에서는 그 자리에 접힌 정답 상자, PDF에서는 장 끝으로 모은다.
print_answers()        : 장 맨 끝에서 부른다(PDF에서만 "정답과 해설" 절을 찍는다).
두 함수를 부르는 코드 상자에는  #| echo: false  와  #| output: asis  를 붙인다.
필요한 패키지: matplotlib (book/requirements.txt 에 적는다)
"""
# 그림 색: 흑백 전용(검정 100 / 70 / 40 / 15 %). 집단은 점 모양, 선 종류, 명암으로 구분한다.
BOOK_COLORS = {"primary": "#4d4d4d", "accent": "#000000", "accent_light": "#d9d9d9",
               "mid": "#999999", "paper": "#ffffff", "ink": "#000000", "grid": "#d9d9d9"}

_answers = []


def use_book_style():
    """matplotlib 그림을 책의 흑백 모양으로 맞춘다."""
    import matplotlib as mpl
    from cycler import cycler
    mpl.rcParams.update({
        "axes.prop_cycle": cycler(color=["#000000", "#4d4d4d", "#999999"]) + cycler(linestyle=["-", "--", ":"]),
        "axes.edgecolor": BOOK_COLORS["ink"], "axes.grid": True, "grid.color": BOOK_COLORS["grid"],
        "grid.linewidth": 0.5, "axes.spines.top": False, "axes.spines.right": False,
        "figure.facecolor": BOOK_COLORS["paper"], "savefig.facecolor": BOOK_COLORS["paper"],
    })


def ans(label, *body):
    """정답 하나. 출력 형식을 알아낼 필요가 없도록, Quarto의 조건부 블록을 찍는다.
    HTML에서는 접힌 상자가 보이고, PDF에서는 이 자리에 아무것도 나오지 않는다(장 끝에 모인다)."""
    text = "\n\n".join(body)
    _answers.append((label, text))
    print('\n\n::: {.content-visible when-format="html"}\n'
          '::: {.callout-caution collapse="true" title="정답 보기"}\n\n'
          f"**{label}.** {text}\n\n:::\n:::\n")


def print_answers():
    """모아 둔 정답을 장 끝에 찍는다. HTML에서는 숨겨지고 PDF에서만 보인다."""
    if not _answers:
        return
    print('\n\n::: {.content-hidden when-format="html"}\n\n## 정답과 해설 {.unnumbered}\n')
    for label, text in _answers:
        print(f"**{label}.** {text}\n")
    print(":::\n")
    _answers.clear()
