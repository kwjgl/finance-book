#!/usr/bin/env python3
"""설명 그림(SVG)을 만든다. 결과는 book/figures/*.svg.

실행:  python3 book/tools/make_figures.py
그림은 책 내지와 같은 흑백 규칙을 따른다(검정 100/70/40/15 %, 코드 바탕 5 %). 색은 쓰지 않는다.
PDF(Typst)와 HTML 모두 이 SVG를 그대로 쓴다. 글꼴은 IBM Plex Sans KR / IBM Plex Mono.
그림을 고칠 때는 SVG를 손으로 고치지 말고 이 파일을 고친 뒤 다시 실행한다.

새 그림을 만드는 순서:
  1. 아래 sample_flow() 를 복사해 새 함수를 만든다(함수 하나가 그림 하나).
  2. 맨 아래 main() 에 그 함수 이름을 한 줄 더한다.
  3. python3 book/tools/make_figures.py 를 실행하면 book/figures/ 에 SVG가 생긴다.
  4. 원고에 ![캡션](../figures/이름.svg){#fig-이름 fig-alt="그림 설명" width=100%} 로 넣는다.
그림이 많아지면 장마다 파일(make_figures_ch02.py 등)을 따로 두고 main() 에서 불러도 된다.
"""
import os
from xml.sax.saxutils import escape

K100, K70, K40, K15, K5, WHITE = "#000000", "#4d4d4d", "#999999", "#d9d9d9", "#f2f2f2", "#ffffff"
SANS = "IBM Plex Sans KR, Malgun Gothic, Apple SD Gothic Neo, Noto Sans CJK KR, sans-serif"
MONO = "IBM Plex Mono, IBM Plex Sans KR, Consolas, monospace"
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "figures")


class Svg:
    def __init__(self, w, h, title, desc):
        self.w, self.h = w, h
        self.parts = [
            f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" role="img">',
            f"<title>{escape(title)}</title>", f"<desc>{escape(desc)}</desc>",
            f'<rect x="0" y="0" width="{w}" height="{h}" fill="{WHITE}"/>',
        ]

    def add(self, s):
        self.parts.append(s)

    def rect(self, x, y, w, h, fill=WHITE, stroke=K100, sw=1.0, rx=0, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}"{st}{d}/>')

    def circle(self, cx, cy, r, fill=K100, stroke=None, sw=1.0):
        st = f' stroke="{stroke}" stroke-width="{sw}"' if stroke else ""
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"{st}/>')

    def line(self, x1, y1, x2, y2, stroke=K100, sw=1.0, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def path(self, d, stroke=K100, sw=1.0, fill="none", dash=None):
        dd = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" stroke-linejoin="round"{dd}/>')

    def text(self, x, y, s, size=13, weight="normal", anchor="start", fill=K100, mono=False):
        fam = MONO if mono else SANS
        self.add(f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" font-weight="{weight}" '
                 f'text-anchor="{anchor}" fill="{fill}">{escape(s)}</text>')

    def arrow(self, x1, y, x2, sw=1.6, stroke=K100):
        """가로 화살표(왼쪽에서 오른쪽, x2가 끝)."""
        self.line(x1, y, x2 - 7, y, stroke=stroke, sw=sw)
        self.add(f'<polygon points="{x2},{y} {x2 - 9},{y - 5} {x2 - 9},{y + 5}" fill="{stroke}"/>')

    def save(self, name):
        os.makedirs(OUT, exist_ok=True)
        with open(os.path.join(OUT, name), "w", encoding="utf-8") as f:
            f.write("\n".join(self.parts + ["</svg>"]) + "\n")


# --------------------------------------------------------------------------------------------
# 견본 그림: 세 단계 흐름 (상자, 화살표, 음영, 점선 사용 예)
# --------------------------------------------------------------------------------------------
def sample_flow():
    s = Svg(640, 150, "세 단계 흐름", "첫째 단계에서 둘째 단계를 거쳐 셋째 단계로 가는 흐름")
    boxes = [("첫째 단계", "준비", WHITE, None), ("둘째 단계", "진행", K15, None), ("셋째 단계", "정리", WHITE, "6 4")]
    w, h, gap, y = 170, 84, 45, 33
    x0 = (640 - (3 * w + 2 * gap)) / 2
    for i, (name, sub, fill, dash) in enumerate(boxes):
        x = x0 + i * (w + gap)
        s.rect(x, y, w, h, fill=fill, stroke=K100, sw=1.4, rx=8, dash=dash)
        s.text(x + w / 2, y + 36, name, 15, "bold", "middle")
        s.text(x + w / 2, y + 60, sub, 12.5, "normal", "middle", K70)
        if i < 2:
            s.arrow(x + w + 6, y + h / 2, x + w + gap - 6)
    s.save("sample_flow.svg")


def main():
    sample_flow()


if __name__ == "__main__":
    main()
