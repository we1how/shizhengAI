# 新闻联播Coze插件

## 📺 插件介绍

这是一个专门为Coze平台开发的插件，用于获取中央电视台新闻联播的文字版内容。该插件能够自动爬取指定日期的新闻联播内容，并进行智能分析，提取重要时政要闻和考点信息。

## 🎯 功能特点

### 核心功能
- ✅ **智能日期识别**：支持多种日期格式输入（2025-11-11、今天、昨天等）
- ✅ **内容自动提取**：智能解析新闻联播网页内容
- ✅ **考点自动分析**：自动识别领导人活动、重要政策等考点信息
- ✅ **格式化输出**：提供美观的卡片式输出界面

### 特色功能
- 🎯 **考公导向**：专门针对公务员考试申论需求设计
- 📊 **数据统计**：自动统计新闻条数和字数
- 🔍 **智能识别**：识别重要时政要闻和领导人活动
- 📱 **多平台适配**：适配Coze平台的消息交互格式

## 🚀 快速开始

### 安装依赖
```bash
pip install -r requirements_coze.txt
```

### 基础使用
```python
from news_lianbo_coze_plugin import NewsLianboCozePlugin

# 创建插件实例
plugin = NewsLianboCozePlugin()

# 获取插件信息
info = plugin.get_plugin_info()
print(info)
```

### 在Coze平台部署
```python
from news_lianbo_coze_plugin import register_plugin

# 注册插件
bot = register_plugin()

# 启动插件（具体部署方式参考Coze官方文档）
```

## 💬 使用示例

### 用户输入示例
- `"获取今天新闻联播"`
- `"获取2025-11-09新闻联播"`
- `"昨天的新闻联播"`
- `"帮助"`

### 插件响应示例
插件会返回格式化的卡片，包含：
- 📺 新闻联播标题和日期
- 📊 新闻条数统计
- 📝 每条新闻的标题和内容摘要
- 🎯 自动识别的考点标签
- 📈 字数统计信息

## 🛠️ 技术架构

### 核心类结构
```
NewsLianboCozePlugin
├── handle_message()      # 主消息处理函数
├── _fetch_news_lianbo()  # 爬取新闻联播内容
├── _parse_news_content() # 解析网页内容
├── _create_news_card()   # 创建输出卡片
└── _create_error_card()  # 错误处理
```

### 依赖库
- `coze-bot-sdk`: Coze平台SDK
- `requests`: HTTP请求库
- `beautifulsoup4`: HTML解析库
- `aiohttp`: 异步HTTP支持
- `python-dateutil`: 日期处理库

## 🔧 配置说明

### 请求头配置
```python
self.headers = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36',
    'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8',
    'Accept-Language': 'zh-CN,zh;q=0.9,en;q=0.8',
}
```

### 数据源配置
```python
self.base_url = "http://www.xwlb.com.cn"  # 新闻联播文字版网站
```

## 📋 API接口

### 主要方法

#### `handle_message(message, bot)`
处理用户消息的主函数
- **参数**: `message` - 用户消息对象, `bot` - Coze机器人实例
- **返回**: 格式化的新闻卡片或错误信息

#### `_fetch_news_lianbo(date_str)`
获取指定日期的新闻联播内容
- **参数**: `date_str` - 日期字符串(YYYYMMDD格式)
- **返回**: 新闻列表或None

#### `get_plugin_info()`
获取插件信息
- **返回**: 包含插件详细信息的字典

### 考点识别规则

#### 领导人识别
自动识别以下领导人姓名：
- 习近平、李克强、王沪宁、赵乐际、韩正、蔡奇

#### 重要事件识别
自动识别以下关键词：
- 会见、接见、出席、主持、讲话、强调、指出
- 国务院、中央、全国人大常委会、全国政协
- 会议、活动、仪式、发布、公布

## 🎯 考公应用

### 申论素材提取
- **领导人讲话**: 自动提取习近平总书记的重要讲话内容
- **政策解读**: 识别国务院和各部委的重要政策发布
- **时政考点**: 标记重要的时政要闻和会议精神

### 备考建议
1. **每日跟进**: 建议每天获取新闻联播内容
2. **重点标注**: 关注领导人活动和重要政策
3. **素材积累**: 收集可用于申论写作的金句和案例

## 🔒 错误处理

### 网络错误
- 自动重试机制
- 备用URL尝试
- 友好的错误提示

### 解析错误
- 多种选择器尝试
- 容错处理机制
- 默认内容提取

## 📈 更新日志

### v1.0.0 (2025-11-11)
- ✨ 初始版本发布
- ✅ 基础爬虫功能
- ✅ Coze平台适配
- ✅ 考点自动识别
- ✅ 卡片式输出

## 🤝 贡献指南

欢迎提交Issue和Pull Request来改进这个插件。

### 开发环境
1. Fork本仓库
2. 创建特性分支 (`git checkout -b feature/amazing-feature`)
3. 提交更改 (`git commit -m 'Add some amazing feature'`)
4. 推送到分支 (`git push origin feature/amazing-feature`)
5. 打开Pull Request

## 📄 许可证

本项目采用MIT许可证 - 查看 [LICENSE](LICENSE) 文件了解详情。

## 📞 联系方式

- 项目作者：AI时政知识官
- 项目用途：公务员考试时政学习
- 更新频率：每日更新

---

**💡 提示**: 本插件专为Coze平台设计，用于获取新闻联播文字版内容，帮助考公学子备考申论和时政。