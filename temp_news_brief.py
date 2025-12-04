#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基于新闻联播内容生成时政新闻简报
"""

import json
import os

def generate_news_brief():
    """生成时政新闻简报"""
    
    # 读取新闻联播数据
    news_file = "d:/github/shizhengAI/data/raw/news_lianbo_20251109.json"
    with open(news_file, 'r', encoding='utf-8') as f:
        news_data = json.load(f)
    
    # 筛选重要新闻（基于标题和内容关键词）
    important_news = []
    
    for item in news_data['news_items']:
        title = item['title']
        content = item['content']
        
        # 定义重要关键词
        important_keywords = [
            '习近平', '全运会', '十五五', '现代化', '改革开放', '高质量发展',
            'CPI', 'PPI', '经济', '政策', '治理', '安全', '国际合作'
        ]
        
        # 检查是否包含重要关键词
        title_content = title + content
        keyword_matches = []
        for keyword in important_keywords:
            if keyword in title_content:
                keyword_matches.append(keyword)
        
        if keyword_matches:
            important_news.append({
                'title': title,
                'content': content,
                'keywords': keyword_matches,
                'word_count': item['word_count']
            })
    
    # 生成简报内容
    brief_content = f"""【每日时政速览】2025年11月9日新闻联播要点

日期：{news_data['date']}
来源：{news_data['page_title']}
总新闻条数：{news_data['total_news']}
重要新闻筛选：{len(important_news)}条

=== 重要时政要闻 ===

"""
    
    for i, news in enumerate(important_news, 1):
        # 提取核心要点
        content = news['content']
        if len(content) > 200:
            core_point = content[:200] + "..."
        else:
            core_point = content
        
        # 确定考点关键词
        exam_keywords = []
        for keyword in news['keywords']:
            if keyword == '习近平':
                exam_keywords.extend(['【领导人活动】', '【体育强国】'])
            elif keyword == '全运会':
                exam_keywords.extend(['【体育强国】', '【粤港澳大湾区】'])
            elif keyword == '十五五':
                exam_keywords.extend(['【现代化建设】', '【发展规划】'])
            elif keyword == 'CPI':
                exam_keywords.extend(['【经济指标】', '【民生保障】'])
            elif keyword == '改革开放':
                exam_keywords.extend(['【改革开放】', '【高质量发展】'])
        
        # 去重并限制数量
        exam_keywords = list(set(exam_keywords))[:3]
        
        brief_content += f"""
{i}. {news['title']}
   核心要点：{core_point}
   潜在考点：{''.join(exam_keywords)}
   字数：{news['word_count']}字

"""
    
    brief_content += """
=== 考点分析总结 ===
今日新闻联播涵盖以下重要考点：
1. 【体育强国】习近平接见全运会代表，体现国家对体育事业的重视
2. 【现代化建设】“十五五”规划相关内容和广东考察讲话
3. 【经济民生】10月份CPI、PPI数据反映经济运行状况
4. 【国际合作】习近平会见国际奥委会主席，推动国际合作
5. 【安全治理】全国消防日宣教活动，体现安全发展理念

建议关注：体育强国建设、现代化建设新成效、经济运行数据解读
"""
    
    return brief_content

if __name__ == "__main__":
    brief = generate_news_brief()
    print(brief)
    
    # 保存简报文件
    output_file = "d:/github/shizhengAI/output/news_brief_20251109.txt"
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(brief)
    print(f"\n新闻简报已保存至：{output_file}")