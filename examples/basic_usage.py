#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
新闻联播爬虫使用示例
展示如何使用爬虫获取新闻联播内容
"""

import sys
import os

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from crawler.xinwenlianbo_crawler import XinwenLianboCrawler
from utils.file_handler import FileHandler


def example_basic_usage():
    """基础使用示例"""
    print("=== 基础使用示例 ===")
    
    # 创建爬虫实例
    crawler = XinwenLianboCrawler()
    
    try:
        # 爬取指定日期的新闻
        date_to_crawl = "20251109"
        print(f"正在爬取 {date_to_crawl} 的新闻联播...")
        
        result = crawler.crawl(date_to_crawl)
        
        if result:
            print(f"成功获取 {result['date']} 的新闻联播")
            print(f"新闻总数: {result['total_news']}")
            print(f"页面标题: {result['page_title']}")
            
            # 显示前3条新闻
            print("\n=== 新闻预览 ===")
            for i, item in enumerate(result['news_items'][:3]):
                print(f"{item['id']}. {item['title']}")
                print(f"   字数: {item['word_count']}")
                print(f"   内容预览: {item['content'][:100]}...")
                print()
            
            # 保存结果
            FileHandler.save_to_json(result, directory="data/raw")
            FileHandler.save_to_text(result, directory="data/raw")
            
        else:
            print("爬取失败")
    
    finally:
        # 关闭爬虫
        crawler.close()


def example_custom_date():
    """自定义日期示例"""
    print("\n=== 自定义日期示例 ===")
    
    crawler = XinwenLianboCrawler()
    
    try:
        # 爬取多个日期的新闻
        dates = ["20251108", "20251107", "20251106"]
        
        for date in dates:
            print(f"\n正在爬取 {date} 的新闻联播...")
            result = crawler.crawl(date)
            
            if result:
                print(f"✓ 成功获取 {result['total_news']} 条新闻")
                # 保存到不同目录
                FileHandler.save_to_json(result, directory="data/processed")
            else:
                print(f"✗ 爬取 {date} 失败")
                
    finally:
        crawler.close()


def example_error_handling():
    """错误处理示例"""
    print("\n=== 错误处理示例 ===")
    
    crawler = XinwenLianboCrawler()
    
    try:
        # 测试错误的日期格式
        print("测试错误的日期格式...")
        try:
            result = crawler.crawl("2025-11-09")  # 错误的日期格式
        except ValueError as e:
            print(f"捕获到预期的错误: {e}")
        
        # 测试网络错误
        print("\n测试网络错误处理...")
        # 这里可以模拟网络错误的情况
        
    finally:
        crawler.close()


def example_data_analysis():
    """数据分析示例"""
    print("\n=== 数据分析示例 ===")
    
    crawler = XinwenLianboCrawler()
    
    try:
        # 爬取数据
        result = crawler.crawl("20251109")
        
        if result:
            # 基本统计
            total_news = result['total_news']
            total_words = sum(item['word_count'] for item in result['news_items'])
            avg_words = total_words / total_news if total_news > 0 else 0
            
            print(f"新闻总数: {total_news}")
            print(f"总字数: {total_words}")
            print(f"平均字数: {avg_words:.1f}")
            
            # 按字数排序
            sorted_news = sorted(result['news_items'], 
                               key=lambda x: x['word_count'], 
                               reverse=True)
            
            print("\n=== 字数最多的新闻 ===")
            for i, item in enumerate(sorted_news[:3]):
                print(f"{i+1}. {item['title']} ({item['word_count']}字)")
            
    finally:
        crawler.close()


if __name__ == "__main__":
    # 运行示例
    example_basic_usage()
    example_custom_date()
    example_error_handling()
    example_data_analysis()
    
    print("\n=== 所有示例执行完成 ===")
    print("查看 data/raw 和 data/processed 目录获取爬取结果")