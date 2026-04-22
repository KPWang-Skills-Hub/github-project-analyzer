---
name: infoq-collector
description: |
  InfoQ AI资讯数据收集器。抓取InfoQ AI简报页面的新闻列表，
  返回标准化的JSON数据。
  
  触发场景：
  (1) 需要获取InfoQ AI资讯
  (2) 指定parser为infoq时调用
---

# InfoQ AI资讯收集器

## 功能

- 抓取 https://www.infoq.cn/aibriefs 页面的新闻
- 返回标准化JSON格式数据

## 输出格式

```json
[
  {
    "title": "新闻标题",
    "desc": "摘要内容",
    "time_ago": "X小时前",
    "source": "InfoQ"
  }
]
```

## 使用方式

```bash
python3 scripts/infoq_collector.py
# 或指定URL
python3 scripts/infoq_collector.py https://www.infoq.cn/aibriefs
```