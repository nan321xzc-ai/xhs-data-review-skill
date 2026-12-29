# xhs-data-review-skill · 小红书数据复盘

**不登录、不托管、不爬取。只读你导出的数据，告诉你下一条发什么。**

小红书 Skill 都在生产端打架：选题、文案、封面、自动发布——
自动托管还有 Cookie 注入、扫码被限、封号的真实代价。
但创作者真正的痛点在后半程：发完不知道为什么没流量、下一条改什么。
数据在创作者中心里看得到，却没人帮你变成决策。

这个 Skill 只做复盘，方法来自真实账号运营验证：

- **单篇诊断**：曝光→点击率→收藏率漏斗，判断卡在分发、封面/标题还是内容
- **类型表现**：哪类选题值得复刻、哪类已验证不行必须停发
- **时段分析**：用自己数据验证最佳发布时间，不抄通用说法
- **队列重排**：候选选题按历史表现评分，弱类型自动降队尾

> A data-review skill for Xiaohongshu (RedNote) creators: no login, no
> account hosting, no scraping — it reads only the CSV you export and
> turns it into next-post decisions. Zero-dependency Python scripts.

## 快速开始

```bash
python3 scripts/analyze.py examples/data.csv
python3 scripts/score_topics.py examples/data.csv examples/candidates.csv
```

数据格式见 [`references/data-template.md`](references/data-template.md)，
复盘模板与封面自检清单在 `references/`。

## 说明

只承诺把复盘变成可执行决策，不承诺涨粉或爆款。
平台口径以创作者中心最新说明为准。MIT License。
