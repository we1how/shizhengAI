#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
新闻联播文字版爬虫
用于获取cn.govopendata.com网站的新闻联播文字内容
"""

import requests
from bs4 import BeautifulSoup
import re
import json
from datetime import datetime, timedelta
import time
import os
from urllib.parse import urljoin


class NewsCrawler:
    def __init__(self, base_url="https://cn.govopendata.com/xinwenlianbo"):
        self.base_url = base_url
        self.session = requests.Session()
        # 设置请求头，模拟浏览器访问
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def get_date_url(self, date_str=None):
        """
        根据日期生成新闻联播URL
        """
        if date_str is None:
            # 默认获取当天的新闻
            date_str = datetime.now().strftime("%Y%m%d")
        
        # 验证日期格式
        if not re.match(r'^\d{8}$', date_str):
            raise ValueError("日期格式错误，应为YYYYMMDD格式")
        
        # 构建URL
        url = f"{self.base_url}/{date_str}/"
        return url
    
    def fetch_page(self, url):
        """
        获取网页内容
        """
        try:
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            response.encoding = 'utf-8'
            return response.text
        except requests.RequestException as e:
            print(f"获取页面失败: {e}")
            return None
    
    def parse_news_content(self, html_content):
        """
        解析新闻内容
        """
        if not html_content:
            return None
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 提取新闻标题（页面标题）
        page_title = soup.find('title')
        page_title_text = page_title.get_text().strip() if page_title else ""
        
        # 提取新闻日期
        date_match = re.search(r'(\d{4})年(\d{1,2})月(\d{1,2})日', page_title_text)
        if date_match:
            year, month, day = date_match.groups()
            news_date = f"{year}-{month.zfill(2)}-{day.zfill(2)}"
        else:
            # 从URL中提取日期
            url_match = re.search(r'/(\d{8})/', self.current_url)
            if url_match:
                date_str = url_match.group(1)
                news_date = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]}"
            else:
                news_date = datetime.now().strftime("%Y-%m-%d")
        
        # 查找新闻内容区域
        news_content = soup.find('main', class_='news-content')
        if not news_content:
            # 尝试其他可能的容器
            news_content = soup.find('div', class_=re.compile('content|article|news'))
        
        if not news_content:
            print("未找到新闻内容区域")
            return None
        
        # 提取所有新闻条目
        articles = news_content.find_all('article', class_='mb-4')
        if not articles:
            # 尝试其他可能的文章标签
            articles = news_content.find_all(['article', 'div'], class_=re.compile('article|news-item'))
        
        news_items = []
        
        for i, article in enumerate(articles):
            # 提取标题
            title_tag = article.find(['h2', 'h3', 'h4', 'h1'])
            if not title_tag:
                # 尝试查找包含标题的标签
                title_tag = article.find(class_=re.compile('title|headline'))
            
            title = title_tag.get_text().strip() if title_tag else f"新闻条目 {i+1}"
            
            # 提取内容
            content_parts = []
            
            # 查找段落
            paragraphs = article.find_all('p', class_='text-justify')
            if not paragraphs:
                paragraphs = article.find_all('p')
            
            for p in paragraphs:
                text = p.get_text().strip()
                if text:
                    content_parts.append(text)
            
            # 如果没有找到段落，尝试直接获取文本
            if not content_parts:
                text = article.get_text().strip()
                # 清理文本
                lines = [line.strip() for line in text.split('\n') if line.strip()]
                if lines:
                    # 第一行通常是标题，从第二行开始是内容
                    content_parts = lines[1:] if len(lines) > 1 else lines
            
            content = '\n'.join(content_parts)
            
            if content:
                news_items.append({
                    'id': i + 1,
                    'title': title,
                    'content': content,
                    'word_count': len(content)
                })
        
        result = {
            'date': news_date,
            'page_title': page_title_text,
            'total_news': len(news_items),
            'news_items': news_items
        }
        
        return result
    
    def crawl_news(self, date_str=None):
        """
        爬取指定日期的新闻联播
        """
        url = self.get_date_url(date_str)
        self.current_url = url
        
        print(f"正在获取 {url} 的新闻内容...")
        
        html_content = self.fetch_page(url)
        if not html_content:
            print("获取页面内容失败")
            return None
        
        result = self.parse_news_content(html_content)
        
        if result and result['news_items']:
            print(f"成功获取 {result['date']} 的新闻联播，共 {result['total_news']} 条新闻")
        else:
            print("未找到新闻内容")
        
        return result
    
    def save_to_file(self, result, filename=None):
        """
        将结果保存到文件
        """
        if not result:
            print("没有数据可保存")
            return False
        
        if filename is None:
            filename = f"news_lianbo_{result['date'].replace('-', '')}.json"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            print(f"结果已保存到 {filename}")
            return True
        except Exception as e:
            print(f"保存文件失败: {e}")
            return False
    
    def save_as_text(self, result, filename=None):
        """
        将结果保存为文本格式
        """
        if not result:
            print("没有数据可保存")
            return False
        
        if filename is None:
            filename = f"news_lianbo_{result['date'].replace('-', '')}.txt"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"新闻联播文字版\n")
                f.write(f"日期: {result['date']}\n")
                f.write(f"标题: {result['page_title']}\n")
                f.write(f"新闻总数: {result['total_news']}\n")
                f.write("=" * 80 + "\n\n")
                
                for item in result['news_items']:
                    f.write(f"{item['id']}. {item['title']}\n")
                    f.write("-" * 60 + "\n")
                    f.write(item['content'])
                    f.write("\n\n")
                    f.write("=" * 80 + "\n\n")
            
            print(f"文本格式结果已保存到 {filename}")
            return True
        except Exception as e:
            print(f"保存文本文件失败: {e}")
            return False


def main():
    """
    主函数 - 演示如何使用爬虫
    """
    crawler = NewsCrawler()
    
    # 获取今天的新闻
    print("=== 新闻联播爬虫演示 ===")
    
    # 测试获取指定日期的新闻（2025年11月9日）
    result = crawler.crawl_news("20251109")
    
    if result:
        # 保存为JSON格式
        crawler.save_to_file(result)
        
        # 保存为文本格式
        crawler.save_as_text(result)
        
        # 打印部分结果预览
        print("\n=== 新闻预览 ===")
        for i, item in enumerate(result['news_items'][:3]):  # 只显示前3条
            print(f"{i+1}. {item['title']}")
            print(f"   内容: {item['content'][:100]}...")
            print()
    
    # 也可以获取其他日期的新闻
    # result = crawler.crawl_news("20251108")  # 获取昨天的新闻


if __name__ == "__main__":
    main()