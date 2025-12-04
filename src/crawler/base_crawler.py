#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基础爬虫类
提供通用的网页爬取功能
"""

import requests
from bs4 import BeautifulSoup
import time
import random
from abc import ABC, abstractmethod


class BaseCrawler(ABC):
    """基础爬虫类"""
    
    def __init__(self, base_url=None, delay_range=(1, 3)):
        """
        初始化爬虫
        
        Args:
            base_url: 基础URL
            delay_range: 请求延迟范围 (min, max)
        """
        self.base_url = base_url
        self.delay_range = delay_range
        self.session = requests.Session()
        
        # 设置默认请求头
        self.session.headers.update({
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36',
            'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8',
            'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
            'Accept-Encoding': 'gzip, deflate, br',
            'Connection': 'keep-alive',
            'Upgrade-Insecure-Requests': '1',
        })
    
    def get_page(self, url, headers=None, timeout=10):
        """
        获取网页内容
        
        Args:
            url: 目标URL
            headers: 自定义请求头
            timeout: 超时时间
            
        Returns:
            str: 网页HTML内容，失败返回None
        """
        try:
            # 添加随机延迟，避免请求过快
            delay = random.uniform(*self.delay_range)
            time.sleep(delay)
            
            # 发送请求
            response = self.session.get(url, headers=headers, timeout=timeout)
            response.raise_for_status()
            
            # 自动检测编码
            response.encoding = response.apparent_encoding or 'utf-8'
            
            return response.text
            
        except requests.RequestException as e:
            print(f"获取页面失败: {e}")
            return None
    
    def parse_html(self, html_content, parser='html.parser'):
        """
        解析HTML内容
        
        Args:
            html_content: HTML内容
            parser: 解析器类型
            
        Returns:
            BeautifulSoup对象
        """
        if not html_content:
            return None
            
        return BeautifulSoup(html_content, parser)
    
    @abstractmethod
    def crawl(self, *args, **kwargs):
        """
        抽象方法：具体的爬取逻辑
        子类必须实现此方法
        """
        pass
    
    def close(self):
        """关闭会话"""
        if self.session:
            self.session.close()