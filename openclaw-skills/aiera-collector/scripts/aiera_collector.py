#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
新智元AI资讯收集器
"""
import re
import json
import subprocess
import time
import random
from datetime import datetime, timedelta
from bs4 import BeautifulSoup


DEFAULT_URL = "https://aiera.com.cn/"

# 随机User-Agent池
USER_AGENTS = [
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) Safari/605.1.15',
    'Mozilla/5.0 (Windows NT 10.0; Win64; x64; rv:120.0) Gecko/20100101',
]


def fetch_page(url):
    """使用curl获取网页内容（绕过WAF）"""
    user_agent = random.choice(USER_AGENTS)
    time.sleep(random.uniform(1, 3))
    
    cmd = [
        'curl', '-s', '-L',
        '-A', user_agent,
        '-H', 'Accept: text/html,application/xhtml+xml',
        '-H', 'Accept-Language: zh-CN,zh;q=0.9',
        '-H', 'Referer: https://aiera.com.cn/',
        '--compressed',
        url
    ]
    
    result = subprocess.run(cmd, capture_output=True, text=True, timeout=30)
    return result.stdout


def parse_news_list(html):
    """解析新智元新闻列表"""
    soup = BeautifulSoup(html, 'html.parser')
    news_list = []
    
    articles = soup.find_all('article', class_='entry-card')
    
    for article in articles:
        try:
            # 标题
            title_elem = article.find('h2', class_='entry-title')
            if not title_elem:
                continue
            title = title_elem.get_text(strip=True)
            
            # 链接
            link = ''
            link_elem = title_elem.find('a', href=True)
            if link_elem:
                link = link_elem.get('href', '')
            
            # 时间
            time_elem = article.find('time', class_='ct-meta-element-date')
            time_str = ''
            if time_elem:
                datetime_str = time_elem.get('datetime', '')
                if datetime_str:
                    try:
                        dt = datetime.fromisoformat(datetime_str.replace('+08:00', ''))
                        time_str = get_time_ago(dt)
                    except:
                        pass
            
            if title and len(title) > 5:
                news_list.append({
                    'title': title,
                    'link': link,
                    'time_ago': time_str,
                    'source': '新智元'
                })
        except:
            continue
    
    return news_list


def get_time_ago(dt):
    """获取相对时间"""
    diff = datetime.now() - dt
    
    if diff < timedelta(hours=1):
        minutes = int(diff.total_seconds() / 60)
        return f"{minutes}分钟前"
    elif diff < timedelta(hours=24):
        hours = int(diff.total_seconds() / 3600)
        return f"{hours}小时前"
    else:
        days = diff.days
        return f"{days}天前"


def filter_recent_news(news_list, days=2):
    """过滤近N天的新闻"""
    now = datetime.now()
    cutoff = now - timedelta(days=days)
    
    filtered = []
    for news in news_list:
        time_ago = news.get('time_ago', '')
        
        hour_match = re.search(r'(\d+)\s*小时', time_ago)
        day_match = re.search(r'(\d+)\s*天', time_ago)
        
        is_recent = True
        if day_match:
            days_ago = int(day_match.group(1))
            is_recent = days_ago <= days
        elif hour_match:
            pass
        
        if is_recent:
            filtered.append(news)
    
    return filtered


def collect(url=None):
    """主收集函数"""
    if not url:
        url = DEFAULT_URL
    
    print(f"📥 抓取新智元AI资讯: {url}")
    
    html = fetch_page(url)
    news_list = parse_news_list(html)
    
    # 过滤近期新闻
    recent_news = filter_recent_news(news_list, days=2)
    
    return recent_news


def main():
    import sys
    
    url = sys.argv[1] if len(sys.argv) > 1 else DEFAULT_URL
    result = collect(url)
    
    # 输出JSON
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
