#!/usr/bin/env python3
"""
Table Image Generator - 将数据生成图片表格
参考千问的算法：按像素宽度换行 + 垂直居中 + 自适应行高
"""
import os
import json
import re
import requests
from pathlib import Path
from datetime import datetime
from PIL import Image, ImageDraw, ImageFont

IMAGES_DIR = Path.home() / ".openclaw" / "workspace" / "images"

def get_default_font(size=22, prefer_cjk=False):
    """获取默认字体，优先使用支持中文的字体"""
    if prefer_cjk:
        fonts = [
            "/System/Library/Fonts/Hiragino Sans GB.ttc",
            "/System/Library/Fonts/STHeiti Light.ttc",
            "/System/Library/Fonts/STHeiti Medium.ttc",
        ]
    else:
        fonts = [
            "/System/Library/Fonts/Helvetica.ttc",
            "/System/Library/Fonts/Arial.ttf",
            "/System/Library/Fonts/Hiragino Sans GB.ttc",
        ]
    
    for font_path in fonts:
        if os.path.exists(font_path):
            try:
                return ImageFont.truetype(font_path, size)
            except:
                continue
    return ImageFont.load_default()

def has_cjk(text):
    """判断文本是否包含 CJK 字符"""
    return any('\u4e00' <= c <= '\u9fff' for c in str(text))

def wrap_text_by_pixel(text, max_width, font, draw):
    """
    按像素宽度换行（参考千问的算法）
    返回换行后的文本列表
    """
    if not text:
        return [""]
    
    text = str(text).strip()
    if not text:
        return [""]
    
    lines = []
    current_line = []
    current_width = 0
    
    for char in text:
        # 计算单个字符的宽度
        bbox = draw.textbbox((0, 0), char, font=font)
        char_width = bbox[2] - bbox[0]
        
        if current_width + char_width > max_width and current_line:
            lines.append(''.join(current_line))
            current_line = [char]
            current_width = char_width
        else:
            current_line.append(char)
            current_width += char_width
    
    if current_line:
        lines.append(''.join(current_line))
    
    return lines if lines else [text]

def generate_table(
    data,
    title="数据表格",
    width=1080,
    header_color="#1E40AF",
    font_size=22,
    output_path=None,
    col_widths=None,
    padding=15,
):
    """生成自适应行高、按比例列宽的表格图片"""
    
    if not data or not isinstance(data, list):
        return {"success": False, "error": "数据为空"}
    
    num_cols = len(data[0])
    num_rows = len(data)
    
    # 获取字体
    font = get_default_font(size=font_size, prefer_cjk=True)
    title_font = get_default_font(size=font_size + 10, prefer_cjk=True)
    header_font = get_default_font(size=font_size, prefer_cjk=True)
    
    # 颜色配置
    header_text_color = (255, 255, 255)
    text_color = (31, 41, 55)
    border_color = (229, 231, 235)
    row_colors = [(255, 255, 255), (249, 250, 251)]
    
    # 计算列的实际像素宽度
    if not col_widths:
        col_widths = [1] * num_cols
    
    total_weight = sum(col_widths)
    usable_width = width - 80  # 左右各留 40px 边距
    pixel_widths = [int(w / total_weight * usable_width) for w in col_widths]
    
    # 行间距系数
    line_height = int(font_size * 1.4)
    
    # 创建一个足够高的临时画布
    temp_height = 2000
    img = Image.new('RGB', (width, temp_height), 'white')
    draw = ImageDraw.Draw(img)
    
    current_y = 40  # 起始Y坐标
    
    # 绘制标题（居中）
    bbox = draw.textbbox((0, 0), title, font=title_font)
    title_w = bbox[2] - bbox[0]
    title_x = (width - title_w) // 2
    draw.text((title_x, current_y), title, font=title_font, fill=text_color)
    current_y += 60
    
    # 绘制表头
    header_height = 50
    draw.rectangle([(40, current_y), (width - 40, current_y + header_height)], fill=header_color)
    
    # 表头文字（居中）
    x_offset = 40
    for i, text in enumerate(data[0]):
        bbox = draw.textbbox((0, 0), text, font=font)
        w, h = bbox[2] - bbox[0], bbox[3] - bbox[1]
        cx = x_offset + pixel_widths[i] / 2 - w / 2
        cy = current_y + header_height / 2 - h / 2
        draw.text((cx, cy), text, font=font, fill=header_text_color)
        x_offset += pixel_widths[i]
    
    current_y += header_height
    
    # 绘制数据行
    for row_idx, row in enumerate(data[1:]):
        # 预计算每一列需要几行文字
        max_lines_in_row = 1
        all_lines_data = []
        
        for i, text in enumerate(row):
            if i >= num_cols:
                continue
            # 使用 pixel_widths[i] - (padding * 2) 来计算可用宽度
            available_width = pixel_widths[i] - (padding * 2)
            if available_width < 20:
                available_width = 20
            lines = wrap_text_by_pixel(str(text), available_width, font, draw)
            all_lines_data.append(lines)
            max_lines_in_row = max(max_lines_in_row, len(lines))
        
        # 计算行高
        row_height = (padding * 2) + (max_lines_in_row * line_height)
        
        # 绘制背景
        bg_color = row_colors[row_idx % 2]
        draw.rectangle([(40, current_y), (width - 40, current_y + row_height)], fill=bg_color)
        
        # 绘制单元格内容
        x_offset = 40
        for i, lines in enumerate(all_lines_data):
            # 绘制右侧竖线
            if i < num_cols - 1:
                draw.line([
                    (x_offset + pixel_widths[i], current_y),
                    (x_offset + pixel_widths[i], current_y + row_height)
                ], fill=border_color, width=1)
            
            # 计算文字总高度和起始Y
            total_text_h = len(lines) * line_height
            text_start_y = current_y + padding + (row_height - (padding * 2) - total_text_h) / 2
            
            # 文字水平居中
            text_x = x_offset + pixel_widths[i] / 2
            
            for line_text in lines:
                bbox = draw.textbbox((0, 0), line_text, font=font)
                line_w = bbox[2] - bbox[0]
                text_x = x_offset + (pixel_widths[i] - line_w) / 2
                draw.text((text_x, text_start_y), line_text, font=font, fill=text_color)
                text_start_y += line_height
            
            x_offset += pixel_widths[i]
        
        # 绘制底部横线
        draw.line([
            (40, current_y + row_height),
            (width - 40, current_y + row_height)
        ], fill=border_color, width=1)
        
        current_y += row_height
    
    # 裁剪并保存
    final_img = img.crop((0, 0, width, current_y + 20))
    
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)
    
    if output_path is None:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"table_{timestamp}.jpg"
        output_path = IMAGES_DIR / filename
    
    # 保存时设置 DPI
    final_img.save(str(output_path), "PNG", dpi=(200, 200))
    
    return {
        "success": True,
        "image_path": str(output_path),
        "dimensions": [width, current_y + 20],
        "rows": num_rows,
        "cols": num_cols
    }


def send_to_feishu(image_path, user_id="ou_5c3a069d031b2ac966bf04bfa6b822e7"):
    """发送到飞书"""
    try:
        app_id = "cli_a933351a8a78dbd4"
        app_secret = "wHZAgSkWzwBZ8kmUp3SqbhJcEwB3u3Cb"
        
        token_resp = requests.post(
            "https://open.feishu.cn/open-apis/auth/v3/tenant_access_token/internal",
            json={"app_id": app_id, "app_secret": app_secret},
            timeout=10
        ).json()
        
        token = token_resp.get("tenant_access_token")
        if not token:
            return {"success": False, "error": "获取token失败"}
        
        with open(image_path, 'rb') as f:
            files = {'image': (os.path.basename(image_path), f, 'image/jpeg')}
            data = {'image_type': 'message'}
            headers = {'Authorization': f'Bearer {token}'}
            upload_resp = requests.post(
                "https://open.feishu.cn/open-apis/im/v1/images",
                headers=headers,
                files=files,
                data=data,
                timeout=30
            ).json()
        
        image_key = upload_resp.get("data", {}).get("image_key")
        if not image_key:
            return {"success": False, "error": "上传图片失败"}
        
        msg_resp = requests.post(
            "https://open.feishu.cn/open-apis/im/v1/messages?receive_id_type=open_id",
            headers=headers,
            json={
                "receive_id": user_id,
                "msg_type": "image",
                "content": json.dumps({"image_key": image_key})
            },
            timeout=10
        ).json()
        
        if msg_resp.get("code") == 0:
            return {"success": True, "message": "发送成功"}
        else:
            return {"success": False, "error": msg_resp.get("msg", "发送失败")}
            
    except Exception as e:
        return {"success": False, "error": str(e)}


if __name__ == "__main__":
    data = [
        ["排名", "项目", "简介", "语言", "新增Star"],
        ["#1", "Qwen", "阿里通义千问大模型", "Python", "12.5k"],
        ["#2", "LangChain", "这是一个非常长的项目简介，用来测试自动换行和行高自适应功能是否正常", "Python", "8.2k"],
        ["#3", "SD", "AI绘画", "Python", "5.1k"],
    ]
    result = generate_table(
        data=data,
        title="GitHub AI趋势榜",
        width=1200,
        font_size=20,
        header_color="#1E40AF",
        col_widths=[1, 2, 5, 1.5, 1.5],
        padding=20
    )
    print(result)