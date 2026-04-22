---
name: aiera-collector
description: |
  新智元AI资讯数据收集器。抓取新智元(aiera.com.cn)的AI资讯页面，
  返回标准化的JSON数据。
  
  触发场景：
  (1) 需要获取新智元AI资讯
  (2) 指定parser为aiera时调用
---

# 新智元AI资讯收集器

## 功能

- 抓取 https://aiera.com.cn 页面的AI资讯
- 返回标准化JSON格式数据

## 输出格式

```json
[
  {
    "title": "新闻标题",
    "link": "原文链接",
    "time_ago": "X小时前",
    "source": "新智元"
  }
]
```

## 使用方式

```bash
python3 scripts/aiera_collector.py
# 或指定URL
python3 scripts/aiera_collector.py https://aiera.com.cn/
```
