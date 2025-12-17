import requests
from bs4 import BeautifulSoup
import json
import re
import xml.etree.ElementTree as ET
from datetime import datetime

class JinritanCrawler:
    """今日谈爬虫 - 半月谈网今日谈栏目内容爬取"""
    
    def __init__(self):
        self.base_url = "http://localhost:1200/banyuetan/jinritan"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
    def get_date_from_user(self):
        """获取用户输入的日期，如果不输入则使用当天日期"""
        date_input = input("请输入日期（格式：YYYY-MM-DD），直接回车使用当天日期：").strip()
        if not date_input:
            # 使用当天日期
            return datetime.now().strftime("%Y-%m-%d")
        
        # 验证日期格式
        if not re.match(r'^\d{4}-\d{2}-\d{2}$', date_input):
            print("日期格式不正确，使用当天日期")
            return datetime.now().strftime("%Y-%m-%d")
        
        return date_input
    
    def fetch_page(self, date=None):
        """获取今日谈页面内容"""
        print(f"正在获取今日谈内容...")
        
        try:
            response = requests.get(self.base_url, headers=self.headers, timeout=10)
            response.encoding = 'utf-8'
            response.raise_for_status()  # 如果状态码不是200，抛出异常
            return response.text
        except Exception as e:
            print(f"获取页面失败: {e}")
            return None
    
    def parse_xml_content(self, xml_content):
        """解析XML格式的RSS内容"""
        articles = []
        
        if not xml_content:
            return articles
        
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
    
    def clean_html_content(self, html_content):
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
    
    def parse_with_regex(self, content):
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
    
    def extract_articles_by_date(self, articles, target_date):
        """根据日期筛选文章"""
        if not target_date:
            return articles
        
        filtered_articles = []
        for article in articles:
            if article.get('publish_date') == target_date:
                filtered_articles.append(article)
        
        return filtered_articles
    
    def extract_news_content(self, xml_content):
        """从页面内容中提取今日谈文章"""
        if not xml_content:
            return []
        
        # 解析XML内容获取文章列表
        articles = self.parse_xml_content(xml_content)
        
        return articles
    
    def save_articles_to_file(self, articles, date):
        """将文章保存到文件"""
        if not articles:
            print("没有找到文章内容，无法保存")
            return
        
        # 创建文件名（类似新闻联播的格式）
        filename = f"data/news/{date}_今日谈.txt"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"{date} 今日谈文章合集\n")
                f.write("=" * 50 + "\n\n")
                
                for i, article in enumerate(articles, 1):
                    f.write(f"【文章{i}】{article['title']}\n")
                    f.write("-" * 30 + "\n")
                    f.write(f"发布时间：{article['publish_date']} {article['publish_time']}\n")
                    f.write(f"作者：{article['author']}\n")
                    if article['categories']:
                        f.write(f"分类：{', '.join(article['categories'])}\n")
                    f.write(f"链接：{article['url']}\n")
                    f.write(f"\n内容：\n{article['content']}\n")
                    if article['image_url']:
                        f.write(f"\n图片：{article['image_url']}\n")
                    f.write("\n" + "=" * 50 + "\n\n")
            
            print(f"文章内容已保存到 {filename}")
        except Exception as e:
            print(f"保存文件失败: {e}")
    
    def print_articles_summary(self, articles):
        """打印文章摘要"""
        if not articles:
            print("没有找到文章内容")
            return
        
        print(f"\n共找到 {len(articles)} 篇文章")
        print("=" * 50)
        
        for i, article in enumerate(articles[:5], 1):  # 只打印前5篇
            print(f"【{i}】{article['title']}")
            print(f"  发布时间：{article['publish_date']} {article['publish_time']}")
            print(f"  作者：{article['author']}")
            if article['categories']:
                print(f"  分类：{', '.join(article['categories'])}")
            # 只显示摘要的前100个字符
            if article['summary']:
                content_preview = article['summary'][:100] + "..." if len(article['summary']) > 100 else article['summary']
                print(f"  摘要：{content_preview}")
            print()
        
        if len(articles) > 5:
            print(f"... 还有 {len(articles) - 5} 篇文章未显示")
    
    def run(self):
        """运行爬虫的主函数"""
        print("今日谈文章爬虫")
        print("=" * 20)
        
        # 获取日期
        date = self.get_date_from_user()
        
        # 获取页面内容
        xml_content = self.fetch_page(date)
        
        # 提取文章内容
        articles = self.extract_news_content(xml_content)
        
        # 根据日期筛选文章
        filtered_articles = self.extract_articles_by_date(articles, date)
        
        # 打印摘要
        self.print_articles_summary(filtered_articles)
        
        # 保存到文件
        self.save_articles_to_file(filtered_articles, date)
        
        print("\n爬虫任务完成")

if __name__ == "__main__":
    crawler = JinritanCrawler()
    crawler.run()