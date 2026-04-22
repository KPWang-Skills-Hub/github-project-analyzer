# table-image-generator 配置模板

## 统一的表格样式

所有表格统一使用蓝色表头 `#1E40AF`，不要乱改！

---

## GitHub AI 趋势榜

```python
generate_table(
    data=all_data,
    title='过去一周GitHub AI趋势榜',
    width=1200,
    font_size=18,
    header_color='#1E40AF',
    col_widths=[2, 5, 1.5, 1.5],
    padding=15
)
```

| 列 | 比例 | 内容 |
|---|-----|------|
| 项目 | 2 | owner/repo 名 |
| 简介 | 5 | 描述文字 |
| 语言 | 1.5 | 编程语言 |
| 新增star | 1.5 | 数字 |

---

## HuggingFace 模型热度榜

```python
generate_table(
    data=all_data,
    title='Hugging Face模型热度榜单',
    width=1200,
    font_size=17,
    header_color='#1E40AF',
    col_widths=[4, 1.5, 1.5, 1.5, 1.5],
    padding=12
)
```

| 列 | 比例 | 内容 |
|---|-----|------|
| 模型 | 4 | 名称 |
| 下载量 | 1.5 | 数字（1.2K格式） |
| 点赞数 | 1.5 | 数字（1.2K格式） |
| 类型 | 1.5 | 中文类型名 |
| 更新时间 | 1.5 | YYYY-MM-DD |

---

## 通用参数说明

| 参数 | 默认值 | 说明 |
|------|--------|------|
| width | 1080 | 图片宽度 |
| font_size | 22 | 字体大小 |
| header_color | #1E40AF | 表头颜色（蓝色） |
| col_widths | 等宽 | 列宽比例列表 |
| padding | 15 | 单元格内边距 |

## 样式

- 所有内容水平+垂直居中
- 标题居中
- 按像素宽度换行
- 自适应行高
- 无大片留白

---

## ai-news-v10 集成方式

在 `main.py` 中调用：

```python
from table_image import generate_table, send_to_feishu

# 分流
github_items = [n for n in api_news if n.source == 'github']
hf_items = [n for n in api_news if n.source == 'huggingface']
```

---

**不要随便改！**