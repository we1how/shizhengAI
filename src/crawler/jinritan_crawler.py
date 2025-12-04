"""
今日谈爬虫 - 半月谈网今日谈栏目内容爬取
"""
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime
from typing import List, Dict, Optional

from .base_crawler import BaseCrawler


class JinritanCrawler(BaseCrawler):
    """今日谈内容爬虫"""
    
    def __init__(self):
        super().__init__()
        self.base_url = "http://192.168.1.149:1200/banyuetan/jinritan"
        self.feed_url = self.base_url
    
    def parse_xml_content(self, xml_content: str) -> List[Dict]:
        """解析XML格式的RSS内容"""
        articles = []
        
        try:
            # 解析XML
            root = ET.fromstring(xml_content)
            
            # 找到所有的item元素
            items = root.findall(".//item")
            
            for item in items:
                article = {}
                
                # 提取标题
                title_elem = item.find("title")
                article['title'] = title_elem.text if title_elem is not None else ""
                
                # 提取描述/内容
                desc_elem = item.find("description")
                if desc_elem is not None:
                    content = self.clean_html_content(desc_elem.text)
                    article['content'] = content
                    
                    # 从HTML内容中提取图片URL
                    img_match = re.search(r'<img[^>]+src="([^"]+)"', desc_elem.text)
                    article['image_url'] = img_match.group(1) if img_match else ""
                else:
                    article['content'] = ""
                    article['image_url'] = ""
                
                # 提取链接
                link_elem = item.find("link")
                article['url'] = link_elem.text if link_elem is not None else ""
                
                # 提取发布日期
                pub_date_elem = item.find("pubDate")
                if pub_date_elem is not None:
                    try:
                        # 解析GMT格式的日期
                        pub_date = datetime.strptime(pub_date_elem.text, "%a, %d %b %Y %H:%M:%S %Z")
                        article['publish_date'] = pub_date.strftime("%Y-%m-%d")
                        article['publish_time'] = pub_date.strftime("%H:%M:%S")
                    except:
                        article['publish_date'] = datetime.now().strftime("%Y-%m-%d")
                        article['publish_time'] = datetime.now().strftime("%H:%M:%S")
                else:
                    article['publish_date'] = datetime.now().strftime("%Y-%m-%d")
                    article['publish_time'] = datetime.now().strftime("%H:%M:%S")
                
                # 提取作者
                author_elem = item.find("author")
                article['author'] = author_elem.text if author_elem is not None else "半月谈网"
                
                # 提取分类标签
                categories = []
                for category in item.findall("category"):
                    if category.text:
                        categories.append(category.text)
                article['categories'] = categories
                
                # 提取图片附件
                enclosure_elem = item.find("enclosure")
                if enclosure_elem is not None:
                    article['enclosure_url'] = enclosure_elem.get("url", "")
                    article['enclosure_type'] = enclosure_elem.get("type", "")
                else:
                    article['enclosure_url'] = ""
                    article['enclosure_type'] = ""
                
                # 生成文章摘要
                if article['content']:
                    # 提取前100个字符作为摘要
                    summary = re.sub(r'<[^>]+>', '', article['content'])[:100]
                    article['summary'] = summary + "..." if len(summary) == 100 else summary
                else:
                    article['summary'] = ""
                
                articles.append(article)
                
        except ET.ParseError as e:
            print(f"XML解析错误: {e}")
            # 如果XML解析失败，尝试正则表达式提取
            articles = self.parse_with_regex(xml_content)
        except Exception as e:
            print(f"解析XML时出错: {e}")
            articles = []
        
        return articles
    
    def clean_html_content(self, html_content: str) -> str:
        """清理HTML内容，提取纯文本"""
        if not html_content:
            return ""
        
        # 移除CDATA标记
        html_content = re.sub(r'<!\[CDATA\[(.*?)\]\]>', r'\1', html_content, flags=re.DOTALL)
        
        # 移除HTML标签
        text = re.sub(r'<[^>]+>', '', html_content)
        
        # 替换HTML实体
        text = text.replace('&lt;', '<').replace('&gt;', '>')
        text = text.replace('&amp;', '&').replace('&quot;', '"')
        text = text.replace('&apos;', "'").replace('&nbsp;', ' ')
        
        # 移除多余的空白字符
        text = re.sub(r'\s+', ' ', text).strip()
        
        return text
    
    def parse_with_regex(self, content: str) -> List[Dict]:
        """使用正则表达式作为备选解析方法"""
        articles = []
        
        # 匹配item标签
        item_pattern = r'<item>(.*?)</item>'
        items = re.findall(item_pattern, content, re.DOTALL)
        
        for item_content in items:
            article = {}
            
            # 提取标题
            title_match = re.search(r'<title>(.*?)</title>', item_content)
            article['title'] = title_match.group(1) if title_match else ""
            
            # 提取描述
            desc_match = re.search(r'<description>(.*?)</description>', item_content, re.DOTALL)
            if desc_match:
                content = self.clean_html_content(desc_match.group(1))
                article['content'] = content
                
                # 提取图片URL
                img_match = re.search(r'<img[^>]+src="([^"]+)"', desc_match.group(1))
                article['image_url'] = img_match.group(1) if img_match else ""
            else:
                article['content'] = ""
                article['image_url'] = ""
            
            # 提取链接
            link_match = re.search(r'<link>(.*?)</link>', item_content)
            article['url'] = link_match.group(1) if link_match else ""
            
            # 提取发布日期
            pub_date_match = re.search(r'<pubDate>(.*?)</pubDate>', item_content)
            if pub_date_match:
                try:
                    pub_date = datetime.strptime(pub_date_match.group(1), "%a, %d %b %Y %H:%M:%S %Z")
                    article['publish_date'] = pub_date.strftime("%Y-%m-%d")
                    article['publish_time'] = pub_date.strftime("%H:%M:%S")
                except:
                    article['publish_date'] = datetime.now().strftime("%Y-%m-%d")
                    article['publish_time'] = datetime.now().strftime("%H:%M:%S")
            else:
                article['publish_date'] = datetime.now().strftime("%Y-%m-%d")
                article['publish_time'] = datetime.now().strftime("%H:%M:%S")
            
            # 提取作者
            author_match = re.search(r'<author>(.*?)</author>', item_content)
            article['author'] = author_match.group(1) if author_match else "半月谈网"
            
            # 提取分类
            categories = re.findall(r'<category>(.*?)</category>', item_content)
            article['categories'] = categories
            
            # 生成摘要
            if article['content']:
                summary = article['content'][:100]
                article['summary'] = summary + "..." if len(summary) == 100 else summary
            else:
                article['summary'] = ""
            
            articles.append(article)
        
        return articles
    
    def crawl(self, date_str: Optional[str] = None) -> List[Dict]:
        """
        爬取今日谈内容
        
        Args:
            date_str: 指定日期 (格式: YYYY-MM-DD), 如果为None则获取最新内容
            
        Returns:
            文章列表
        """
        try:
            # 获取RSS feed
            xml_content = self.get_page(self.feed_url)
            
            if not xml_content:
                print("无法获取今日谈内容")
                return []
            
            # 解析XML内容
            articles = self.parse_xml_content(xml_content)
            
            # 如果指定了日期，过滤该日期的文章
            if date_str:
                articles = [article for article in articles if article.get('publish_date') == date_str]
            
            print(f"成功获取 {len(articles)} 篇今日谈文章")
            
            # 添加来源信息
            for article in articles:
                article['source'] = "半月谈网-今日谈"
                article['crawl_time'] = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            
            return articles
            
        except Exception as e:
            print(f"爬取今日谈时出错: {e}")
            return []
    
    def get_latest_articles(self, count: int = 5) -> List[Dict]:
        """获取最新的文章"""
        articles = self.crawl()
        return articles[:count] if articles else []
    
    def search_articles(self, keyword: str) -> List[Dict]:
        """根据关键词搜索文章"""
        articles = self.crawl()
        
        if not keyword:
            return articles
        
        keyword = keyword.lower()
        filtered_articles = []
        
        for article in articles:
            # 在标题、内容和摘要中搜索
            if (keyword in article.get('title', '').lower() or 
                keyword in article.get('content', '').lower() or
                keyword in article.get('summary', '').lower()):
                filtered_articles.append(article)
        
        return filtered_articles
    
    def get_today_articles(self, data_source: str = "crawl") -> List[Dict]:
        """
        获取当天的今日谈文章
        
        Args:
            data_source: 数据来源，"crawl"表示重新爬取，"file"表示从文件读取
            
        Returns:
            当天的文章列表
        """
        try:
            today = datetime.now().strftime("%Y-%m-%d")
            
            if data_source == "file":
                # 从文件读取已有数据
                try:
                    import os
                    file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
                                           "data", "raw", "jinritan_articles.json")
                    
                    if os.path.exists(file_path):
                        with open(file_path, 'r', encoding='utf-8') as f:
                            all_articles = json.load(f)
                        
                        # 从crawl_time字段筛选当天文章
                        today_articles = []
                        for article in all_articles:
                            crawl_time = article.get('crawl_time', '')
                            if crawl_time and crawl_time.startswith(today):
                                today_articles.append(article)
                        
                        print(f"从文件中找到 {len(today_articles)} 篇当天爬取的文章")
                        return today_articles
                    else:
                        print(f"数据文件不存在: {file_path}")
                        return []
                        
                except Exception as e:
                    print(f"从文件读取数据时出错: {e}")
                    return []
            
            else:  # data_source == "crawl"
                # 重新爬取数据
                articles = self.crawl()
                
                # 筛选当天爬取的文章（基于crawl_time）
                today_articles = []
                for article in articles:
                    crawl_time = article.get('crawl_time', '')
                    if crawl_time and crawl_time.startswith(today):
                        today_articles.append(article)
                
                print(f"爬取到 {len(today_articles)} 篇当天文章")
                return today_articles
                
        except Exception as e:
            print(f"获取当天文章时出错: {e}")
            return []
    
    def get_articles_by_date(self, target_date: str = None, date_field: str = "crawl_time", 
                           data_source: str = "file") -> List[Dict]:
        """
        根据日期获取文章，支持多种日期字段和格式
        
        Args:
            target_date: 目标日期 (格式: YYYY-MM-DD)，为None则使用当天
            date_field: 日期字段，可选 "crawl_time", "publish_date"
            data_source: 数据来源，"file"表示从文件读取，"crawl"表示重新爬取
            
        Returns:
            符合条件的文章列表
        """
        try:
            # 确定目标日期
            if target_date is None:
                target_date = datetime.now().strftime("%Y-%m-%d")
            
            # 验证日期格式
            try:
                datetime.strptime(target_date, "%Y-%m-%d")
            except ValueError:
                print(f"无效的日期格式: {target_date}，应为 YYYY-MM-DD 格式")
                return []
            
            articles = []
            
            if data_source == "file":
                # 从文件读取数据
                try:
                    import os
                    file_path = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 
                                           "data", "raw", "jinritan_articles.json")
                    
                    if os.path.exists(file_path):
                        with open(file_path, 'r', encoding='utf-8') as f:
                            all_articles = json.load(f)
                        articles = all_articles
                    else:
                        print(f"数据文件不存在: {file_path}")
                        return []
                        
                except Exception as e:
                    print(f"从文件读取数据时出错: {e}")
                    return []
            
            else:  # data_source == "crawl"
                # 重新爬取数据
                articles = self.crawl()
            
            # 根据日期字段筛选文章
            filtered_articles = []
            
            for article in articles:
                date_value = article.get(date_field, '')
                
                if not date_value:
                    continue
                
                # 处理不同的日期格式
                try:
                    if date_field == "crawl_time":
                        # crawl_time 格式: "YYYY-MM-DD HH:MM:SS"
                        article_date = date_value.split(' ')[0]
                    elif date_field == "publish_date":
                        # publish_date 格式: "YYYY-MM-DD"
                        article_date = date_value
                    else:
                        # 其他字段，尝试直接比较
                        article_date = date_value
                    
                    # 比较日期
                    if article_date == target_date:
                        filtered_articles.append(article)
                        
                except Exception as e:
                    print(f"处理文章日期时出错: {e}, 文章标题: {article.get('title', '未知标题')}")
                    continue
            
            print(f"找到 {len(filtered_articles)} 篇 {target_date} 的文章 (基于 {date_field} 字段)")
            return filtered_articles
            
        except Exception as e:
            print(f"按日期获取文章时出错: {e}")
            return []