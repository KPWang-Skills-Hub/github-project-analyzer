"""
LLM 摘要拦截器 - 批量并行版本
使用大模型为每条新闻生成摘要
"""
import json
import sys
import time
import threading
from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import List
from pathlib import Path

# 添加路径
sys.path.insert(0, str(Path(__file__).parent.parent))

from interceptors.base import Interceptor, InterceptorResult, register_interceptor
from sources.base import NewsItem
from interceptors.logger import log_interceptor


# MiniMax API 配置
MINI_MAX_API_KEY = "sk-cp-wTF01lPxZSg5kglem92SZUPwYthfQoAwvNa74N8ZySxN4TxPD0gnlNRt-eAMjtng41w-AL1D59j2W9IbpBMVrJH0xHRw-XG0PYU3fXnAbqjjvnkNcQoSSGY"
MINI_MAX_BASE_URL = "https://api.minimax.chat/v1"


# 信号量：控制同时请求数（避免限流）
_sem = threading.Semaphore(2)  # 限制并发数，避免内存爆炸


@register_interceptor
class LlmSummaryInterceptor(Interceptor):
    """LLM 摘要拦截器 - 批量并行"""
    
    name = "llm_summary"
    description = "使用大模型生成100-300字摘要"
    
    def process(self, data: List[NewsItem], **kwargs) -> InterceptorResult:
        """为每条新闻生成摘要（并行版本）"""
        
        log_interceptor("llm_summary", "INPUT", data)
        
        if not data:
            return InterceptorResult(success=True, data=[], message="无数据")
        
        print(f"   🤖 LLM摘要生成中 ({len(data)}条，并行模式)...")
        
        # 获取配置：需要抓取正文的数据源
        fetch_content_sources = kwargs.get('fetch_content_sources', [])
        
        # 第一步：只对指定数据源并行抓取正文
        if fetch_content_sources:
            items_to_fetch = [item for item in data if item.source in fetch_content_sources and not item.content and item.link]
            if items_to_fetch:
                print(f"   📥 抓取正文 ({len(items_to_fetch)}条: {', '.join(fetch_content_sources)})...")
                with ThreadPoolExecutor(max_workers=3) as pool:
                    fetch_futures = {
                        pool.submit(self._fetch_content_safe, item): item
                        for item in items_to_fetch
                    }
                    for future in as_completed(fetch_futures):
                        item = fetch_futures[future]
                        try:
                            content = future.result()
                            if content:
                                item.content = content
                        except Exception as e:
                            pass
        else:
            print(f"   📥 跳过正文抓取（无配置需要抓取的数据源）")
        
        # 第二步：并行生成摘要（限制并发数）
        print(f"   ✍️  并行生成摘要...")
        success_count = 0
        completed = 0
        
        def process_one(item: NewsItem) -> tuple:
            _sem.acquire()
            try:
                if item.content:
                    summary = self._generate_summary(item.title, item.content)
                    return (item, summary, True)
                return (item, "", False)
            finally:
                _sem.release()
        
        with ThreadPoolExecutor(max_workers=2) as pool:
            futures = {pool.submit(process_one, item): item for item in data}
            for future in as_completed(futures):
                item, summary, ok = future.result()
                if ok and summary:
                    item.summary = summary
                    success_count += 1
                completed += 1
                if completed % 10 == 0:
                    print(f"      进度: {completed}/{len(data)}")
        
        print(f"   ✅ LLM摘要: 成功{success_count}/{len(data)}条")
        log_interceptor("llm_summary", "OUTPUT", data, f"成功{success_count}条")
        
        return InterceptorResult(
            success=True,
            data=data,
            message=f"生成{success_count}条摘要"
        )
    
    def _fetch_content_safe(self, item: NewsItem) -> str:
        """抓取正文：优先用 desc，避免详情页被抓（被验证码拦截）"""
        # 优先用已有的 desc（列表页摘要），避免详情页被验证码拦截
        if item.desc:
            return item.desc
        try:
            return self._fetch_content(item.link)
        except Exception:
            return ""
    
    def _fetch_content(self, url: str, timeout: int = 20) -> str:
        """抓取网页正文（使用 Playwright 绕过 WAF）"""
        try:
            from playwright.sync_api import sync_playwright
            
            with sync_playwright() as p:
                browser = p.chromium.launch(headless=True)
                page = browser.new_page()
                page.goto(url, wait_until='networkidle', timeout=timeout * 1000)
                
                page.wait_for_selector('.content-list', timeout=8000)
                
                content_elem = page.query_selector('.content-list')
                if content_elem:
                    items = content_elem.query_selector_all('.content-list__item')
                    texts = []
                    for item in items:
                        title_elem = item.query_selector('.content-list__item__header .title')
                        content_elem = item.query_selector('.content-list__item__header .content')
                        if title_elem:
                            texts.append(title_elem.inner_text())
                        if content_elem:
                            texts.append(content_elem.inner_text())
                    
                    content = '\n'.join(texts)
                    browser.close()
                    return content[:5000] if content else ""
                
                browser.close()
                return ""
                
        except Exception as e:
            print(f"   ⚠️ Playwright 抓取失败: {url} - {e}")
            return ""
    
    def _generate_summary(self, title: str, content: str, max_retries: int = 3) -> str:
        """调用 LLM 生成摘要"""
        import urllib.request
        
        prompt = f"""根据以下新闻内容，生成一段100-300字的摘要，要求说清楚新闻的核心内容。

## 标题
{title}

## 内容
{content[:2000]}

直接输出摘要，不要其它文字。"""

        payload = {
            "model": "MiniMax-M2.5",
            "messages": [{"role": "user", "content": prompt}],
            "max_tokens": 2000
        }
        
        for attempt in range(max_retries):
            try:
                data = json.dumps(payload).encode('utf-8')
                req = urllib.request.Request(
                    f"{MINI_MAX_BASE_URL}/text/chatcompletion_v2",
                    data=data,
                    headers={
                        'Content-Type': 'application/json',
                        'Authorization': f'Bearer {MINI_MAX_API_KEY}'
                    }
                )
                
                with urllib.request.urlopen(req, timeout=30) as resp:
                    result = json.loads(resp.read().decode('utf-8'))
                    if 'choices' in result and result['choices']:
                        summary = result['choices'][0]['message']['content'].strip()
                        summary = summary.replace('```', '').strip()
                        return summary[:300]
                        
            except Exception as e:
                if attempt < max_retries - 1:
                    time.sleep(1)
        
        return ""
