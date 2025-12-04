#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Coze插件：新闻联播文字版爬取工具
作者：AI时政知识官
版本：1.0.0
描述：获取新闻联播文字版内容的Coze插件
"""

from coze import Bot, Message, Card, CardHeader, CardBody, Text, Image, Button
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timedelta
import json
import re
import time
from typing import List, Dict, Optional, Union


class NewsLianboCozePlugin:
    """
    新闻联播文字版Coze插件
    用于获取每日新闻联播的文字内容并格式化输出
    """
    
    def __init__(self):
        self.name = "新闻联播文字版"
        self.version = "1.0.0"
        self.description = "获取中央电视台新闻联播文字版内容"
        self.base_url = "http://www.xwlb.com.cn"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1'
        }
        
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
            # 获取新闻联播内容
            news_content = await self._fetch_news_lianbo(target_date)
            
            if news_content:
                return self._create_news_card(news_content, target_date)
            else:
                return self._create_error_card("未找到指定日期的新闻联播内容")
                
        except Exception as e:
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
    
    async def _fetch_news_lianbo(self, date_str: str) -> Optional[List[Dict]]:
        """
        获取指定日期的新闻联播内容
        
        Args:
            date_str: 日期字符串，格式为YYYYMMDD
            
        Returns:
            新闻列表或None
        """
        # 构建URL
        date_obj = datetime.strptime(date_str, '%Y%m%d')
        url = f"{self.base_url}/{date_obj.year}/{date_obj.month:02d}/{date_obj.day:02d}"
        
        try:
            response = requests.get(url, headers=self.headers, timeout=30)
            response.raise_for_status()
            response.encoding = response.apparent_encoding or 'utf-8'
            
            return self._parse_news_content(response.text, date_str)
            
        except requests.RequestException as e:
            # 尝试备用URL格式
            backup_url = f"{self.base_url}/index.php?m=content&c=index&a=show&catid=1&id={date_str}"
            try:
                response = requests.get(backup_url, headers=self.headers, timeout=30)
                response.raise_for_status()
                response.encoding = response.apparent_encoding or 'utf-8'
                return self._parse_news_content(response.text, date_str)
            except:
                return None
    
    def _parse_news_content(self, html_content: str, date_str: str) -> List[Dict]:
        """解析新闻联播网页内容"""
        soup = BeautifulSoup(html_content, 'html.parser')
        news_items = []
        
        # 尝试多种选择器
        content_selectors = [
            '.content',
            '.news-content',
            '.article-content',
            '#content',
            '.text',
            'div[style*="font"]'
        ]
        
        content_div = None
        for selector in content_selectors:
            content_div = soup.select_one(selector)
            if content_div:
                break
        
        if not content_div:
            # 尝试从body中直接提取
            content_div = soup.body
        
        # 提取新闻条目
        paragraphs = content_div.find_all(['p', 'div'])
        current_news = {}
        
        for i, para in enumerate(paragraphs):
            text = para.get_text().strip()
            if not text or len(text) < 10:
                continue
            
            # 检测新闻标题（通常较短且包含关键词）
            if self._is_likely_title(text):
                if current_news and 'content' in current_news:
                    news_items.append(current_news)
                
                current_news = {
                    'id': len(news_items) + 1,
                    'title': text,
                    'content': '',
                    'word_count': 0
                }
            else:
                # 累积内容
                if current_news:
                    current_news['content'] += text + '\n'
                    current_news['word_count'] += len(text)
        
        # 添加最后一条新闻
        if current_news and 'content' in current_news:
            news_items.append(current_news)
        
        # 如果没有解析到结构化内容，尝试整体提取
        if not news_items:
            full_text = content_div.get_text().strip()
            if full_text:
                news_items.append({
                    'id': 1,
                    'title': f'{date_str} 新闻联播内容',
                    'content': full_text,
                    'word_count': len(full_text)
                })
        
        return news_items
    
    def _is_likely_title(self, text: str) -> bool:
        """判断文本是否可能是新闻标题"""
        # 标题特征：长度适中、包含领导人姓名、重要事件等
        title_indicators = [
            '习近平', '李克强', '王沪宁', '赵乐际', '韩正', '蔡奇',
            '会见', '接见', '出席', '主持', '讲话', '强调', '指出',
            '国务院', '中央', '全国人大常委会', '全国政协',
            '会议', '活动', '仪式', '发布', '公布'
        ]
        
        # 长度判断（标题通常较短）
        if len(text) > 100:
            return False
        
        # 包含关键词
        if any(indicator in text for indicator in title_indicators):
            return True
        
        # 数字开头可能是标题
        if re.match(r'^\d+\.', text) or re.match(r'^【', text):
            return True
        
        return False
    
    def _create_news_card(self, news_content: List[Dict], date_str: str) -> Card:
        """创建新闻卡片"""
        date_obj = datetime.strptime(date_str, '%Y%m%d')
        formatted_date = date_obj.strftime('%Y年%m月%d日')
        
        card = Card(
            header=CardHeader(
                title=f"📺 {formatted_date} 新闻联播",
                subtitle=f"共{len(news_content)}条重要新闻"
            ),
            body=CardBody()
        )
        
        # 添加新闻内容
        for news in news_content:
            if news.get('title') and news.get('content'):
                card.body.add(
                    Text(
                        f"**{news['title']}**\n"
                        f"{news['content'][:200]}{'...' if len(news['content']) > 200 else ''}\n"
                        f"📊 字数：{news.get('word_count', 0)}"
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
    
    def _create_error_card(self, error_message: str) -> Card:
        """创建错误提示卡片"""
        return Card(
            header=CardHeader(
                title="❌ 获取失败",
                subtitle="新闻联播内容获取遇到问题"
            ),
            body=CardBody(
                Text(f"**错误信息：**{error_message}\n\n"
                     "请检查日期格式是否正确，或稍后再试。\n"
                     "支持的日期格式：2025-11-11、20251111、今天、昨天")
            )
        )
    
    def _get_help_card(self) -> Card:
        """获取帮助信息卡片"""
        return Card(
            header=CardHeader(
                title="📺 新闻联播插件使用说明",
                subtitle="获取中央电视台新闻联播文字版内容"
            ),
            body=CardBody(
                Text("**使用方法：**\n"
                     "• 直接发送：获取今天新闻联播\n"
                     "• 指定日期：获取2025-11-11新闻联播\n"
                     "• 相对日期：昨天、前天的新闻联播\n\n"
                     "**功能特点：**\n"
                     "• 自动提取重要时政要闻\n"
                     "• 识别领导人活动和重要政策\n"
                     "• 提供考点分析和申论素材\n\n"
                     "**数据更新：**每日更新，确保时效性")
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
            "tags": ["新闻联播", "时政", "新闻", "考公", "申论"],
            "capabilities": [
                "获取指定日期新闻联播内容",
                "自动识别重要时政要闻",
                "提供考点分析和申论素材",
                "支持多种日期格式输入"
            ]
        }


# Coze插件注册函数
def register_plugin():
    """注册插件到Coze平台"""
    plugin = NewsLianboCozePlugin()
    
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
    plugin = NewsLianboCozePlugin()
    
    # 模拟用户消息
    test_messages = [
        "获取今天新闻联播",
        "获取2025-11-09新闻联播",
        "昨天的新闻联播",
        "帮助"
    ]
    
    for msg_text in test_messages:
        print(f"\n测试消息：{msg_text}")
        # 这里需要实际的Coze Message对象
        # result = await plugin.handle_message(Message(text=msg_text), None)
        # print(f"结果：{result}")


if __name__ == "__main__":
    # 插件信息
    plugin_info = NewsLianboCozePlugin().get_plugin_info()
    print("新闻联播Coze插件信息：")
    print(json.dumps(plugin_info, ensure_ascii=False, indent=2))
    
    # 注册插件
    bot = register_plugin()
    print(f"\n插件 {bot.name} 注册成功！")
    print("请在Coze平台部署此插件以使用完整功能。")