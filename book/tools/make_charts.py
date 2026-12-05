#!/usr/bin/env python3
"""장마다 있는 통계 그래프 스크립트(book/tools/figs/chNN.py)를 실행해 book/figures/ 에 SVG를 만든다.

실행(저장소 맨 위 폴더에서):
    python3 book/tools/make_charts.py        # 모든 장
    python3 book/tools/make_charts.py 02 03  # 2장과 3장만
필요한 것: Python, matplotlib (pip install matplotlib). 렌더(CI)에는 필요 없다.
각 chNN.py 는 main() 함수 하나를 둔다. 공통 양식은 charts.py.
"""
import glob
import importlib.util
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


def run(path):
    spec = importlib.util.spec_from_file_location(os.path.basename(path)[:-3], path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    mod.main()


if __name__ == "__main__":
    want = sys.argv[1:]
    for p in sorted(glob.glob(os.path.join(HERE, "figs", "ch*.py"))):
        if want and not any(os.path.basename(p).startswith(f"ch{w}") for w in want):
            continue
        print("==", os.path.basename(p))
        run(p)
