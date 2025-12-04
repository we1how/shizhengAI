#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
新闻联播文字版爬虫
专门用于爬取cn.govopendata.com网站的新闻联播内容
"""

import json
import re
from datetime import datetime
from .base_crawler import BaseCrawler


class XinwenLianboCrawler(BaseCrawler):
    """新闻联播爬虫"""
    
    def __init__(self):
        """初始化新闻联播爬虫"""
        super().__init__(base_url="https://cn.govopendata.com/xinwenlianbo")
    
    def build_url(self, date_str=None):
        """
        构建新闻联播URL
        
        Args:
            date_str: 日期字符串，格式为YYYYMMDD
            
        Returns:
            str: 完整的URL
        """
        if date_str is None:
            date_str = datetime.now().strftime("%Y%m%d")
        
        # 验证日期格式
        if not re.match(r'^\d{8}$', date_str):
            raise ValueError("日期格式错误，应为YYYYMMDD格式")
        
        return f"{self.base_url}/{date_str}/"
    
    def parse_news_from_jsonld(self, html_content):
        """
        从JSON-LD结构化数据中提取新闻内容
        
        Args:
            html_content: HTML内容
            
        Returns:
            list: 新闻条目列表
        """
        soup = self.parse_html(html_content)
        if not soup:
            return []
        
        # 查找JSON-LD结构化数据
        script_tags = soup.find_all('script', type='application/ld+json')
        news_items = []
        
        for script in script_tags:
            try:
                data = json.loads(script.string)
                if isinstance(data, dict) and 'articleBody' in data:
                    # 找到新闻内容
                    article_body = data['articleBody']
                    
                    # 按"|"分割新闻条目
                    items = article_body.split('|')
                    
                    for i, item in enumerate(items):
                        item = item.strip()
                        if item:
                            # 提取标题和内容
                            lines = item.split('\n')
                            title = ""
                            content_lines = []
                            
                            for line in lines:
                                line = line.strip()
                                if line:
                                    # 第一行非空行作为标题
                                    if not title and line:
                                        title = line
                                    else:
                                        content_lines.append(line)
                            
                            content = '\n'.join(content_lines)
                            
                            if title and content:
                                news_items.append({
                                    'id': i + 1,
                                    'title': title,
                                    'content': content,
                                    'word_count': len(content)
                                })
                    
                    break  # 找到第一个有效的JSON-LD数据就退出
                    
            except (json.JSONDecodeError, AttributeError):
                continue
        
        return news_items
    
    def parse_news_from_html(self, html_content):
        """
        从HTML结构中提取新闻内容（备用方法）
        
        Args:
            html_content: HTML内容
            
        Returns:
            list: 新闻条目列表
        """
        soup = self.parse_html(html_content)
        if not soup:
            return []
        
        # 查找新闻内容区域
        news_content = soup.find('main', class_='news-content')
        if not news_content:
            return []
        
        # 查找所有article标签
        articles = news_content.find_all('article', class_='mb-4')
        news_items = []
        
        for i, article in enumerate(articles):
            # 提取标题
            title_tag = article.find('h2', class_='h4')
            title = title_tag.get_text().strip() if title_tag else f"新闻条目 {i+1}"
            
            # 提取内容
            content_parts = []
            paragraphs = article.find_all('p', class_='text-justify')
            
            for p in paragraphs:
                text = p.get_text().strip()
                if text:
                    content_parts.append(text)
            
            content = '\n'.join(content_parts)
            
            if content:
                news_items.append({
                    'id': i + 1,
                    'title': title,
                    'content': content,
                    'word_count': len(content)
                })
        
        return news_items
    
    def extract_date_from_title(self, title):
        """
        从页面标题提取日期
        
        Args:
            title: 页面标题
            
        Returns:
            str: 日期字符串，格式为YYYY-MM-DD
        """
        if not title:
            return None
        
        # 匹配中文日期格式
        date_match = re.search(r'(\d{4})年(\d{1,2})月(\d{1,2})日', title)
        if date_match:
            year, month, day = date_match.groups()
            return f"{year}-{month.zfill(2)}-{day.zfill(2)}"
        
        return None
    
    def crawl(self, date_str=None):
        """
        爬取指定日期的新闻联播
        
        Args:
            date_str: 日期字符串，格式为YYYYMMDD
            
        Returns:
            dict: 爬取结果
        """
        # 构建URL
        url = self.build_url(date_str)
        
        # 获取页面内容
        html_content = self.get_page(url)
        if not html_content:
            return None
        
        # 解析HTML
        soup = self.parse_html(html_content)
        
        # 提取页面标题
        page_title = soup.find('title')
        page_title_text = page_title.get_text().strip() if page_title else ""
        
        # 提取日期
        news_date = self.extract_date_from_title(page_title_text)
        if not news_date:
            # 从URL中提取日期
            news_date = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]}"
        
        # 尝试从JSON-LD提取新闻
        news_items = self.parse_news_from_jsonld(html_content)
        
        # 如果JSON-LD提取失败，尝试HTML提取
        if not news_items:
            news_items = self.parse_news_from_html(html_content)
        
        result = {
            'date': news_date,
            'url': url,
            'page_title': page_title_text,
            'total_news': len(news_items),
            'news_items': news_items
        }
        
        return result