#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
InfoQ AI资讯收集器
"""
import re
import json
import requests
from datetime import datetime, timedelta
from bs4 import BeautifulSoup


DEFAULT_URL = "https://www.infoq.cn/aibriefs"

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}


def fetch_page(url):
    """获取网页内容"""
    resp = requests.get(url, headers=HEADERS, timeout=30)
    resp.encoding = 'utf-8'
    return resp.text


def parse_news(html):
    """解析InfoQ新闻列表"""
    soup = BeautifulSoup(html, 'html.parser')
    news_list = []
    
    items = soup.find_all('div', string=lambda t: t and ('小时前' in t or '天前' in t))
    
    for item in items:
        parent = item.parent
        grandparent = parent.parent if parent else None
        
        if not grandparent:
            continue
        
        # 尝试从父级获取链接
        link = ''
        link_elem = grandparent.find_parent('a') or grandparent.find('a', href=True)
        if link_elem and hasattr(link_elem, 'get'):
            href = link_elem.get('href', '')
            if href and '/article/' in href:
                link = 'https://www.infoq.cn' + href if href.startswith('/') else href
        
        gp_text = grandparent.get_text(strip=True)
        
        time_match = re.search(r'(\d+\s*小时前|\d+\s*天前)', gp_text)
        if not time_match:
            continue
        
        time_pos = time_match.start()
        time_end = time_match.end()
        time_str = time_match.group(1)
        title = gp_text[:time_pos].strip()
        
        title = re.sub(r'[\s]+', ' ', title).strip()
        
        content_after_time = gp_text[time_end:]
        next_time_match = re.search(r'\d+\s*小时前|\d+\s*天前', content_after_time)
        if next_time_match:
            desc = content_after_time[:next_time_match.start()]
        else:
            desc = content_after_time[:300]
        
        desc = re.sub(r'[\s]+', ' ', desc)
        desc = desc.replace('', '').replace('', '').replace('', '').replace('', '').strip()
        
        if len(title) > 8 and len(title) < 80:
            news_list.append({
                'title': title[:80],
                'desc': desc[:250],
                'link': link,
                'time_ago': time_str,
                'source': 'InfoQ'
            })
    
    # 去重
    seen = set()
    unique = []
    for n in news_list:
        key = n['title'][:15]
        if key not in seen:
            seen.add(key)
            unique.append(n)
    
    return unique


def filter_recent_news(news_list, days=2):
    """过滤近N天的新闻"""
    now = datetime.now()
    cutoff = now - timedelta(days=days)
    
    filtered = []
    for news in news_list:
        time_str = news.get('time_ago', '')
        
        hour_match = re.search(r'(\d+)\s*小时前', time_str)
        day_match = re.search(r'(\d+)\s*天前', time_str)
        
        if hour_match:
            hours = int(hour_match.group(1))
            news_time = now - timedelta(hours=hours)
        elif day_match:
            days_ago = int(day_match.group(1))
            news_time = now - timedelta(days=days_ago)
        else:
            news_time = now
        
        if news_time >= cutoff:
            filtered.append(news)
    
    return filtered


def collect(url=None):
    """主收集函数"""
    if not url:
        url = DEFAULT_URL
    
    print(f"📥 抓取InfoQ AI资讯: {url}")
    
    html = fetch_page(url)
    news_list = parse_news(html)
    
    # 过滤近期新闻
    recent_news = filter_recent_news(news_list, days=2)
    
    # 标准化输出
    result = []
    for news in recent_news:
        result.append({
            'title': news.get('title', ''),
            'desc': news.get('desc', ''),
            'link': news.get('link', ''),
            'time_ago': news.get('time_ago', ''),
            'source': 'InfoQ'
        })
    
    return result


def main():
    import sys
    
    url = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_URL
    result = collect(url)
    
    # 输出JSON
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()