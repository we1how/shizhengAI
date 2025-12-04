# Coze插件部署指南

## 🚀 部署前准备

### 1. 环境要求
- Python 3.8+
- Coze开发者账号
- 插件开发权限

### 2. 安装依赖
```bash
pip install -r requirements_coze.txt
```

### 3. 配置文件
确保 `coze_plugin_config.json` 文件配置正确

## 📋 部署步骤

### 步骤1：创建Coze插件

1. 登录 [Coze开发者平台](https://www.coze.com/)
2. 点击"创建插件"
3. 填写基本信息：
   - 插件名称：新闻联播文字版
   - 插件描述：获取中央电视台新闻联播文字版内容
   - 插件图标：📺
   - 分类：新闻资讯

### 步骤2：配置插件代码

1. 上传插件文件：
   ```
   news_lianbo_coze_plugin.py
   requirements_coze.txt
   coze_plugin_config.json
   ```

2. 设置入口函数：
   ```python
   from news_lianbo_coze_plugin import register_plugin
   
   bot = register_plugin()
   ```

### 步骤3：配置运行时环境

1. 设置Python版本：3.8+
2. 安装依赖包（自动读取requirements_coze.txt）
3. 配置环境变量（如有需要）

### 步骤4：测试插件

1. 在测试环境中输入：
   ```
   获取今天新闻联播
   ```

2. 验证输出格式是否正确
3. 检查错误处理是否正常

## 🔧 高级配置

### 自定义响应格式

修改 `coze_plugin_config.json` 中的 `output_format` 部分：

```json
{
  "output_format": {
    "card_style": "modern",
    "max_content_length": 200,
    "show_word_count": true,
    "include_timestamps": false
  }
}
```

### 调整考点识别规则

在 `features.content_analysis` 中配置：

```json
{
  "content_analysis": {
    "leader_keywords": ["习近平", "李克强"],
    "event_keywords": ["会见", "接见", "讲话"],
    "policy_keywords": ["国务院", "中央"],
    "exam_keywords": ["会议", "发布"]
  }
}
```

### 网络请求优化

调整 `api_endpoints` 配置：

```json
{
  "api_endpoints": {
    "base_url": "http://www.xwlb.com.cn",
    "timeout": 30,
    "retry_count": 3,
    "rate_limit": {
      "requests_per_minute": 60,
      "requests_per_hour": 1000
    }
  }
}
```

## 📊 监控和维护

### 查看运行日志

在Coze平台控制台查看：
- 请求响应时间
- 错误率统计
- 用户使用情况

### 性能优化建议

1. **缓存机制**：考虑添加内容缓存
2. **异步处理**：优化网络请求
3. **错误重试**：完善重试机制
4. **限流保护**：防止频繁请求

## 🛠️ 故障排除

### 常见问题

#### 1. 网络连接超时
```
错误：网络连接超时，请稍后重试
```
**解决方案**：
- 检查目标网站是否可访问
- 增加超时时间设置
- 检查网络代理配置

#### 2. 内容解析失败
```
错误：内容格式解析失败
```
**解决方案**：
- 检查网页结构是否变化
- 更新CSS选择器
- 启用备用解析器

#### 3. 插件无响应
```
错误：插件处理超时
```
**解决方案**：
- 检查代码逻辑是否有死循环
- 优化处理算法
- 添加异步处理

### 调试技巧

1. **本地测试**：
   ```bash
   python news_lianbo_coze_plugin.py
   ```

2. **日志记录**：
   在代码中添加调试日志：
   ```python
   import logging
   logging.basicConfig(level=logging.DEBUG)
   ```

3. **单元测试**：
   创建测试用例验证各个功能模块

## 🔄 更新维护

### 定期更新内容

1. **监控目标网站变化**：
   - 定期检查网页结构
   - 更新解析规则
   - 测试新功能

2. **用户反馈处理**：
   - 收集用户反馈
   - 修复发现的问题
   - 优化用户体验

### 版本管理

使用语义化版本号：
- 主版本：重大功能更新
- 次版本：新功能添加
- 修订版本：Bug修复

## 📞 技术支持

### 官方文档
- [Coze开发者文档](https://www.coze.com/docs)
- [Coze插件开发指南](https://www.coze.com/docs/plugins)

### 社区支持
- Coze开发者社区
- 插件开发者交流群

### 问题反馈
如遇到技术问题，请提供：
- 插件版本号
- 错误信息截图
- 复现步骤
- 环境配置信息

---

**💡 提示**：部署前请确保充分测试，建议在测试环境验证所有功能后再部署到生产环境。