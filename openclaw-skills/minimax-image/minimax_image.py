#!/usr/bin/env python3
"""
MiniMax 文生图工具
"""
import os
import json
import requests
from pathlib import Path
from datetime import datetime

# 配置
API_URL = "https://api.minimaxi.com/v1/image_generation"
IMAGES_DIR = Path.home() / ".openclaw" / "workspace" / "images"

def get_api_key():
    """从配置文件获取API Key"""
    config_path = Path.home() / ".openclaw" / "config.json"
    if config_path.exists():
        with open(config_path, 'r') as f:
            config = json.load(f)
            return config.get("minimax", {}).get("api_key", "")
    return os.getenv("MINIMAX_API_KEY", "")


def generate_image(
    prompt: str,
    model: str = "image-01",
    aspect_ratio: str = "1:1",
    num_images: int = 1,
    width: int = None,
    height: int = None,
    style: str = None,
    save_local: bool = True
) -> dict:
    """
    调用 MiniMax API 生成图片
    
    参数:
        prompt: 图片描述（必填，≤1500字符）
        model: 模型名称，image-01 或 image-01-live
        aspect_ratio: 宽高比
        num_images: 生成数量（1-4）
        width: 宽度（仅image-01）
        height: 高度（仅image-01）
        style: 画风（仅image-01-live）
        save_local: 是否保存到本地
    
    返回:
        dict: {
            "success": bool,
            "image_urls": [str],  # 图片URL列表
            "local_paths": [str],  # 本地路径列表（如果save_local=True）
            "error": str  # 错误信息（如果失败）
        }
    """
    api_key = get_api_key()
    if not api_key:
        return {"success": False, "error": "未配置 MiniMax API Key，请在 ~/.openclaw/config.json 中添加 minimax.api_key"}
    
    # 构建请求
    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json"
    }
    
    data = {
        "model": model,
        "prompt": prompt[:1500],  # 限制长度
        "aspect_ratio": aspect_ratio,
        "num_images": min(max(1, num_images), 4)
    }
    
    if width and height and model == "image-01":
        data["width"] = width
        data["height"] = height
    
    if style and model == "image-01-live":
        data["style"] = style
    
    try:
        resp = requests.post(API_URL, headers=headers, json=data, timeout=120)
        result = resp.json()
        
        # 检查返回
        if result.get("base_resp", {}).get("status_code") != 0:
            return {
                "success": False,
                "error": result.get("base_resp", {}).get("status_msg", "未知错误")
            }
        
        # 获取图片URL
        image_urls = result.get("data", {}).get("image_urls", [])
        
        if not image_urls:
            return {"success": False, "error": "未获取到图片URL"}
        
        local_paths = []
        
        # 保存到本地
        if save_local:
            IMAGES_DIR.mkdir(parents=True, exist_ok=True)
            
            for i, url in enumerate(image_urls):
                try:
                    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                    filename = f"minimax_{timestamp}_{i+1}.jpg"
                    filepath = IMAGES_DIR / filename
                    
                    img_resp = requests.get(url, timeout=30)
                    filepath.write_bytes(img_resp.content)
                    local_paths.append(str(filepath))
                except Exception as e:
                    print(f"下载第{i+1}张图片失败: {e}")
        
        return {
            "success": True,
            "image_urls": image_urls,
            "local_paths": local_paths,
            "model": model
        }
        
    except Exception as e:
        return {"success": False, "error": str(e)}


def main():
    """命令行测试"""
    import argparse
    
    parser = argparse.ArgumentParser(description="MiniMax 文生图")
    parser.add_argument("prompt", help="图片描述")
    parser.add_argument("--model", default="image-01", choices=["image-01", "image-01-live"], help="模型")
    parser.add_argument("--ratio", "--aspect-ratio", default="1:1", dest="aspect_ratio", help="宽高比")
    parser.add_argument("-n", "--num", type=int, default=1, help="生成数量")
    parser.add_argument("--style", help="画风（仅image-01-live）")
    parser.add_argument("--no-save", action="store_true", help="不保存到本地")
    
    args = parser.parse_args()
    
    result = generate_image(
        prompt=args.prompt,
        model=args.model,
        aspect_ratio=args.aspect_ratio,
        num_images=args.num,
        style=args.style,
        save_local=not args.no_save
    )
    
    if result["success"]:
        print("✅ 生成成功!")
        print(f"图片URL: {result['image_urls']}")
        if result.get("local_paths"):
            print(f"本地路径: {result['local_paths']}")
    else:
        print(f"❌ 失败: {result['error']}")


if __name__ == "__main__":
    main()