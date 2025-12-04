#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
简单新闻联播爬虫
专门针对cn.govopendata.com网站的新闻联播文字版
"""

import requests
from bs4 import BeautifulSoup
import re
import json
import os


def crawl_xinwenlianbo(date="20251109"):
    """
    爬取指定日期的新闻联播文字版
    
    Args:
        date: 日期字符串，格式为YYYYMMDD，例如20251109
    
    Returns:
        dict: 包含新闻数据的字典
    """
    
    # 构建URL
    url = f"https://cn.govopendata.com/xinwenlianbo/{date}/"
    
    print(f"正在获取 {url} 的新闻内容...")
    
    # 设置请求头
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
        'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
    }
    
    try:
        # 发送请求
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status()
        response.encoding = 'utf-8'
        
        # 解析HTML
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # 提取页面标题
        page_title = soup.find('title')
        page_title_text = page_title.get_text().strip() if page_title else ""
        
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
                    
            except json.JSONDecodeError:
                continue
        
        # 如果没有找到JSON-LD数据，尝试从HTML结构中提取
        if not news_items:
            # 查找新闻内容区域
            news_content = soup.find('main', class_='news-content')
            if news_content:
                # 查找所有article标签
                articles = news_content.find_all('article', class_='mb-4')
                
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
        
        # 构建结果
        result = {
            'date': f"{date[:4]}-{date[4:6]}-{date[6:8]}",
            'url': url,
            'page_title': page_title_text,
            'total_news': len(news_items),
            'news_items': news_items
        }
        
        print(f"成功获取 {result['date']} 的新闻联播，共 {result['total_news']} 条新闻")
        return result
        
    except requests.RequestException as e:
        print(f"网络请求失败: {e}")
        return None
    except Exception as e:
        print(f"解析失败: {e}")
        return None


def save_result(result, format_type="both"):
    """
    保存爬取结果
    
    Args:
        result: 爬取结果
        format_type: 保存格式，"json"、"text" 或 "both"
    """
    if not result:
        print("没有数据可保存")
        return
    
    date_str = result['date'].replace('-', '')
    
    if format_type in ["json", "both"]:
        # 保存为JSON格式
        json_filename = f"news_lianbo_{date_str}.json"
        try:
            with open(json_filename, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            print(f"JSON格式结果已保存到 {json_filename}")
        except Exception as e:
            print(f"保存JSON文件失败: {e}")
    
    if format_type in ["text", "both"]:
        # 保存为文本格式
        txt_filename = f"news_lianbo_{date_str}.txt"
        try:
            with open(txt_filename, 'w', encoding='utf-8') as f:
                f.write(f"新闻联播文字版\n")
                f.write(f"日期: {result['date']}\n")
                f.write(f"标题: {result['page_title']}\n")
                f.write(f"新闻总数: {result['total_news']}\n")
                f.write(f"URL: {result['url']}\n")
                f.write("=" * 80 + "\n\n")
                
                for item in result['news_items']:
                    f.write(f"{item['id']}. {item['title']}\n")
                    f.write("-" * 60 + "\n")
                    f.write(item['content'])
                    f.write("\n\n")
                    f.write("=" * 80 + "\n\n")
            
            print(f"文本格式结果已保存到 {txt_filename}")
        except Exception as e:
            print(f"保存文本文件失败: {e}")


def main():
    """
    主函数
    """
    print("=== 新闻联播文字版爬虫 ===")
    
    # 爬取指定日期的新闻（2025年11月9日）
    date_to_crawl = "20251109"
    
    result = crawl_xinwenlianbo(date_to_crawl)
    
    if result:
        # 保存结果
        save_result(result, "both")
        
        # 显示预览
        print("\n=== 新闻预览 ===")
        for i, item in enumerate(result['news_items'][:5]):  # 显示前5条
            print(f"{item['id']}. {item['title']}")
            print(f"   字数: {item['word_count']}")
            print(f"   内容预览: {item['content'][:100]}...")
            print()
    else:
        print("爬取失败")


if __name__ == "__main__":
    main()