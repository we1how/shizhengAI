#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
文件处理工具
提供数据保存和读取功能
"""

import json
import os
from datetime import datetime


class FileHandler:
    """文件处理工具类"""
    
    @staticmethod
    def save_to_json(data, filename=None, directory=None):
        """
        保存数据为JSON格式
        
        Args:
            data: 要保存的数据
            filename: 文件名，如果为None则自动生成
            directory: 保存目录，如果为None则保存到当前目录
            
        Returns:
            str: 保存的文件路径
        """
        if not data:
            print("没有数据可保存")
            return None
        
        # 自动生成文件名
        if filename is None:
            if 'date' in data:
                date_str = data['date'].replace('-', '')
                filename = f"news_lianbo_{date_str}.json"
            else:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"data_{timestamp}.json"
        
        # 构建完整路径
        if directory:
            filepath = os.path.join(directory, filename)
        else:
            filepath = filename
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            print(f"JSON数据已保存到 {filepath}")
            return filepath
            
        except Exception as e:
            print(f"保存JSON文件失败: {e}")
            return None
    
    @staticmethod
    def save_to_text(data, filename=None, directory=None):
        """
        保存数据为文本格式
        
        Args:
            data: 要保存的数据
            filename: 文件名，如果为None则自动生成
            directory: 保存目录，如果为None则保存到当前目录
            
        Returns:
            str: 保存的文件路径
        """
        if not data:
            print("没有数据可保存")
            return None
        
        # 自动生成文件名
        if filename is None:
            if 'date' in data:
                date_str = data['date'].replace('-', '')
                filename = f"news_lianbo_{date_str}.txt"
            else:
                timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
                filename = f"data_{timestamp}.txt"
        
        # 构建完整路径
        if directory:
            filepath = os.path.join(directory, filename)
        else:
            filepath = filename
        
        try:
            with open(filepath, 'w', encoding='utf-8') as f:
                f.write(f"新闻联播文字版\n")
                f.write(f"日期: {data.get('date', '未知')}\n")
                f.write(f"标题: {data.get('page_title', '未知')}\n")
                f.write(f"新闻总数: {data.get('total_news', 0)}\n")
                f.write(f"URL: {data.get('url', '未知')}\n")
                f.write("=" * 80 + "\n\n")
                
                for item in data.get('news_items', []):
                    f.write(f"{item['id']}. {item['title']}\n")
                    f.write("-" * 60 + "\n")
                    f.write(item['content'])
                    f.write("\n\n")
                    f.write("=" * 80 + "\n\n")
            
            print(f"文本数据已保存到 {filepath}")
            return filepath
            
        except Exception as e:
            print(f"保存文本文件失败: {e}")
            return None
    
    @staticmethod
    def load_from_json(filepath):
        """
        从JSON文件加载数据
        
        Args:
            filepath: JSON文件路径
            
        Returns:
            dict: 加载的数据，失败返回None
        """
        try:
            with open(filepath, 'r', encoding='utf-8') as f:
                return json.load(f)
        except Exception as e:
            print(f"加载JSON文件失败: {e}")
            return None
    
    @staticmethod
    def ensure_directory(directory):
        """
        确保目录存在，如果不存在则创建
        
        Args:
            directory: 目录路径
            
        Returns:
            bool: 是否成功
        """
        try:
            if not os.path.exists(directory):
                os.makedirs(directory)
            return True
        except Exception as e:
            print(f"创建目录失败: {e}")
            return False