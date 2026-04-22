---
name: qbitai-collector
description: |
  量子位（QbitAI）AI资讯数据收集器。抓取量子位资讯页面的新闻列表，
  返回标准化的JSON数据。

  触发场景：
  (1) 需要获取量子位AI资讯
  (2) 指定parser为qbitai时调用
---

# 量子位 AI资讯收集器

## 功能

- 抓取 https://www.qbitai.com/ 资讯页面
- 只保留**作者为"量子位"**的新闻（过滤转载/投稿）
- 返回标准化JSON格式数据（与InfoQ、虎嗅保持统一）

## 输出格式

```json
[
  {
    "title": "新闻标题",
    "desc": "摘要内容",
    "link": "https://www.qbitai.com/2026/04/xxx.html",
    "time_ago": "7小时前",
    "source": "量子位"
  }
]
```

## 使用方式

```bash
python3 scripts/qbitai_collector.py
```
