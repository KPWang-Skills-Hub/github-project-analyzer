---
name: table-image-generator
description: |
  将数据生成图片表格。通过 PIL 绘制精确的数据表格图片，支持任意行数列数。
  
  触发场景：
  (1) 用户要求生成表格图片
  (2) 需要把数据转成图片
  (3) 提到"表格"、"数据可视化"、"生成图片表格"
---

# Table Image Generator

## 功能

将 JSON 数据转换为图片表格，支持：
- 任意行数、任意列数
- 自定义标题
- 多种对齐方式
- 可配置的样式

## 使用方法

### 命令行调用

```bash
python3 ~/.openclaw/workspace/skills/table-image-generator/table_image.py \
  --data '[["Rank","Project","Stars"],["#1","tensorflow","180K"],["#2","vscode","160K"]]' \
  --title "GitHub Top10"
```

### Python 代码调用

```python
from skills.table_image_generator import generate_table

result = generate_table(
    data=[
        ["Rank", "Project", "Stars", "Company"],
        ["#1", "tensorflow", "180K", "Google"],
        ["#2", "vscode", "160K", "Microsoft"],
        ["#3", "react", "220K", "Meta"],
    ],
    title="GitHub Star Top10"
)
print(result)  # {"success": true, "image_path": "...", "image_url": "..."}
```

## 参数说明

| 参数 | 必填 | 说明 | 默认值 |
|------|------|------|--------|
| **data** | ✅ | 表格数据，二维数组 | - |
| **title** | - | 表格标题 | "数据表格" |
| **align** | - | 对齐方式: left/center/right | center |
| **width** | - | 图片宽度 | 1080 |
| **header_color** | - | 表头背景色 | #1E40AF |
| **font_size** | - | 字体大小 | 22 |

## 返回结果

```python
{
    "success": bool,           # 是否成功
    "image_path": str,          # 本地图片路径
    "image_url": str,           # 微信素材库URL（如果需要）
    "dimensions": [width, height],  # 图片尺寸
    "error": str               # 错误信息（如果失败）
}
```

## 示例数据

**GitHub Star 排名：**
```json
[
  ["Rank", "Project", "Stars", "Company"],
  ["#1", "tensorflow", "180K", "Google"],
  ["#2", "vscode", "160K", "Microsoft"],
  ["#3", "react", "220K", "Meta"],
  ["#4", "bootstrap", "165K", "Bootstrap"],
  ["#5", "kubernetes", "110K", "CNCF"]
]
```

**大模型使用量排名：**
```json
[
  ["Model", "Users", "Growth"],
  ["GPT-4", "1.2M", "+15%"],
  ["Claude-3", "800K", "+22%"],
  ["Gemini", "600K", "+30%"]
]
```

## 输出位置

生成的图片保存在：`~/.openclaw/workspace/images/table_*.jpg`