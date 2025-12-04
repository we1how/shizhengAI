#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
基于今日谈内容生成时政文章
"""

import json
import os

def generate_political_article():
    """生成时政文章"""
    
    # 读取今日谈数据
    article_file = "d:/github/shizhengAI/data/raw/jinritan_today_articles_20251111_184514.json"
    with open(article_file, 'r', encoding='utf-8') as f:
        articles_data = json.load(f)
    
    # 选择第一篇关于审批改革的文章
    target_article = articles_data[0]  # "审批"瘦身"，项目加速"
    
    title = target_article['title']
    content = target_article['content']
    publish_date = target_article['publish_date']
    author = target_article['author']
    
    # 生成文章
    article_content = f"""【每日考点】审批"瘦身"背后的治理现代化密码，这三大考点必须掌握！

一、新闻概要（150字）
江西全南县推出"高效开工一件事"改革，将工程建设项目审批从原来跑11个部门、填16张表，简化为1张综合表、1个工作日办结。通过部门联动、数据共享、主动服务等措施，实现审批流程再造，为优化营商环境提供了生动实践。

二、考点深度解析

【是什么】
"高效开工一件事"改革是地方政府深化"放管服"改革、优化营商环境的创新实践。核心是通过跨部门协同、流程再造、数据共享，实现工程建设项目审批的高效化、便民化。

【为什么（意义与背景）】
1. 破解企业痛点：传统审批模式存在"多头跑、重复交、时间长"等顽疾，严重影响项目落地效率和企业投资积极性。

2. 贯彻中央精神：落实党中央、国务院关于深化"放管服"改革、优化营商环境的决策部署，推进治理体系和治理能力现代化。

3. 激发市场活力：通过审批制度改革降低企业制度性交易成本，释放市场活力，推动高质量发展。

【怎么办（对策与启示）】
1. 政府层面：坚持问题导向，以企业需求为中心，推进跨部门协同治理，打破信息孤岛，实现"一网通办"。

2. 技术层面：充分利用数字化手段，推动数据共享互认，实现"让数据多跑路、群众少跑腿"。

3. 服务层面：建立主动服务机制，从"被动审批"转向"主动服务"，提供全流程、个性化的帮办代办服务。

三、申论应用

【金句积累】
"改革没有终点，只要企业还有痛点，我们就有优化空间。"——这句话适用于论述持续优化营商环境、深化"放管服"改革等主题，体现了政府刀刃向内、自我革命的改革精神。

【适用主题】
1. 营商环境优化
2. 政府职能转变  
3. "放管服"改革
4. 治理体系和治理能力现代化
5. 高质量发展

四、模拟小测验

【单选题】
江西全南县"高效开工一件事"改革的核心举措不包括：
A. 将11个部门的23项事项纳入跨部门大并联体系
B. 推行"一表申请"，将16张申请表整合为1张综合表
C. 取消所有审批环节，实现项目直接开工
D. 建立"暖南"帮办代办队伍提供主动服务

【答案】C
【解析】全南县改革的核心是优化审批流程而非取消审批。具体措施包括：跨部门协同（A项）、一表申请（B项）、主动服务（D项），但并未取消所有审批环节，而是通过流程再造提高效率。C项表述错误。

五、延伸思考

这一改革实践体现了新时代政府治理的以下几个特点：
1. 以人民为中心的发展思想
2. 数字化赋能政府治理
3. 系统集成的改革方法
4. 主动精准的服务理念

对于备考同学而言，要重点关注：
- "放管服"改革的具体实践
- 营商环境优化的典型案例  
- 政府治理现代化的路径选择
- 高质量发展的制度保障

（文章基于2025年11月11日《半月谈》今日谈栏目《审批"瘦身"，项目加速》整理分析）

"""
    
    return article_content

if __name__ == "__main__":
    article = generate_political_article()
    print(article)
    
    # 保存文章文件
    output_file = "d:/github/shizhengAI/output/political_article_approval_reform.txt"
    os.makedirs(os.path.dirname(output_file), exist_ok=True)
    with open(output_file, 'w', encoding='utf-8') as f:
        f.write(article)
    print(f"\n时政文章已保存至：{output_file}")