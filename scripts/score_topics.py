#!/usr/bin/env python3
"""选题评分 + 队列重排：用历史类型表现给候选选题排序。

用法：
    python3 score_topics.py data.csv candidates.csv
candidates.csv 表头：选题,类型,新颖度(1-5),制作成本(1-5,越低越省)
评分 = 类型历史曝光中位数(归一化)*0.6 + 新颖度/5*0.25 + (6-成本)/5*0.15
已验证弱的类型（曝光中位数低于全账号中位数 50%）直接降到队尾并标注。
"""
import argparse
import csv
import statistics
import sys
from collections import defaultdict

sys.path.insert(0, __file__.rsplit("/", 1)[0])
from analyze import load  # noqa: E402


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="选题评分与队列重排")
    p.add_argument("data", help="历史数据 CSV")
    p.add_argument("candidates", help="候选选题 CSV")
    args = p.parse_args(argv)

    rows = load(args.data)
    if not rows:
        print("历史数据为空", file=sys.stderr)
        return 2
    overall = statistics.median(r["impressions"] for r in rows)
    by_type = defaultdict(list)
    for r in rows:
        by_type[r.get("type") or "未分类"].append(r["impressions"])
    type_med = {t: statistics.median(v) for t, v in by_type.items()}
    best = max(type_med.values()) or 1

    scored = []
    with open(args.candidates, encoding="utf-8-sig", newline="") as f:
        for raw in csv.DictReader(f):
            title = (raw.get("选题") or raw.get("title") or "").strip()
            if not title:
                continue
            typ = (raw.get("类型") or raw.get("type") or "未分类").strip()
            novelty = float(raw.get("新颖度") or 3)
            cost = float(raw.get("制作成本") or 3)
            hist = type_med.get(typ, overall * 0.5)
            weak = typ in type_med and hist < overall * 0.5
            score = (hist / best * 0.6 + novelty / 5 * 0.25
                     + (6 - cost) / 5 * 0.15)
            scored.append((weak, -score, title, typ, score))

    scored.sort()
    print("# 下周队列（按评分排序）")
    for i, (weak, _, title, typ, score) in enumerate(scored, 1):
        tag = " ⚠️已验证弱类型，建议停发或换角度" if weak else ""
        print(f"{i}. 《{title}》（{typ}）评分 {score:.2f}{tag}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
