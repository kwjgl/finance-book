"""전체 PDF를 1권과 2권으로 나눈다(두 권으로 무선 제본할 때만 쓰는 선택 기능).

분책은 book/typst/book-info.typ 의 `#let split-volumes = true` 일 때만 한다.
false 이거나 설정을 찾지 못하면 "분책 안 함"을 알리고 아무것도 바꾸지 않고 끝난다(오류 아님).

분책을 켜면 렌더 때 책 맨 끝에 [제작 과정(켰을 때), 2권 표제지, 2권 판권면]이 찍힌다(book-design.typ).
이 스크립트가 하는 일:
  1권: 첫 쪽부터 2권 첫 부(book-info.typ 의 first-part) 앞 쪽까지 + 제작 과정.
  2권: 2권 표제지와 판권면 + 차례 + 2권 첫 부부터 끝까지 + 제작 과정.
  전체 PDF는 2권 표제지와 판권면을 뺀 파일(본문 + 제작 과정)로 덮어쓴다.
쪽 번호는 두 권이 이어지고, 차례는 두 권 모두 전체 차례를 싣는다.
2권 앞부분 쪽 수가 홀수면 빈 쪽을 하나 넣어 2권 첫 부가 오른쪽(홀수 쪽)에 오게 한다.

쓰는 법: python split_volumes.py 전체.pdf 출력폴더 [book-info.typ 경로]
"""
import re
import sys
from pathlib import Path

from pypdf import PdfReader, PdfWriter

DEFAULT_INFO = Path(__file__).resolve().parent.parent / "typst" / "book-info.typ"


def read_settings(info_path):
    """book-info.typ 에서 분책 설정을 읽는다. 분책을 하지 않으면 None."""
    if not info_path.exists():
        return None
    src = info_path.read_text(encoding="utf-8")
    # 주석 줄은 빼고 읽는다
    src = "\n".join(re.sub(r"(^|\s)//.*$", "", ln) for ln in src.split("\n"))
    m = re.search(r"#let\s+split-volumes\s*=\s*(true|false)", src)
    if not m or m.group(1) != "true":
        return None
    labels = re.findall(r'label:\s*"([^"]+)"', src)
    first = re.findall(r'first-part:\s*"([^"]+)"', src)
    making = re.search(r'#let\s+making-enabled\s*=\s*(true|false)', src)
    title = re.search(r'#let\s+making-title\s*=\s*"([^"]+)"', src)
    if len(labels) < 2 or not first:
        sys.exit("book-info.typ: split-volumes 가 true 인데 volumes 의 label 두 개와 first-part 를 찾지 못했습니다.")
    return {
        "vol2": labels[1],
        "marker": first[0],
        "making": bool(making and making.group(1) == "true"),
        "making_title": title.group(1) if title else "",
    }


def page_text(page):
    return (page.extract_text() or "").strip()


def squash(s):
    return re.sub(r"\s+", "", s)


def main():
    if len(sys.argv) < 3:
        print(__doc__)
        return 2
    src = Path(sys.argv[1])
    out_dir = Path(sys.argv[2])
    info = Path(sys.argv[3]) if len(sys.argv) > 3 else DEFAULT_INFO
    cfg = read_settings(info)
    if cfg is None:
        print("분책 안 함: book-info.typ 의 split-volumes 가 true 가 아닙니다. 전체 PDF만 둡니다.")
        return 0

    reader = PdfReader(str(src))
    texts = [page_text(p) for p in reader.pages]
    n = len(texts)
    vol2 = squash(cfg["vol2"])

    # 맨 끝 두 쪽이 2권 표제지와 판권면인지 확인한다
    if n < 5 or vol2 not in squash(texts[n - 2]) or vol2 not in squash(texts[n - 1]):
        sys.exit(f"맨 끝 두 쪽에서 '{cfg['vol2']}' 표제지와 판권면을 찾지 못했습니다.")
    v2_front = [n - 2, n - 1]
    body_end = n - 2
    making = None
    if cfg["making"]:
        if cfg["making_title"] and squash(cfg["making_title"]) not in squash(texts[n - 3]):
            sys.exit("2권 표제지 앞 쪽에서 제작 과정 쪽을 찾지 못했습니다.")
        making = n - 3
        body_end = n - 3

    toc_pages = [i for i, t in enumerate(texts) if t.startswith("차례")]
    if not toc_pages:
        sys.exit("차례 쪽을 찾지 못했습니다.")
    front_end = toc_pages[-1] + 1  # 표제지~차례 끝 (0부터 센 끝 위치, 미포함)

    marker = squash(cfg["marker"])
    split = None
    for i in range(front_end, body_end):
        t = squash(texts[i])
        if "PART" in t and marker in t:
            split = i
            break
    if split is None:
        sys.exit(f"'{cfg['marker']}' 부 첫 쪽을 찾지 못했습니다.")

    def tail(w):
        if making is not None:
            w.add_page(reader.pages[making])

    stem = src.stem
    full = PdfWriter()
    for i in range(0, body_end):
        full.add_page(reader.pages[i])
    tail(full)

    w1 = PdfWriter()
    for i in range(0, split):
        w1.add_page(reader.pages[i])
    tail(w1)
    w1.write(str(out_dir / f"{stem}-1권.pdf"))

    w2 = PdfWriter()
    for i in v2_front:
        w2.add_page(reader.pages[i])
    for i in range(2, front_end):  # 1권 표제지와 판권면(0, 1쪽)은 빼고 차례까지
        w2.add_page(reader.pages[i])
    if front_end % 2 == 1:
        box = reader.pages[0].mediabox
        w2.add_blank_page(width=box.width, height=box.height)
    for i in range(split, body_end):
        w2.add_page(reader.pages[i])
    tail(w2)
    w2.write(str(out_dir / f"{stem}-2권.pdf"))

    full.write(str(src))  # 2권 앞 두 쪽을 뺀 전체 PDF로 덮어쓴다

    print(f"전체 {len(full.pages)}쪽: 1권 {len(w1.pages)}쪽, 2권 {len(w2.pages)}쪽")
    return 0


if __name__ == "__main__":
    sys.exit(main())
