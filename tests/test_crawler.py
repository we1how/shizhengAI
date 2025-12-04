#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
爬虫测试文件
测试新闻联播爬虫的各项功能
"""

import sys
import os
import unittest
from unittest.mock import Mock, patch

# 添加src目录到Python路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from crawler.xinwenlianbo_crawler import XinwenLianboCrawler
from crawler.base_crawler import BaseCrawler
from utils.file_handler import FileHandler


class TestXinwenLianboCrawler(unittest.TestCase):
    """测试新闻联播爬虫"""
    
    def setUp(self):
        """测试前的准备工作"""
        self.crawler = XinwenLianboCrawler()
    
    def tearDown(self):
        """测试后的清理工作"""
        self.crawler.close()
    
    def test_build_url(self):
        """测试URL构建功能"""
        # 测试指定日期
        url = self.crawler.build_url("20251109")
        expected = "https://cn.govopendata.com/xinwenlianbo/20251109/"
        self.assertEqual(url, expected)
        
        # 测试日期格式错误
        with self.assertRaises(ValueError):
            self.crawler.build_url("2025-11-09")
    
    def test_extract_date_from_title(self):
        """测试日期提取功能"""
        # 测试标准格式
        title = "新闻联播文字版 2025年11月9日"
        date = self.crawler.extract_date_from_title(title)
        self.assertEqual(date, "2025-11-09")
        
        # 测试无日期的情况
        title = "新闻联播文字版"
        date = self.crawler.extract_date_from_title(title)
        self.assertIsNone(date)
    
    def test_parse_news_from_jsonld(self):
        """测试JSON-LD解析功能"""
        # 模拟HTML内容
        html_content = '''
        <html>
        <head>
            <script type="application/ld+json">
            {
                "@context": "https://schema.org",
                "@type": "Article",
                "articleBody": "新闻标题1|新闻内容1\n详细内容1|新闻标题2|新闻内容2\n详细内容2"
            }
            </script>
        </head>
        <body></body>
        </html>
        '''
        
        news_items = self.crawler.parse_news_from_jsonld(html_content)
        
        self.assertEqual(len(news_items), 2)
        self.assertEqual(news_items[0]['title'], "新闻标题1")
        self.assertEqual(news_items[0]['content'], "新闻内容1\n详细内容1")
    
    def test_parse_news_from_html(self):
        """测试HTML解析功能"""
        # 模拟HTML内容
        html_content = '''
        <html>
        <body>
            <main class="news-content">
                <article class="mb-4">
                    <h2 class="h4">测试标题1</h2>
                    <p class="text-justify">测试内容1</p>
                    <p class="text-justify">测试内容1续</p>
                </article>
                <article class="mb-4">
                    <h2 class="h4">测试标题2</h2>
                    <p class="text-justify">测试内容2</p>
                </article>
            </main>
        </body>
        </html>
        '''
        
        news_items = self.crawler.parse_news_from_html(html_content)
        
        self.assertEqual(len(news_items), 2)
        self.assertEqual(news_items[0]['title'], "测试标题1")
        self.assertEqual(news_items[0]['content'], "测试内容1\n测试内容1续")
    
    @patch('crawler.xinwenlianbo_crawler.XinwenLianboCrawler.get_page')
    def test_crawl_integration(self, mock_get_page):
        """测试完整的爬取流程"""
        # 模拟页面内容
        mock_html = '''
        <html>
        <head><title>新闻联播文字版 2025年11月9日</title></head>
        <body>
            <script type="application/ld+json">
            {
                "@context": "https://schema.org",
                "@type": "Article",
                "articleBody": "习近平接见体育先进代表|习近平主席、中央军委主席习近平9日下午在广州亲切接见全国群众体育先进单位、先进个人代表和全国体育系统先进集体、先进个人代表，向他们表示热烈祝贺，勉励他们...|习近平会见国际奥委会主席|11月9日下午，国家主席习近平在广州白云国际会议中心会见来华出席第十五届全国运动会开幕式的国际奥委会主席考文垂和终身名誉主席巴赫。"
            }
            </script>
        </body>
        </html>
        '''
        mock_get_page.return_value = mock_html
        
        result = self.crawler.crawl("20251109")
        
        self.assertIsNotNone(result)
        self.assertEqual(result['date'], "2025-11-09")
        self.assertEqual(len(result['news_items']), 2)
        self.assertEqual(result['news_items'][0]['title'], "习近平接见体育先进代表")


class TestFileHandler(unittest.TestCase):
    """测试文件处理功能"""
    
    def setUp(self):
        """测试前的准备工作"""
        self.test_data = {
            'date': '2025-11-09',
            'total_news': 2,
            'news_items': [
                {'id': 1, 'title': '测试新闻1', 'content': '测试内容1'},
                {'id': 2, 'title': '测试新闻2', 'content': '测试内容2'}
            ]
        }
        self.test_dir = os.path.join(os.path.dirname(__file__), 'test_temp')
        FileHandler.ensure_directory(self.test_dir)
    
    def tearDown(self):
        """测试后的清理工作"""
        # 清理测试文件
        import shutil
        if os.path.exists(self.test_dir):
            shutil.rmtree(self.test_dir)
    
    def test_save_to_json(self):
        """测试JSON保存功能"""
        filepath = FileHandler.save_to_json(self.test_data, directory=self.test_dir)
        
        self.assertIsNotNone(filepath)
        self.assertTrue(os.path.exists(filepath))
        
        # 验证保存的内容
        loaded_data = FileHandler.load_from_json(filepath)
        self.assertEqual(loaded_data['date'], '2025-11-09')
        self.assertEqual(len(loaded_data['news_items']), 2)
    
    def test_save_to_text(self):
        """测试文本保存功能"""
        filepath = FileHandler.save_to_text(self.test_data, directory=self.test_dir)
        
        self.assertIsNotNone(filepath)
        self.assertTrue(os.path.exists(filepath))
        
        # 验证文件内容
        with open(filepath, 'r', encoding='utf-8') as f:
            content = f.read()
            self.assertIn('新闻联播文字版', content)
            self.assertIn('测试新闻1', content)
            self.assertIn('测试内容1', content)


if __name__ == '__main__':
    # 运行测试
    unittest.main(verbosity=2)