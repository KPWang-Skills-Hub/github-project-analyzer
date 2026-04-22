---
name: minimax-image
description: |
  MiniMax 文生图工具。通过 MiniMax API 生成图片，支持 image-01 和 image-01-live 模型。
  
  触发场景：
  (1) 用户要求生成图片
  (2) 需要文生图功能
  (3) 提到"画图"、"生成图片"、"文生图"
---

# MiniMax 文生图

## 功能

调用 MiniMax API 生成图片，支持以下模型：
- `image-01`: 高质量静态图片生成
- `image-01-live`: 动漫风格动态图片生成

## 配置

需要先在 `~/.openclaw/config.json` 中配置 API Key：

```json
{
  "minimax": {
    "api_key": "你的Token Plan API Key（sk-cp-开头）"
  }
}
```

## 使用方法

### 方式一：直接调用函数

```python
from skills.minimax_image import generate_image

# 生成图片
result = generate_image(
    prompt="一只可爱的小猫咪在草地上",
    model="image-01",
    aspect_ratio="1:1",
    num_images=1
)

# 返回结果包含:
# - image_url: 图片URL
# - local_path: 下载到本地的路径
```

### 方式二：通过工具调用

当用户需要生成图片时，使用 `minimax_image` 工具。

## 参数说明

| 参数 | 必填 | 说明 | 默认值 |
|------|------|------|--------|
| prompt | ✅ | 图片描述（≤1500字符） | - |
| model | ✅ | 模型名称：`image-01` 或 `image-01-live` | image-01 |
| aspect_ratio | - | 宽高比：`1:1`, `16:9`, `4:3`, `3:2`, `2:3`, `3:4`, `9:16`, `21:9` | 1:1 |
| num_images | - | 生成数量（1-4） | 1 |
| width | - | 宽度（512-2048，仅image-01，需是8的倍数） | - |
| height | - | 高度（512-2048，仅image-01，需是8的倍数） | - |
| style | - | 画风（仅image-01-live）：漫画/元气/水彩/等 | - |

## 示例

```
用户: 帮我画一只戴帽子的小狗
-> 调用 generate_image(prompt="一只戴帽子的小狗", model="image-01")
```

## 注意事项

- 额度：image-01 每日50张，image-01-live 每日120张（Plus版）
- 图片URL有效期24小时
- 生成的图片会默认保存到 ~/.openclaw/workspace/images/ 目录