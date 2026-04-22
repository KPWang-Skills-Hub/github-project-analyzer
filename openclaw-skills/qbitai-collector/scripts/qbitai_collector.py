#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
量子位AI资讯收集器
- 只抓列表页，不进详情页（约5-8秒）
- 只保留作者为"量子位"的新闻
- 输出格式与InfoQ、虎嗅保持统一
"""
import re
import json
import time
import random
from datetime import datetime, timedelta
from bs4 import BeautifulSoup
from playwright.sync_api import sync_playwright


DEFAULT_URL = "https://www.qbitai.com/category/%E8%B5%84%E8%AE%AF"


def fetch_page(url):
    """使用Playwright获取页面"""
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page()
        # 随机UA
        user_agents = [
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
            'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/17.0 Safari/605.1.15',
        ]
        page.set_extra_http_headers({
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Referer': 'https://www.qbitai.com/',
        })
        page.goto(url, timeout=60000)
        # 随机延时
        time.sleep(random.uniform(1, 2))
        html = page.content()
        browser.close()
    return html


def parse_news_list(html):
    """解析新闻列表，只保留作者为"量子位"的条目"""
    soup = BeautifulSoup(html, 'html.parser')
    text_boxes = soup.select('.text_box')

    news_list = []
    for box in text_boxes:
        # 标题 + 链接
        title_elem = box.select_one('h4 a')
        if not title_elem:
            continue
        title = title_elem.get_text(strip=True)
        link = title_elem.get('href', '')
        if not title or not link:
            continue

        # 作者
        author_elem = box.select_one('.author a')
        author = author_elem.get_text(strip=True) if author_elem else ''

        # ★ 过滤：只保留作者为"量子位"的新闻
        if author != '量子位':
            continue

        # 摘要：h4之后、.info之前的第一个非空p
        desc = ''
        h4_parent = title_elem.find_parent('h4')
        if h4_parent:
            for sibling in h4_parent.find_next_siblings():
                if sibling.name == 'div' and 'info' in sibling.get('class', []):
                    break
                if sibling.name == 'p':
                    t = sibling.get_text(strip=True)
                    if t:
                        desc = t
                        break

        # 时间
        time_elem = box.select_one('.time')
        time_ago = time_elem.get_text(strip=True) if time_elem else ''

        news_list.append({
            'title': title,
            'desc': desc,
            'link': link,
            'time_ago': time_ago,
            'source': '量子位'
        })

    return news_list


def filter_recent_news(news_list, days=2):
    """过滤近N天的新闻"""
    now = datetime.now()
    cutoff = now - timedelta(days=days)

    filtered = []
    for news in news_list:
        time_str = news.get('time_ago', '')

        hour_match = re.search(r'(\d+)\s*小时', time_str)
        day_match = re.search(r'(\d+)\s*天', time_str)

        if hour_match:
            hours = int(hour_match.group(1))
            news_time = now - timedelta(hours=hours)
        elif day_match:
            days_ago = int(day_match.group(1))
            news_time = now - timedelta(days=days_ago)
        else:
            # 无时间默认为近期（如"前天 22:26"格式）
            news_time = now

        if news_time >= cutoff:
            filtered.append(news)

    return filtered


def collect(url=None):
    """主收集函数"""
    if not url:
        url = DEFAULT_URL

    print(f"📥 抓取量子位AI资讯: {url}")

    html = fetch_page(url)
    news_list = parse_news_list(html)
    recent_news = filter_recent_news(news_list, days=2)

    # 标准化输出（与InfoQ、虎嗅格式统一）
    result = []
    for news in recent_news:
        result.append({
            'title': news.get('title', ''),
            'desc': news.get('desc', ''),
            'link': news.get('link', ''),
            'time_ago': news.get('time_ago', ''),
            'source': '量子位'
        })

    return result


def main():
    import sys

    url = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_URL
    result = collect(url)

    # 输出JSON
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
