#!/usr/bin/env python3
"""小红书数据复盘：只读你导出的数据，诊断卡在哪、下一条发什么。

不登录、不托管、不爬取。零依赖，Python 3.9+。

输入 CSV（创作者中心导出或手动录入，表头中英文都认）：
    日期,标题,类型,曝光,观看,点击率,点赞,收藏,评论,涨粉
    2026-12-28 20:00,跨年时钟,时钟,67000,4869,6.6,320,326,41,58

用法：
    python3 analyze.py data.csv              # 诊断报告（Markdown）
    python3 analyze.py data.csv --out 周报.md
"""
import argparse
import csv
import statistics
import sys
from collections import defaultdict

ALIASES = {
    "date": ["日期", "发布时间", "date", "time"],
    "title": ["标题", "笔记标题", "title"],
    "type": ["类型", "分类", "type", "category"],
    "impressions": ["曝光", "曝光量", "impressions"],
    "views": ["观看", "观看量", "阅读", "views"],
    "ctr": ["点击率", "ctr"],
    "likes": ["点赞", "likes"],
    "saves": ["收藏", "saves", "collects"],
    "comments": ["评论", "comments"],
    "followers": ["涨粉", "新增关注", "followers"],
}
NUMERIC = ["impressions", "views", "ctr", "likes", "saves", "comments",
           "followers"]


def load(path):
    rows = []
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        fieldmap = {}
        for field in reader.fieldnames or []:
            key = field.strip().lower()
            for canon, names in ALIASES.items():
                if key in [n.lower() for n in names]:
                    fieldmap[field] = canon
        for raw in reader:
            row = {}
            for field, canon in fieldmap.items():
                row[canon] = (raw.get(field) or "").strip()
            if not row.get("title"):
                continue
            for k in NUMERIC:
                v = row.get(k, "").replace(",", "").replace("%", "")
                try:
                    row[k] = float(v) if v else 0.0
                except ValueError:
                    row[k] = 0.0
            if row["ctr"] == 0 and row["impressions"] > 0:
                row["ctr"] = row["views"] / row["impressions"] * 100
            row["engage"] = row["likes"] + row["saves"] + row["comments"]
            row["save_rate"] = (row["saves"] / row["views"] * 100
                                if row["views"] else 0.0)
            rows.append(row)
    return rows


def diagnose(row, med_ctr, med_save):
    """判断一篇笔记卡在封面/标题、内容还是分发。"""
    if row["impressions"] < 500:
        return "分发不足：先看发布时间与话题，不要急着改内容"
    if row["ctr"] < med_ctr * 0.7:
        return "卡在封面/标题：曝光够但没人点，换封面大字与标题场景词"
    if row["save_rate"] < med_save * 0.7:
        return "卡在内容价值：有人点但不收藏，补干货密度或可保存清单"
    return "健康：可复刻同类型，排进下周队列"


def hour_of(date_str):
    for sep in (" ", "T"):
        if sep in date_str:
            tail = date_str.split(sep)[-1]
            if ":" in tail:
                try:
                    return int(tail.split(":")[0])
                except ValueError:
                    return None
    return None


def report(rows):
    if not rows:
        return "没有读到数据行，检查 CSV 表头（日期,标题,类型,曝光,观看,点击率,点赞,收藏,评论,涨粉）"
    med_ctr = statistics.median(r["ctr"] for r in rows)
    med_save = statistics.median(r["save_rate"] for r in rows)
    out = [f"# 数据复盘报告（{len(rows)} 篇）", "",
           f"点击率中位数 {med_ctr:.1f}% · 收藏率中位数 {med_save:.1f}%", "",
           "## 单篇诊断（按曝光排序）"]
    for r in sorted(rows, key=lambda x: -x["impressions"]):
        out.append(f"- 《{r['title']}》曝光{int(r['impressions'])} "
                   f"点击率{r['ctr']:.1f}% 收藏{int(r['saves'])} → "
                   f"{diagnose(r, med_ctr, med_save)}")

    by_type = defaultdict(list)
    for r in rows:
        by_type[r.get("type") or "未分类"].append(r)
    out += ["", "## 类型表现（决定下周多发什么）"]
    for t, rs in sorted(by_type.items(),
                        key=lambda kv: -statistics.median(
                            r["impressions"] for r in kv[1])):
        out.append(f"- {t}：{len(rs)} 篇，曝光中位数 "
                   f"{int(statistics.median(r['impressions'] for r in rs))}，"
                   f"收藏中位数 {int(statistics.median(r['saves'] for r in rs))}")

    by_hour = defaultdict(list)
    for r in rows:
        h = hour_of(r.get("date", ""))
        if h is not None:
            by_hour[h].append(r["impressions"])
    if by_hour:
        out += ["", "## 发布时间（用自己数据验证，不抄通用说法）"]
        for h in sorted(by_hour, key=lambda h: -statistics.median(by_hour[h])):
            out.append(f"- {h}:00 发 {len(by_hour[h])} 篇，曝光中位数 "
                       f"{int(statistics.median(by_hour[h]))}")

    top = max(rows, key=lambda r: r["saves"])
    bottom = min(rows, key=lambda r: r["impressions"])
    out += ["", "## 本周结论",
            f"- 最值得复刻：《{top['title']}》（收藏 {int(top['saves'])}）",
            f"- 先停一停：《{bottom['title']}》这类（曝光 {int(bottom['impressions'])}）",
            "- 下周实验：只改一个变量（封面版式/时段/标题结构），其余保持不变",
            "", "> 本报告只做复盘决策，不承诺涨粉或爆款；平台口径以创作者中心为准。"]
    return "\n".join(out) + "\n"


def main(argv=None) -> int:
    p = argparse.ArgumentParser(description="小红书数据复盘诊断")
    p.add_argument("csv", help="导出或手动录入的 CSV")
    p.add_argument("--out", help="报告输出文件，不填则打印")
    args = p.parse_args(argv)
    text = report(load(args.csv))
    if args.out:
        open(args.out, "w", encoding="utf-8").write(text)
        print(f"已写入 {args.out}")
    else:
        print(text)
    return 0


if __name__ == "__main__":
    sys.exit(main())
