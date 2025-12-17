import requests
from bs4 import BeautifulSoup
import json
import re
from datetime import datetime

class XinwenLianboCrawler:
    def __init__(self):
        self.base_url = "https://cn.govopendata.com/xinwenlianbo/{date}/"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
    
    def get_date_from_user(self):
        """获取用户输入的日期，如果不输入则使用当天日期"""
        date_input = input("请输入日期（格式：YYYYMMDD），直接回车使用当天日期：").strip()
        if not date_input:
            # 使用当天日期
            return datetime.now().strftime("%Y%m%d")
        
        # 验证日期格式
        if not re.match(r'^\d{8}$', date_input):
            print("日期格式不正确，使用当天日期")
            return datetime.now().strftime("%Y%m%d")
        
        return date_input
    
    def fetch_page(self, date):
        """获取指定日期的新闻联播页面"""
        url = self.base_url.format(date=date)
        print(f"正在获取 {date} 的新闻联播内容，URL: {url}")
        
        try:
            response = requests.get(url, headers=self.headers, timeout=10)
            response.encoding = 'utf-8'
            response.raise_for_status()  # 如果状态码不是200，抛出异常
            return response.text
        except Exception as e:
            print(f"获取页面失败: {e}")
            return None
    
    def extract_news_content(self, html_content):
        """从HTML内容中提取新闻联播文字内容"""
        if not html_content:
            return []
        
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 查找JSON-LD中的articleBody
        script_tags = soup.find_all('script', type='application/ld+json')
        for script in script_tags:
            try:
                json_data = json.loads(script.string)
                if isinstance(json_data, dict) and 'articleBody' in json_data:
                    article_body = json_data['articleBody']
                    # 使用竖线分隔各个新闻条目
                    news_items = article_body.split(' | ')
                    # 清理和格式化每个新闻条目
                    formatted_news = []
                    for item in news_items:
                        if item.strip():
                            # 分割标题和内容（标题后面跟着一个点）
                            parts = item.split('. ', 1)
                            if len(parts) == 2:
                                title, content = parts
                                formatted_news.append({
                                    'title': title.strip(),
                                    'content': content.strip()
                                })
                            else:
                                formatted_news.append({
                                    'title': '未知标题',
                                    'content': item.strip()
                                })
                    return formatted_news
            except json.JSONDecodeError:
                continue
            except Exception as e:
                print(f"解析JSON数据时出错: {e}")
        
        # 如果没有找到JSON-LD，尝试其他方式
        print("未找到JSON-LD格式的新闻内容，尝试其他方式提取")
        return []
    
    def save_news_to_file(self, news_items, date):
        """将新闻内容保存到文件"""
        if not news_items:
            print("没有找到新闻内容，无法保存")
            return
        
        # 创建文件名
        filename = f"data/news/{date}_新闻联播.txt"
        
        try:
            with open(filename, 'w', encoding='utf-8') as f:
                f.write(f"{date} 新闻联播文字版\n")
                f.write("=" * 50 + "\n\n")
                
                for i, news in enumerate(news_items, 1):
                    f.write(f"{i}. {news['title']}\n")
                    f.write("-" * 30 + "\n")
                    f.write(f"{news['content']}\n\n")
            
            print(f"新闻内容已保存到 {filename}")
        except Exception as e:
            print(f"保存文件失败: {e}")
    
    def print_news_summary(self, news_items):
        """打印新闻摘要"""
        if not news_items:
            print("没有找到新闻内容")
            return
        
        print(f"\n共找到 {len(news_items)} 条新闻")
        print("=" * 50)
        
        for i, news in enumerate(news_items[:5], 1):  # 只打印前5条
            print(f"【{i}】{news['title']}")
            # 只显示内容的前100个字符
            content_preview = news['content'][:100] + "..." if len(news['content']) > 100 else news['content']
            print(f"  {content_preview}")
            print()
        
        if len(news_items) > 5:
            print(f"... 还有 {len(news_items) - 5} 条新闻未显示")
    
    def run(self):
        """运行爬虫的主函数"""
        print("新闻联播文字版爬虫")
        print("=" * 20)
        
        # 获取日期
        date = self.get_date_from_user()
        
        # 获取页面内容
        html_content = self.fetch_page(date)
        
        # 提取新闻内容
        news_items = self.extract_news_content(html_content)
        
        # 打印摘要
        self.print_news_summary(news_items)
        
        # 保存到文件
        self.save_news_to_file(news_items, date)
        
        print("\n爬虫任务完成")

if __name__ == "__main__":
    crawler = XinwenLianboCrawler()
    crawler.run()