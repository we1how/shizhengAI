"""
今日谈爬虫使用示例
"""
import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from crawler.jinritan_crawler import JinritanCrawler
from utils.file_handler import FileHandler


def demo_basic_usage():
    """基本使用示例"""
    print("=== 今日谈爬虫基本使用示例 ===")
    
    # 创建爬虫实例
    crawler = JinritanCrawler()
    
    # 获取最新文章
    print("\n1. 获取最新文章...")
    latest_articles = crawler.get_latest_articles(3)
    
    if latest_articles:
        print(f"成功获取 {len(latest_articles)} 篇文章：")
        for i, article in enumerate(latest_articles, 1):
            print(f"\n文章 {i}:")
            print(f"标题: {article['title']}")
            print(f"发布日期: {article['publish_date']}")
            print(f"作者: {article['author']}")
            print(f"摘要: {article['summary']}")
            print(f"分类: {', '.join(article['categories'])}")
            if article['image_url']:
                print(f"图片: {article['image_url']}")
    else:
        print("未能获取文章")


def demo_search_articles():
    """搜索文章示例"""
    print("\n\n=== 搜索文章示例 ===")
    
    crawler = JinritanCrawler()
    
    # 搜索关键词
    keywords = ["审批", "生态", "经济"]
    
    for keyword in keywords:
        print(f"\n2. 搜索关键词 '{keyword}' 的文章...")
        search_results = crawler.search_articles(keyword)
        
        if search_results:
            print(f"找到 {len(search_results)} 篇相关文章：")
            for article in search_results[:2]:  # 只显示前2篇
                print(f"- {article['title']} ({article['publish_date']})")
        else:
            print(f"未找到包含 '{keyword}' 的文章")


def demo_save_data():
    """保存数据示例"""
    print("\n\n=== 保存数据示例 ===")
    
    crawler = JinritanCrawler()
    
    # 获取文章
    articles = crawler.get_latest_articles(5)
    
    if articles:
        # 保存为JSON文件
        json_file = "data/raw/jinritan_articles.json"
        FileHandler.save_to_json(articles, json_file)
        print(f"3. 文章已保存到 {json_file}")
        
        # 保存为文本文件
        txt_file = "data/raw/jinritan_articles.txt"
        content = []
        for article in articles:
            content.append(f"标题: {article['title']}")
            content.append(f"发布日期: {article['publish_date']}")
            content.append(f"作者: {article['author']}")
            content.append(f"分类: {', '.join(article['categories'])}")
            content.append(f"内容: {article['content']}")
            content.append("-" * 50)
            content.append("")
        
        FileHandler.save_to_text("\n".join(content), txt_file)
        print(f"4. 文本格式已保存到 {txt_file}")
    else:
        print("未能获取文章数据")


def demo_content_analysis():
    """内容分析示例"""
    print("\n\n=== 内容分析示例 ===")
    
    crawler = JinritanCrawler()
    articles = crawler.get_latest_articles(10)
    
    if articles:
        # 统计分类
        category_count = {}
        for article in articles:
            for category in article['categories']:
                category_count[category] = category_count.get(category, 0) + 1
        
        print("5. 文章分类统计：")
        for category, count in sorted(category_count.items(), key=lambda x: x[1], reverse=True):
            print(f"- {category}: {count} 篇")
        
        # 统计关键词
        all_text = " ".join([article['title'] + " " + article['content'] for article in articles])
        words = all_text.split()
        word_count = {}
        
        for word in words:
            if len(word) > 2:  # 只统计长度大于2的词
                word_count[word] = word_count.get(word, 0) + 1
        
        print("\n6. 高频词汇（前10个）：")
        for word, count in sorted(word_count.items(), key=lambda x: x[1], reverse=True)[:10]:
            print(f"- {word}: {count} 次")


def demo_error_handling():
    """错误处理示例"""
    print("\n\n=== 错误处理示例 ===")
    
    crawler = JinritanCrawler()
    
    # 模拟错误的URL
    original_url = crawler.feed_url
    crawler.feed_url = "http://invalid-url-that-does-not-exist.com"
    
    print("7. 尝试访问无效URL...")
    articles = crawler.crawl()
    
    if not articles:
        print("正常处理了无效URL，返回空列表")
    
    # 恢复原始URL
    crawler.feed_url = original_url


if __name__ == "__main__":
    # 确保数据目录存在
    os.makedirs("data/raw", exist_ok=True)
    
    try:
        # 运行各种示例
        demo_basic_usage()
        demo_search_articles()
        demo_save_data()
        demo_content_analysis()
        demo_error_handling()
        
        print("\n\n=== 所有示例执行完成 ===")
        
    except Exception as e:
        print(f"执行示例时出错: {e}")
        import traceback
        traceback.print_exc()