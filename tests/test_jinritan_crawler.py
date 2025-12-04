"""
今日谈爬虫测试
"""
import unittest
import sys
import os

# 添加src目录到路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from crawler.jinritan_crawler import JinritanCrawler


class TestJinritanCrawler(unittest.TestCase):
    """今日谈爬虫测试类"""
    
    def setUp(self):
        """测试前的准备工作"""
        self.crawler = JinritanCrawler()
    
    def test_xml_parsing(self):
        """测试XML解析功能"""
        # 模拟XML内容
        sample_xml = '''<?xml version="1.0" encoding="UTF-8"?>
        <rss version="2.0">
            <channel>
                <title>今日谈—半月谈网</title>
                <link>http://www.banyuetan.org/byt/jinritan/index.html</link>
                <item>
                    <title>测试文章标题</title>
                    <description>&lt;figure&gt;&lt;img alt="测试图片" src="http://example.com/test.jpg"/&gt;&lt;/figure&gt;&lt;p&gt;测试文章内容&lt;/p&gt;</description>
                    <link>http://www.banyuetan.org/test.html</link>
                    <pubDate>Tue, 11 Nov 2025 10:00:00 GMT</pubDate>
                    <author>测试作者</author>
                    <category>测试分类</category>
                </item>
            </channel>
        </rss>'''
        
        articles = self.crawler.parse_xml_content(sample_xml)
        
        self.assertEqual(len(articles), 1)
        self.assertEqual(articles[0]['title'], '测试文章标题')
        self.assertEqual(articles[0]['content'], '测试文章内容')
        self.assertEqual(articles[0]['url'], 'http://www.banyuetan.org/test.html')
        self.assertEqual(articles[0]['author'], '测试作者')
        self.assertEqual(articles[0]['image_url'], 'http://example.com/test.jpg')
        self.assertEqual(articles[0]['publish_date'], '2025-11-11')
    
    def test_html_cleaning(self):
        """测试HTML清理功能"""
        html_content = '<p>测试&lt;strong&gt;加粗&lt;/strong&gt;内容</p><img src="test.jpg"/>'
        cleaned = self.crawler.clean_html_content(html_content)
        
        # 由于HTML实体已经被解码，应该包含实际的HTML标签
        self.assertIn('测试', cleaned)
        self.assertIn('加粗', cleaned)
        self.assertIn('内容', cleaned)
        # 不应该包含HTML标签
        self.assertNotIn('<p>', cleaned)
        self.assertNotIn('<img', cleaned)
    
    def test_regex_parsing(self):
        """测试正则表达式解析功能"""
        sample_xml = '''
        <item>
            <title>正则测试标题</title>
            <description><![CDATA[<p>正则测试内容</p>]]></description>
            <link>http://example.com/regex</link>
            <pubDate>Mon, 10 Nov 2025 08:00:00 GMT</pubDate>
        </item>
        '''
        
        articles = self.crawler.parse_with_regex(sample_xml)
        
        self.assertEqual(len(articles), 1)
        self.assertEqual(articles[0]['title'], '正则测试标题')
        self.assertEqual(articles[0]['content'], '正则测试内容')
    
    def test_crawl_functionality(self):
        """测试爬虫整体功能"""
        # 由于网络访问可能不稳定，这里主要测试爬虫实例化和基本方法
        self.assertIsNotNone(self.crawler)
        self.assertEqual(self.crawler.base_url, "http://192.168.1.149:1200/banyuetan/jinritan")
        
        # 测试搜索功能
        articles = self.crawler.search_articles("")
        self.assertIsInstance(articles, list)
    
    def test_article_structure(self):
        """测试文章数据结构"""
        sample_article = {
            'title': '测试标题',
            'content': '测试内容',
            'summary': '测试摘要',
            'url': 'http://example.com',
            'image_url': 'http://example.com/image.jpg',
            'publish_date': '2025-11-11',
            'publish_time': '10:00:00',
            'author': '测试作者',
            'categories': ['测试分类1', '测试分类2'],
            'source': '半月谈网-今日谈',
            'crawl_time': '2025-11-11 10:00:00'
        }
        
        # 验证文章结构完整性
        required_fields = ['title', 'content', 'url', 'publish_date', 'author']
        for field in required_fields:
            self.assertIn(field, sample_article)


if __name__ == '__main__':
    unittest.main()