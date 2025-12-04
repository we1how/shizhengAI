#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
主程序 - 时政AI内容生产系统
整合新闻联播和今日谈爬虫，提供统一的用户界面
"""

import os
import sys
import json
from datetime import datetime

# 添加src目录到Python路径
sys.path.append(os.path.join(os.path.dirname(__file__), 'src'))

from crawler.xinwenlianbo_crawler import XinwenLianboCrawler
from crawler.jinritan_crawler import JinritanCrawler
from utils.file_handler import FileHandler


def save_data(data, prefix="data"):
    """保存数据到文件"""
    if not data:
        print("没有数据可保存")
        return False
    
    # 确保数据目录存在
    data_dir = os.path.join(os.path.dirname(__file__), 'data', 'raw')
    os.makedirs(data_dir, exist_ok=True)
    
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    
    # 保存为JSON
    json_filename = f"{prefix}_{timestamp}.json"
    json_path = os.path.join(data_dir, json_filename)
    
    try:
        with open(json_path, 'w', encoding='utf-8') as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        print(f"数据已保存到: {json_path}")
        return True
    except Exception as e:
        print(f"保存数据失败: {e}")
        return False


def display_main_menu():
    """显示主菜单"""
    print("\n" + "="*60)
    print("           时政AI内容生产系统")
    print("="*60)
    print("1. 新闻联播爬虫")
    print("2. 今日谈文章爬虫")
    print("3. 数据分析与处理")
    print("4. 退出系统")
    print("="*60)


def news_crawler_menu():
    """新闻联播爬虫菜单"""
    crawler = XinwenLianboCrawler()
    
    while True:
        print("\n" + "-"*40)
        print("新闻联播爬虫功能:")
        print("1. 获取指定日期新闻")
        print("2. 获取最新新闻")
        print("3. 返回主菜单")
        print("-"*40)
        
        choice = input("请选择功能 (1-3): ").strip()
        
        if choice == '1':
            date_str = input("请输入日期 (格式: YYYYMMDD，如: 20251109): ").strip()
            if not date_str:
                print("日期不能为空")
                continue
                
            result = crawler.crawl_news(date_str)
            if result:
                crawler.save_to_file(result)
                crawler.save_as_text(result)
                
        elif choice == '2':
            result = crawler.crawl_news()
            if result:
                crawler.save_to_file(result)
                crawler.save_as_text(result)
                
        elif choice == '3':
            break
        else:
            print("无效选择，请重新输入")


def jinritan_menu():
    """今日谈爬虫菜单"""
    crawler = JinritanCrawler()
    
    while True:
        print("\n" + "-"*40)
        print("今日谈爬虫功能:")
        print("1. 获取最新文章")
        print("2. 搜索指定关键词")
        print("3. 获取当天文章")
        print("4. 返回主菜单")
        print("-"*40)
        
        choice = input("请选择功能 (1-4): ").strip()
        
        if choice == '1':
            articles = crawler.get_latest_articles()
            if articles:
                save_data(articles, "jinritan_latest")
                print(f"成功获取 {len(articles)} 篇文章")
                
        elif choice == '2':
            keyword = input("请输入搜索关键词: ").strip()
            if not keyword:
                print("关键词不能为空")
                continue
                
            articles = crawler.search_articles(keyword)
            if articles:
                save_data(articles, f"jinritan_search_{keyword}")
                print(f"搜索到 {len(articles)} 篇相关文章")
                
        elif choice == '3':
            jinritan_today()
            
        elif choice == '4':
            break
        else:
            print("无效选择，请重新输入")


def jinritan_today():
    """获取当天的今日谈文章"""
    crawler = JinritanCrawler()
    
    while True:
        print("\n" + "-"*40)
        print("获取当天文章选项:")
        print("1. 从已爬取的数据文件中筛选")
        print("2. 重新爬取并筛选当天文章")
        print("3. 高级选项（指定日期字段）")
        print("4. 返回上级菜单")
        print("-"*40)
        
        choice = input("请选择获取方式 (1-4): ").strip()
        
        if choice == '1':
            # 从文件筛选
            articles = crawler.get_today_articles(data_source="file")
            if articles:
                save_data(articles, "jinritan_today_articles")
                print(f"\n从文件中找到 {len(articles)} 篇当天爬取的文章")
                print("\n当天文章列表:")
                for i, article in enumerate(articles, 1):
                    print(f"{i}. {article['title']}")
                    print(f"   发布时间: {article.get('publish_date', '未知')}")
                    print(f"   爬取时间: {article.get('crawl_time', '未知')}")
            else:
                print("\n未找到当天爬取的文章")
                
        elif choice == '2':
            # 重新爬取并筛选
            articles = crawler.get_today_articles(data_source="crawl")
            if articles:
                save_data(articles, "jinritan_today_articles")
                print(f"\n重新爬取并筛选到 {len(articles)} 篇当天文章")
            else:
                print("\n未找到当天的新文章")
                
        elif choice == '3':
            # 高级选项
            print("\n高级选项:")
            print("可选日期字段: crawl_time (爬取时间), publish_date (发布时间)")
            date_field = input("请选择日期字段 (默认: crawl_time): ").strip()
            if not date_field:
                date_field = "crawl_time"
            
            target_date = input("请输入目标日期 (YYYY-MM-DD，留空使用当天): ").strip()
            
            articles = crawler.get_articles_by_date(
                target_date=target_date if target_date else None,
                date_field=date_field,
                data_source="file"
            )
            
            if articles:
                save_data(articles, "jinritan_custom_date_articles")
                print(f"\n找到 {len(articles)} 篇符合条件的文章")
            else:
                print("\n未找到符合条件的文章")
                
        elif choice == '4':
            break
        else:
            print("\n无效选择，请重新输入")


def data_analysis_menu():
    """数据分析菜单"""
    file_handler = FileHandler()
    
    while True:
        print("\n" + "-"*40)
        print("数据分析功能:")
        print("1. 分析数据文件")
        print("2. 生成统计报告")
        print("3. 关键词提取")
        print("4. 返回主菜单")
        print("-"*40)
        
        choice = input("请选择功能 (1-4): ").strip()
        
        if choice == '1':
            data_dir = os.path.join(os.path.dirname(__file__), 'data', 'raw')
            print("数据分析功能开发中...")
                
        elif choice == '2':
            print("统计报告功能开发中...")
            
        elif choice == '3':
            print("关键词提取功能开发中...")
            
        elif choice == '4':
            break
        else:
            print("无效选择，请重新输入")


def main():
    """主函数"""
    print("欢迎使用时政AI内容生产系统!")
    
    while True:
        display_main_menu()
        choice = input("请选择功能 (1-4): ").strip()
        
        if choice == '1':
            news_crawler_menu()
        elif choice == '2':
            jinritan_menu()
        elif choice == '3':
            data_analysis_menu()
        elif choice == '4':
            print("感谢使用，再见!")
            break
        else:
            print("无效选择，请重新输入")


if __name__ == "__main__":
    main()