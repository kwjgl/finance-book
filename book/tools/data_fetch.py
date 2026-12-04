#!/usr/bin/env python3
"""공개 통계를 받아 book/data/ 에 CSV로 저장한다. 렌더할 때는 이 도구를 쓰지 않는다(받아 둔 CSV만 쓴다).

실행(저장소 맨 위 폴더에서):
    python3 book/tools/data_fetch.py fred DFF IRLTLT01KRM156N
        미국 FRED 시리즈를 받는다. 키가 필요 없다. 결과: book/data/fred_<ID>.csv (date,value)
    python3 book/tools/data_fetch.py ecos 722Y001 M 200001 202512 0101000
        한국은행 ECOS 통계를 받는다. 인수: 통계표코드 주기(A/Q/M/D) 시작 끝 [항목코드1 항목코드2 ...]
        환경 변수 ECOS_KEY 가 있으면 그 키를, 없으면 공개 견본 키(sample, 한 번에 10건)를 써서 나눠 받는다.
        결과: book/data/ecos_<통계표>_<항목코드들>_<주기>.csv (date,value)

받은 자료의 출처는 CSV 옆 <이름>.meta.json 에 남는다(그림 아래 "자료:" 줄과 부록 B의 근거).
같은 자료를 다시 받으면 덮어쓰고 받은 날을 고친다.
"""
import csv
import datetime as dt
import io
import json
import os
import sys
import time
import urllib.parse
import urllib.request

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
DATA = os.path.join(ROOT, "data")
UA = {"User-Agent": "book-data-fetch/1.0"}


def _get(url, tries=4):
    for i in range(tries):
        try:
            req = urllib.request.Request(url, headers=UA)
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read().decode("utf-8")
        except Exception as e:  # 네트워크 오류는 잠깐 쉬고 다시
            if i == tries - 1:
                raise
            time.sleep(2 * (i + 1))


def _save(name, rows, meta):
    os.makedirs(DATA, exist_ok=True)
    path = os.path.join(DATA, name)
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["date", "value"])
        w.writerows(rows)
    meta["fetched"] = dt.date.today().isoformat()
    meta["rows"] = len(rows)
    with open(path[:-4] + ".meta.json", "w", encoding="utf-8") as f:
        json.dump(meta, f, ensure_ascii=False, indent=1, sort_keys=True)
    print(f"{name}: {len(rows)}행 ({rows[0][0] if rows else '-'} ~ {rows[-1][0] if rows else '-'})")


def fred(series_id):
    url = "https://fred.stlouisfed.org/graph/fredgraph.csv?id=" + urllib.parse.quote(series_id)
    text = _get(url)
    rd = csv.reader(io.StringIO(text))
    next(rd)
    rows = [(d, v) for d, v in rd if v not in (".", "")]
    _save(f"fred_{series_id}.csv", rows,
          {"source": "FRED", "org": "미국 세인트루이스 연방준비은행", "series": series_id,
           "url": f"https://fred.stlouisfed.org/series/{series_id}"})


def _ecos_date(t, cycle):
    if cycle == "M":
        return f"{t[:4]}-{t[4:6]}-01"
    if cycle == "Q":
        q = int(t[-1])
        return f"{t[:4]}-{(q - 1) * 3 + 1:02d}-01"
    if cycle == "A":
        return f"{t[:4]}-01-01"
    return f"{t[:4]}-{t[4:6]}-{t[6:8]}"


def ecos(stat, cycle, start, end, *items):
    key = os.environ.get("ECOS_KEY", "sample")
    step = 1000 if key != "sample" else 10
    item_path = "/".join(items)
    rows, first, name_seen, seen_codes = [], 1, "", set()
    while True:
        last = first + step - 1
        url = (f"https://ecos.bok.or.kr/api/StatisticSearch/{key}/json/kr/{first}/{last}/"
               f"{stat}/{cycle}/{start}/{end}/{item_path}")
        data = json.loads(_get(url))
        if "StatisticSearch" not in data:
            msg = data.get("RESULT", {}).get("MESSAGE", data)
            if rows:
                break
            raise SystemExit(f"ECOS 오류: {msg}")
        block = data["StatisticSearch"]
        total = int(block["list_total_count"])
        for r in block["row"]:
            rows.append((_ecos_date(r["TIME"], cycle), r["DATA_VALUE"]))
            seen_codes.add("/".join(x for x in (r.get("ITEM_CODE1"), r.get("ITEM_CODE2"), r.get("ITEM_CODE3")) if x))
            name_seen = " / ".join(x for x in (r.get("STAT_NAME"), r.get("ITEM_NAME1"), r.get("ITEM_NAME2"),
                                                r.get("ITEM_NAME3")) if x)
            unit = r.get("UNIT_NAME", "")
        if last >= total:
            break
        first = last + 1
        time.sleep(0.3)
    codes = {r for r in seen_codes}
    if len(codes) > 1:
        print(f"주의: 항목이 {len(codes)}가지 섞여 있습니다({', '.join(sorted(codes))[:120]}). "
              "항목코드를 더 자세히 주어 하나만 받으세요(예: 원계열과 계절조정, 평균과 말일).")
    tag = "_".join(items).replace("*", "ALL") if items else "all"
    _save(f"ecos_{stat}_{tag}_{cycle}.csv", rows,
          {"source": "ECOS", "org": "한국은행 경제통계시스템", "series": f"{stat} {item_path}",
           "name": name_seen, "unit": unit, "url": "https://ecos.bok.or.kr"})


if __name__ == "__main__":
    if len(sys.argv) < 3:
        print(__doc__)
        sys.exit(2)
    kind, args = sys.argv[1], sys.argv[2:]
    if kind == "fred":
        for s in args:
            fred(s)
    elif kind == "ecos":
        ecos(*args)
    else:
        print(__doc__)
        sys.exit(2)
