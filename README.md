# 新闻联播文字版爬虫项目

这是一个专门用于爬取[新闻联播文字版](https://cn.govopendata.com/xinwenlianbo)的Python爬虫项目。

## 项目结构

```
xinwenlianbo-crawler/
├── src/                    # 源代码目录
│   ├── crawler/            # 爬虫模块
│   │   ├── __init__.py
│   │   ├── base_crawler.py # 基础爬虫类
│   │   └── xinwenlianbo_crawler.py  # 新闻联播爬虫
│   └── utils/              # 工具模块
│       ├── __init__.py
│       └── file_handler.py # 文件处理工具
├── tests/                  # 测试文件
│   ├── __init__.py
│   └── test_crawler.py     # 爬虫测试
├── examples/               # 示例代码
│   ├── basic_usage.py      # 基础使用示例
│   └── simple_crawler.py   # 简单爬虫示例
├── data/                   # 数据目录
│   ├── raw/               # 原始数据
│   └── processed/         # 处理后的数据
├── main.py                # 主程序入口
├── requirements.txt       # 依赖包
└── README.md             # 项目说明
```

## 功能特点

- ✅ **智能内容提取**：支持从JSON-LD结构化数据和HTML结构中提取新闻
- ✅ **多层架构**：采用面向对象设计，易于扩展和维护
- ✅ **错误处理**：完善的异常处理机制
- ✅ **数据持久化**：支持JSON和文本格式保存
- ✅ **测试覆盖**：包含完整的单元测试
- ✅ **用户友好**：提供命令行界面和示例代码

## 安装依赖

```bash
pip install -r requirements.txt
```

## 快速开始

### 方法1：使用主程序
```bash
python main.py
```

### 方法2：使用示例代码
```bash
python examples/basic_usage.py
```

### 方法3：自定义使用
```python
from src.crawler.xinwenlianbo_crawler import XinwenLianboCrawler
from src.utils.file_handler import FileHandler

# 创建爬虫实例
crawler = XinwenLianboCrawler()

# 爬取指定日期的新闻
result = crawler.crawl("20251109")

if result:
    print(f"成功获取 {result['total_news']} 条新闻")
    # 保存结果
    FileHandler.save_to_json(result, directory="data/raw")
    FileHandler.save_to_text(result, directory="data/raw")

crawler.close()
```

## 使用说明

### 主程序功能

运行 `python main.py` 后，你可以选择：

1. **爬取今天的新闻联播** - 自动获取当天的新闻内容
2. **爬取指定日期的新闻联播** - 输入特定日期（格式：YYYYMMDD）
3. **爬取最近N天的新闻联播** - 批量获取多天的内容
4. **运行测试** - 执行单元测试验证功能
5. **退出** - 退出程序

### 日期格式

- 日期格式：`YYYYMMDD`（例如：20251109）
- 支持的日期范围：根据网站实际提供的内容

### 数据格式

爬取结果包含以下信息：

```json
{
  "date": "2025-11-09",
  "url": "https://cn.govopendata.com/xinwenlianbo/20251109/",
  "page_title": "新闻联播文字版 2025年11月9日",
  "total_news": 10,
  "news_items": [
    {
      "id": 1,
      "title": "习近平接见体育先进代表",
      "content": "习近平主席、中央军委主席习近平9日下午在广州亲切接见...",
      "word_count": 512
    }
  ]
}
```

## 测试

运行测试：
```bash
python tests/test_crawler.py
```

测试内容包括：
- URL构建功能测试
- 日期提取功能测试
- JSON-LD解析测试
- HTML解析测试
- 文件保存功能测试
- 错误处理测试

## 注意事项

1. **网络请求延迟**：爬虫会自动添加随机延迟（1-3秒），避免对目标网站造成压力
2. **错误处理**：网络异常时会自动重试，失败时会返回None
3. **数据保存**：默认保存到 `data/raw` 目录，支持JSON和文本格式
4. **编码处理**：自动检测网页编码，确保中文内容正确显示

## 扩展开发

### 添加新的爬虫

1. 继承 `BaseCrawler` 类
2. 实现 `crawl()` 方法
3. 添加相应的测试用例

### 添加新的保存格式

1. 在 `FileHandler` 类中添加新方法
2. 更新相关测试

## 项目依赖

- `requests>=2.25.1` - HTTP请求库
- `beautifulsoup4>=4.9.3` - HTML解析库
- `lxml>=4.6.3` - XML/HTML解析器

## 许可证

MIT License

## 免责声明

本爬虫仅供学习和研究使用，请遵守相关法律法规，尊重目标网站的robots.txt和服务条款。