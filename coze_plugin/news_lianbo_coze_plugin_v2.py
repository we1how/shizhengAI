#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Coze插件：新闻联播文字版爬取工具（基于govopendata.com）
作者：AI时政知识官
版本：2.0.0
描述：获取新闻联播文字版内容的Coze插件，基于cn.govopendata.com数据源
"""

from coze import Bot, Message, Card, CardHeader, CardBody, Text, Image, Button
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import json
import re
import time
from typing import List, Dict, Optional, Union
import logging


class NewsLianboCozePluginV2:
    """
    新闻联播文字版Coze插件
    基于cn.govopendata.com数据源，使用JSON-LD结构化数据解析
    """
    
    def __init__(self):
        self.name = "新闻联播文字版"
        self.version = "2.0.0"
        self.description = "基于govopendata.com获取中央电视台新闻联播文字版内容"
        self.base_url = "https://cn.govopendata.com/xinwenlianbo"
        self.session = requests.Session()
        
        # 设置请求头（基于原有爬虫配置）
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
        
        # 设置日志
        logging.basicConfig(level=logging.INFO)
        self.logger = logging.getLogger(__name__)
        
    async def handle_message(self, message: Message, bot: Bot) -> Union[str, Card]:
        """
        处理用户消息的主函数
        
        Args:
            message: 用户发送的消息
            bot: Coze机器人实例
            
        Returns:
            格式化的新闻内容或错误信息
        """
        user_text = message.text.strip()
        
        # 解析用户意图
        if self._is_help_request(user_text):
            return self._get_help_card()
        
        # 获取日期参数
        target_date = self._parse_date_from_text(user_text)
        
        try:
            self.logger.info(f"用户请求获取 {target_date} 的新闻联播内容")
            
            # 获取新闻联播内容
            news_content = await self._fetch_news_lianbo(target_date)
            
            if news_content and news_content.get('news_items'):
                return self._create_news_card(news_content, target_date)
            else:
                return self._create_error_card(f"未找到 {target_date} 的新闻联播内容")
                
        except Exception as e:
            self.logger.error(f"获取新闻联播内容失败：{str(e)}")
            return self._create_error_card(f"获取新闻联播内容失败：{str(e)}")
    
    def _is_help_request(self, text: str) -> bool:
        """判断是否为帮助请求"""
        help_keywords = ['帮助', 'help', '用法', '怎么用', '说明', '？', '?']
        return any(keyword in text.lower() for keyword in help_keywords)
    
    def _parse_date_from_text(self, text: str) -> str:
        """从用户文本中解析日期"""
        # 默认返回今天
        today = datetime.now().strftime('%Y%m%d')
        
        # 匹配日期格式
        date_patterns = [
            (r'(\d{4})[-年](\d{1,2})[-月](\d{1,2})', '%Y%m%d'),
            (r'(\d{4})(\d{2})(\d{2})', '%Y%m%d'),
            (r'(\d{1,2})[-月](\d{1,2})', f'{datetime.now().year}%m%d'),
        ]
        
        for pattern, date_format in date_patterns:
            match = re.search(pattern, text)
            if match:
                try:
                    if len(match.groups()) == 3:
                        year, month, day = match.groups()
                        return f"{year}{int(month):02d}{int(day):02d}"
                    elif len(match.groups()) == 2:
                        month, day = match.groups()
                        return f"{datetime.now().year}{int(month):02d}{int(day):02d}"
                except:
                    continue
        
        # 检查相对日期
        if '昨天' in text or '昨日' in text:
            yesterday = datetime.now() - timedelta(days=1)
            return yesterday.strftime('%Y%m%d')
        elif '前天' in text:
            two_days_ago = datetime.now() - timedelta(days=2)
            return two_days_ago.strftime('%Y%m%d')
        elif '今天' in text or '今日' in text:
            return today
        
        return today
    
    async def _fetch_news_lianbo(self, date_str: str) -> Optional[Dict]:
        """
        获取指定日期的新闻联播内容（基于原有爬虫逻辑）
        
        Args:
            date_str: 日期字符串，格式为YYYYMMDD
            
        Returns:
            爬取结果字典或None
        """
        # 构建URL（基于原有逻辑）
        date_obj = datetime.strptime(date_str, '%Y%m%d')
        url = f"{self.base_url}/{date_str}/"
        
        try:
            self.logger.info(f"正在获取URL: {url}")
            
            # 发送请求（添加随机延迟）
            delay = 1.0 + (hash(date_str) % 2000) / 1000.0  # 1-3秒随机延迟
            time.sleep(delay)
            
            response = self.session.get(url, timeout=10)
            response.raise_for_status()
            response.encoding = response.apparent_encoding or 'utf-8'
            
            return self._parse_news_content(response.text, date_str)
            
        except requests.RequestException as e:
            self.logger.error(f"请求失败: {e}")
            return None
    
    def _parse_news_content(self, html_content: str, date_str: str) -> Dict:
        """
        解析新闻联播网页内容（基于原有爬虫逻辑）
        
        Args:
            html_content: HTML内容
            date_str: 日期字符串
            
        Returns:
            解析结果字典
        """
        soup = BeautifulSoup(html_content, 'html.parser')
        
        # 提取页面标题
        page_title = soup.find('title')
        page_title_text = page_title.get_text().strip() if page_title else ""
        
        # 提取日期（基于原有逻辑）
        news_date = self._extract_date_from_title(page_title_text)
        if not news_date:
            # 从URL中提取日期
            news_date = f"{date_str[:4]}-{date_str[4:6]}-{date_str[6:8]}"
        
        # 优先尝试从JSON-LD提取（基于原有逻辑）
        news_items = self._parse_news_from_jsonld(html_content)
        
        # 如果JSON-LD提取失败，尝试HTML提取（基于原有逻辑）
        if not news_items:
            news_items = self._parse_news_from_html(html_content)
        
        result = {
            'date': news_date,
            'url': f"{self.base_url}/{date_str}/",
            'page_title': page_title_text,
            'total_news': len(news_items),
            'news_items': news_items
        }
        
        self.logger.info(f"成功解析 {len(news_items)} 条新闻")
        return result
    
    def _extract_date_from_title(self, title):
        """从页面标题提取日期（基于原有逻辑）"""
        if not title:
            return None
        
        # 匹配中文日期格式
        date_match = re.search(r'(\d{4})年(\d{1,2})月(\d{1,2})日', title)
        if date_match:
            year, month, day = date_match.groups()
            return f"{year}-{month.zfill(2)}-{day.zfill(2)}"
        
        return None
    
    def _parse_news_from_jsonld(self, html_content):
        """从JSON-LD结构化数据中提取新闻内容（基于原有逻辑）"""
        soup = BeautifulSoup(html_content, 'html.parser')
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
    
    def _parse_news_from_html(self, html_content):
        """从HTML结构中提取新闻内容（备用方法，基于原有逻辑）"""
        soup = BeautifulSoup(html_content, 'html.parser')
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
    
    def _create_news_card(self, news_content: Dict, date_str: str) -> Card:
        """创建新闻卡片"""
        date_obj = datetime.strptime(date_str, '%Y%m%d')
        formatted_date = date_obj.strftime('%Y年%m月%d日')
        
        card = Card(
            header=CardHeader(
                title=f"📺 {formatted_date} 新闻联播",
                subtitle=f"共{news_content['total_news']}条重要新闻 | 来源：govopendata.com"
            ),
            body=CardBody()
        )
        
        # 添加新闻内容
        for news in news_content['news_items']:
            if news.get('title') and news.get('content'):
                # 分析考点
                exam_tags = self._analyze_exam_points(news['title'], news['content'])
                tags_text = " ".join([f"#{tag}" for tag in exam_tags[:3]]) if exam_tags else ""
                
                card.body.add(
                    Text(
                        f"**{news['title']}**\n"
                        f"{news['content'][:150]}{'...' if len(news['content']) > 150 else ''}\n"
                        f"📊 {news.get('word_count', 0)}字 {tags_text}"
                    )
                )
        
        # 添加操作按钮
        card.body.add(
            Button(
                text="获取详细内容",
                action=f"获取{formatted_date}新闻联播完整内容"
            )
        )
        
        return card
    
    def _analyze_exam_points(self, title: str, content: str) -> List[str]:
        """分析考点标签"""
        tags = []
        text = f"{title} {content}".lower()
        
        # 领导人相关
        leaders = ['习近平', '李克强', '王沪宁', '赵乐际', '韩正', '蔡奇']
        for leader in leaders:
            if leader in text:
                tags.append("领导人活动")
                break
        
        # 重要事件
        events = {
            '会见': '外交活动',
            '接见': '领导人活动',
            '出席': '重要会议',
            '主持': '会议活动',
            '讲话': '重要讲话',
            '强调': '重要指示',
            '调研': '基层调研',
            '考察': '工作考察'
        }
        
        for keyword, tag in events.items():
            if keyword in text:
                tags.append(tag)
        
        # 政策相关
        policies = {
            '国务院': '国务院',
            '中央': '中央精神',
            '全国人大常委会': '人大工作',
            '全国政协': '政协工作',
            '国务院常务会': '国务院常务会议'
        }
        
        for keyword, tag in policies.items():
            if keyword in text:
                tags.append(tag)
        
        return list(set(tags))  # 去重
    
    def _create_error_card(self, error_message: str) -> Card:
        """创建错误提示卡片"""
        return Card(
            header=CardHeader(
                title="❌ 获取失败",
                subtitle="新闻联播内容获取遇到问题"
            ),
            body=CardBody(
                Text(f"**错误信息：**{error_message}\n\n"
                     "可能原因：\n"
                     "• 指定日期的新闻联播尚未发布\n"
                     "• 网络连接不稳定\n"
                     "• 数据源网站暂时无法访问\n\n"
                     "建议：\n"
                     "• 检查日期是否正确\n"
                     "• 稍后再试\n"
                     "• 尝试获取其他日期的内容")
            ),
            footer=Button(
                text="获取今天新闻联播",
                action="获取今天新闻联播"
            )
        )
    
    def _get_help_card(self) -> Card:
        """获取帮助信息卡片"""
        return Card(
            header=CardHeader(
                title="📺 新闻联播插件使用说明",
                subtitle="基于govopendata.com的时政新闻获取工具"
            ),
            body=CardBody(
                Text("**📋 使用方法：**\n"
                     "• 发送\"今天新闻联播\"获取当日内容\n"
                     "• 发送\"2025-11-09新闻联播\"获取指定日期\n"
                     "• 发送\"昨天新闻联播\"获取昨日内容\n"
                     "• 发送\"帮助\"查看此说明\n\n"
                     "**🎯 功能特色：**\n"
                     "• 自动识别重要时政要闻\n"
                     "• 智能分析考点信息\n"
                     "• 支持多种日期格式\n"
                     "• 专为考公学子设计\n\n"
                     "**📊 数据来源：**\n"
                     "• cn.govopendata.com\n"
                     "• 每日更新，确保时效\n"
                     "• 官方数据源，准确可靠")
            ),
            footer=Button(
                text="开始获取新闻联播",
                action="获取今天新闻联播"
            )
        )
    
    def get_plugin_info(self) -> Dict:
        """获取插件信息"""
        return {
            "name": self.name,
            "version": self.version,
            "description": self.description,
            "author": "AI时政知识官",
            "category": "新闻资讯",
            "tags": ["新闻联播", "时政", "新闻", "考公", "申论", "govopendata"],
            "data_source": "cn.govopendata.com",
            "capabilities": [
                "获取指定日期新闻联播内容",
                "自动识别重要时政要闻",
                "智能分析考点信息",
                "支持多种日期格式输入",
                "基于JSON-LD结构化数据解析"
            ],
            "update_frequency": "每日",
            "supported_dates": "2020年至今"
        }


# Coze插件注册函数
def register_plugin():
    """注册插件到Coze平台"""
    plugin = NewsLianboCozePluginV2()
    
    # 创建Bot实例
    bot = Bot(
        name=plugin.name,
        description=plugin.description,
        version=plugin.version
    )
    
    # 注册消息处理函数
    @bot.on_message()
    async def handle_message(message: Message):
        return await plugin.handle_message(message, bot)
    
    # 注册插件信息
    @bot.on_command("info")
    async def handle_info():
        return plugin.get_plugin_info()
    
    return bot


# 测试函数
async def test_plugin():
    """测试插件功能"""
    plugin = NewsLianboCozePluginV2()
    
    # 模拟用户消息
    test_messages = [
        "获取今天新闻联播",
        "获取2025-11-09新闻联播", 
        "昨天的新闻联播",
        "帮助"
    ]
    
    print("🧪 开始测试新闻联播Coze插件...")
    
    for msg_text in test_messages:
        print(f"\n📨 测试消息：{msg_text}")
        # 这里需要实际的Coze Message对象
        # result = await plugin.handle_message(Message(text=msg_text), None)
        # print(f"📤 结果：{result}")
    
    print("\n✅ 测试完成！")


if __name__ == "__main__":
    # 插件信息
    plugin_info = NewsLianboCozePluginV2().get_plugin_info()
    print("📺 新闻联播Coze插件信息：")
    print(json.dumps(plugin_info, ensure_ascii=False, indent=2))
    
    # 注册插件
    bot = register_plugin()
    print(f"\n🤖 插件 {bot.name} 注册成功！")
    print("📦 请在Coze平台部署此插件以使用完整功能。")